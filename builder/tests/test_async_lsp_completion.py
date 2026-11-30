import threading, time, unittest
from builder.windows_ide.async_lsp_completion import AsyncLSPCompletion
class AsyncCompletionTests(unittest.TestCase):
    def test_utf16_column(self):
        self.assertEqual(AsyncLSPCompletion.position_from_offset('😀x',1),(0,2))
    def test_lsp_candidate_mapping_deduplicates_and_uses_label_for_missing_insert_text(self):
        mapped=AsyncLSPCompletion.map_candidates([
            {"label":"Thing","insertText":"Thing()","detail":"type"},
            {"label":"thing","insertText":"duplicate"},
            {"label":" ","insertText":"bad"},
            {"label":"Other"},
        ])
        self.assertEqual([i.label for i in mapped],["Thing","Other"])
        self.assertEqual(mapped[0].insert_text,"Thing()")
        self.assertEqual(mapped[1].insert_text,"Other")
    def test_mapping_uses_textedit_new_text_and_expands_snippets(self):
        mapped=AsyncLSPCompletion.map_candidates([
            {"label":"func","insertText":"ignored","textEdit":{"newText":"func ${1:name}(${2:arg}: ${3:Type}) {$0}","range":{}}, "insertTextFormat":2},
            {"label":"Button","insertText":"Button","insertTextFormat":2},
        ])
        self.assertEqual(mapped[0].insert_text,"func name(arg: Type) {}")
        self.assertEqual(mapped[1].insert_text,"Button")

    def test_prefix_ranking_prefers_case_sensitive_then_case_insensitive_then_substring(self):
        raw=[
            {"label":"PrintValue"},
            {"label":"print"},
            {"label":"PrettyPrint"},
            {"label":"Printer"},
            {"label":"Other"},
        ]
        mapped=AsyncLSPCompletion.map_candidates(raw)
        ranked=AsyncLSPCompletion.rank_candidates(mapped,"Print")
        self.assertEqual([i.label for i in ranked],["PrintValue","Printer","print","PrettyPrint","Other"])

    def test_prefix_ranking_is_stable_without_prefix(self):
        mapped=AsyncLSPCompletion.map_candidates([{"label":"B"},{"label":"A"},{"label":"C"}])
        self.assertEqual([i.label for i in AsyncLSPCompletion.rank_candidates(mapped)],["B","A","C"])

    def test_mapping_respects_limit(self):
        mapped=AsyncLSPCompletion.map_candidates([{"label":f"Item{i}"} for i in range(10)],limit=3)
        self.assertEqual([i.label for i in mapped],["Item0","Item1","Item2"])
    def test_mapping_and_callback(self):
        class Fake:
            def __init__(self,*a,**k): pass
            def start(self,w): pass
            def path_to_uri(self,p): return "file:///f.swift"
            def open_document(self,*a,**k): pass
            def completion(self,*a,**k): return [{"label":"Thing","insertText":"Thing()","detail":"type"}]
            def stop(self): pass
        m=AsyncLSPCompletion("x",".",client_factory=Fake); ev=threading.Event(); result=[]
        gen=m.request("k","f.swift","x",1,lambda i,e:(result.append((i,e)),ev.set()))
        self.assertEqual(m._generations["k"],gen)
        for _ in range(100):
            for cb,i,e,*_ in m.poll(): cb(i,e)
            if ev.wait(.01): break
        self.assertTrue(ev.is_set()); self.assertEqual(result[0][0][0].insert_text,"Thing()"); m.shutdown()
    def test_lsp_failure_resets_session_and_next_request_recovers(self):
        class RecoveringFactory:
            calls = 0
            def __init__(self,*a,**k):
                RecoveringFactory.calls += 1
                self.number = RecoveringFactory.calls
            def start(self,w):
                if self.number == 1: raise RuntimeError("startup transient")
            def path_to_uri(self,p): return "file:///f.swift"
            def open_document(self,*a,**k): pass
            def completion(self,*a,**k):
                return [{"label":"Recovered","insertText":"Recovered"}]
            def stop(self): pass
        RecoveringFactory.calls = 0
        manager=AsyncLSPCompletion("x",".",client_factory=RecoveringFactory)
        results=[]
        first=threading.Event(); second=threading.Event()
        manager.request("key","f.swift","a",1,lambda items,error:(results.append((items,error)),first.set()))
        deadline=time.monotonic()+1.5
        while not first.is_set() and time.monotonic()<deadline:
            for callback,items,error,*_ in manager.poll(): callback(items,error)
            first.wait(.01)
        self.assertTrue(first.is_set())
        self.assertEqual(results[0][0],[])
        self.assertIn("startup transient",results[0][1])
        self.assertIsNone(manager._client)
        self.assertIsNone(manager._failed)
        manager.request("key","f.swift","ab",2,lambda items,error:(results.append((items,error)),second.set()))
        deadline=time.monotonic()+1.5
        while not second.is_set() and time.monotonic()<deadline:
            for callback,items,error,*_ in manager.poll(): callback(items,error)
            second.wait(.01)
        self.assertTrue(second.is_set())
        self.assertIsNone(results[1][1])
        self.assertEqual([i.label for i in results[1][0]],["Recovered"])
        self.assertEqual(RecoveringFactory.calls,2)
        manager.shutdown()

    def test_cancel_old_request(self):
        class Slow:
            def __init__(self,*a,**k): pass
            def start(self,w): pass
            def path_to_uri(self,p): return "file:///f.swift"
            def open_document(self,*a,**k): pass
            def completion(self,*a,**k): k["cancel_event"].wait(.1); return [{"label":"old"}]
            def stop(self): pass
        m=AsyncLSPCompletion("x",".",client_factory=Slow); c=[]
        m.request("k","f.swift","a",1,lambda *a:c.append(1)); m.request("k","f.swift","ab",2,lambda *a:c.append(2)); m.cancel("k")
        threading.Event().wait(.15); self.assertEqual(m.poll(),[]); self.assertEqual(c,[]); m.shutdown()
