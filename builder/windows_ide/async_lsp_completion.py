"""Background SourceKit-LSP completion bridge."""
import queue, threading
from pathlib import Path
from .sourcekit_lsp_client import SourceKitLSPClient
from .swift_completion import CompletionItem, completion_prefix, parse_lsp_snippet, expand_lsp_snippet
class AsyncLSPCompletion:
    def __init__(self, executable, workspace, request_timeout=6.0, client_factory=SourceKitLSPClient):
        self.executable=executable; self.workspace=str(Path(workspace).resolve()); self.request_timeout=float(request_timeout)
        self.client_factory=client_factory; self._lock=threading.Lock(); self._client_lock=threading.Lock()
        self._client=None; self._generations={}; self._events={}; self._callbacks={}; self._documents={}; self._queue=queue.Queue(); self._failed=None
    @staticmethod
    def position_from_offset(text, offset):
        before=text[:max(0,min(int(offset),len(text)))]
        line=before.count("\n"); last=before.rsplit("\n",1)[-1]
        return line,len(last.encode("utf-16-le"))//2
    @staticmethod
    def map_candidates(raw, limit=50):
        """Normalize LSP results, discard unusable labels, and deduplicate stably."""
        mapped=[]; seen=set()
        for item in raw or ():
            label=str(item.get("label","")).strip()
            if not label: continue
            identity=label.casefold()
            if identity in seen: continue
            seen.add(identity)
            edit=item.get("textEdit") or {}; ins=edit.get("newText") if isinstance(edit,dict) else None
            if not isinstance(ins,str) or not ins: ins=item.get("insertText")
            ins=ins if isinstance(ins,str) and ins else label
            placeholders=(); final_cursor=None
            if item.get("insertTextFormat") in (2,"2","Snippet","snippet"):
                ins, placeholders, final_cursor=parse_lsp_snippet(ins)
            mapped.append(CompletionItem(label,ins,str(item.get("kind") or "lsp"),str(item.get("detail") or ""),tuple(placeholders),final_cursor))
            if len(mapped)>=max(0,int(limit)): break
        return mapped
    @staticmethod
    def detect_context(text_before_cursor):
        """Detect only syntactic member-access context; do not guess expression types."""
        return "member_access" if str(text_before_cursor or "").rstrip().endswith(".") else "expression"

    @staticmethod
    def rank_candidates(items, prefix="", limit=50, context="expression"):
        """Rank prefix matches first; member LSP kinds are a weak member-access tie-breaker."""
        prefix=str(prefix or "")
        folded=prefix.casefold()
        # LSP CompletionItemKind: method/property/field/variable/enum-member/constant/function/constructor.
        # Only use metadata as a tie-breaker; unknown kinds and expression context retain server order.
        member_kind_priority={2:0, 10:1, 5:2, 6:3, 20:4, 21:5, 3:6, 4:7}
        def prefix_tier(item):
            label=item.label
            if prefix and label.startswith(prefix): return 0
            if folded and label.casefold().startswith(folded): return 1
            if folded and folded in label.casefold(): return 2
            return 3
        def member_tier(item):
            if context != "member_access": return 0
            try: kind=int(item.kind)
            except (TypeError, ValueError): return 99
            return member_kind_priority.get(kind,99)
        ranked=sorted(enumerate(items or ()),key=lambda pair:(prefix_tier(pair[1]),member_tier(pair[1]),pair[0]))
        return [item for _,item in ranked[:max(0,int(limit))]]

    def request(self,key,path,text,offset,callback):
        key=str(key)
        with self._lock:
            gen=self._generations.get(key,0)+1; old=self._events.get(key)
            if old: old.set()
            self._generations[key]=gen
            ev=threading.Event(); self._events[key]=ev; self._callbacks[(key,gen)]=callback
        threading.Thread(target=self._work,args=(key,gen,ev,str(Path(path).resolve()),text,int(offset)),daemon=True).start()
        return gen
    def cancel(self,key):
        key=str(key)
        with self._lock:
            self._generations[key]=self._generations.get(key,0)+1
            ev=self._events.pop(key,None)
            if ev: ev.set()
            for ck in [k for k in self._callbacks if k[0]==key]: self._callbacks.pop(ck,None)
    def _reset_client_after_failure(self):
        """Discard a broken LSP session so a later request can retry initialization."""
        with self._client_lock:
            client=self._client
            self._client=None
            self._documents.clear()
            self._failed=None
            if client:
                try: client.stop()
                except Exception: pass

    def _valid(self,key,gen,ev):
        with self._lock: return not ev.is_set() and self._generations.get(key)==gen
    def _work(self,key,gen,ev,path,text,offset):
        try:
            with self._client_lock:
                if ev.is_set(): raise InterruptedError
                if self._failed: raise RuntimeError(self._failed)
                if not self._client:
                    client=self.client_factory(self.executable,request_timeout=self.request_timeout)
                    try: client.start(self.workspace)
                    except Exception as exc: self._failed=str(exc); raise
                    self._client=client
                c=self._client; uri=c.path_to_uri(path); ver,old=self._documents.get(uri,(0,None))
                if old is None: ver=1; c.open_document(path,text,version=ver)
                elif old!=text: ver+=1; c.change_document(uri,text,version=ver)
                self._documents[uri]=(ver,text); line,char=self.position_from_offset(text,offset)
                if not self._valid(key,gen,ev): raise InterruptedError
                raw=c.completion(uri,line,char,timeout=self.request_timeout,cancel_event=ev)
            before_cursor=text[:max(0,min(offset,len(text)))]
            prefix=completion_prefix(before_cursor)
            context=self.detect_context(before_cursor)
            mapped=self.rank_candidates(self.map_candidates(raw),prefix,context=context)
            self._queue.put((key,gen,mapped,None))
        except InterruptedError: return
        except Exception as exc:
            # LSP errors/timeouts are transient: static completion stays visible,
            # and the next request gets a fresh client instead of a poisoned session.
            self._reset_client_after_failure()
            self._queue.put((key,gen,[],str(exc)))
    def poll(self,max_items=50):
        out=[]
        for _ in range(max(0,int(max_items))):
            try: key,gen,items,err=self._queue.get_nowait()
            except queue.Empty: break
            with self._lock:
                cb=self._callbacks.pop((key,gen),None); valid=self._generations.get(key)==gen
            if cb and valid: out.append((cb,items,err,key,gen))
        return out
    def shutdown(self):
        with self._lock:
            events=list(self._events.values()); self._events.clear(); self._callbacks.clear()
            for k in self._generations: self._generations[k]+=1
        for ev in events: ev.set()
        c=self._client; self._client=None
        if c: threading.Thread(target=c.stop,daemon=True).start()
