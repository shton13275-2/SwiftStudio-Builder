"""Background SourceKit-LSP completion bridge."""
import queue, threading
from pathlib import Path
from .sourcekit_lsp_client import SourceKitLSPClient
from .swift_completion import CompletionItem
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
            ins=item.get("insertText"); ins=ins if isinstance(ins,str) and ins else label
            mapped.append(CompletionItem(label,ins,str(item.get("kind") or "lsp"),str(item.get("detail") or "")))
            if len(mapped)>=max(0,int(limit)): break
        return mapped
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
            mapped=self.map_candidates(raw)
            self._queue.put((key,gen,mapped,None))
        except InterruptedError: return
        except Exception as exc: self._queue.put((key,gen,[],str(exc)))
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
