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


    def test_snippet_parser_tracks_nested_placeholders_and_final_cursor(self):
        from builder.windows_ide.swift_completion import parse_lsp_snippet
        text, ranges, final = parse_lsp_snippet("func ${1:name}(${2:arg}: ${3:Type}) { ${0} }")
        self.assertEqual(text, "func name(arg: Type) {  }")
        self.assertEqual(ranges, [(1,5,9),(2,10,13),(3,15,19)])
        self.assertEqual(final,22)

    def test_snippet_choices_escaping_multiline_and_unicode_offsets(self):
        from builder.windows_ide.swift_completion import parse_lsp_snippet
        text, ranges, final = parse_lsp_snippet("${1|one,two|} 😀\n${2:日本語}\n$0")
        self.assertEqual(text, "one 😀\n日本語\n")
        self.assertEqual(ranges[0], (1,0,3))
        self.assertEqual(ranges[1], (2,6,9))
        self.assertEqual(final,10)


    def test_identifier_replacement_boundaries_preserve_unicode_neighbors(self):
        from builder.windows_ide.swift_completion import completion_prefix, completion_suffix
        before = "😀 value"
        after = "Value😀"
        self.assertEqual(completion_prefix(before), "value")
        self.assertEqual(completion_suffix(after), "Value")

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

    def test_context_detection_only_identifies_trailing_dot_member_access(self):
        self.assertEqual(AsyncLSPCompletion.detect_context("value."), "member_access")
        self.assertEqual(AsyncLSPCompletion.detect_context("value.  "), "member_access")
        self.assertEqual(AsyncLSPCompletion.detect_context("value"), "expression")
        self.assertEqual(AsyncLSPCompletion.detect_context("value + "), "expression")

    def test_member_access_weakly_ranks_lsp_member_kinds_and_keeps_prefix_priority(self):
        raw=[{"label":"alphaType","kind":22},{"label":"alphaMethod","kind":2},{"label":"alphaProperty","kind":10},{"label":"alphaField","kind":5},{"label":"alphaUnknown","kind":999}]
        mapped=AsyncLSPCompletion.map_candidates(raw)
        member=AsyncLSPCompletion.rank_candidates(mapped,"alpha",context="member_access")
        self.assertEqual([i.label for i in member],["alphaMethod","alphaProperty","alphaField","alphaType","alphaUnknown"])
        expression=AsyncLSPCompletion.rank_candidates(mapped,"alpha",context="expression")
        self.assertEqual([i.label for i in expression],["alphaType","alphaMethod","alphaProperty","alphaField","alphaUnknown"])

    def test_mapping_respects_limit(self):
        mapped=AsyncLSPCompletion.map_candidates([{"label":f"Item{i}"} for i in range(10)],limit=3)
        self.assertEqual([i.label for i in mapped],["Item0","Item1","Item2"])
    def test_request_uses_member_access_context_for_ranking(self):
        class Fake:
            def __init__(self,*a,**k): pass
            def start(self,w): pass
            def path_to_uri(self,p): return "file:///f.swift"
            def open_document(self,*a,**k): pass
            def completion(self,*a,**k): return [{"label":"ThingType","kind":22},{"label":"memberMethod","kind":2}]
            def stop(self): pass
        manager=AsyncLSPCompletion("x",".",client_factory=Fake)
        event=threading.Event(); results=[]
        manager.request("key","f.swift","value.",6,lambda items,error:(results.append((items,error)),event.set()))
        deadline=time.monotonic()+1.5
        while not event.is_set() and time.monotonic()<deadline:
            for callback,items,error,*_ in manager.poll(): callback(items,error)
            event.wait(.01)
        self.assertTrue(event.is_set())
        self.assertIsNone(results[0][1])
        self.assertEqual([i.label for i in results[0][0]],["memberMethod","ThingType"])
        manager.shutdown()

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
