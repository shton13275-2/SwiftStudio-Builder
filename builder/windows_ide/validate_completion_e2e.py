"""Windows GUI completion end-to-end harness for C9 (mock LSP, real Tk editor)."""
from pathlib import Path
import json, os, sys, tempfile, time, tkinter as tk
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import builder.windows_ide.main as main_module
from builder.windows_ide.main import SwiftStudioApp
from builder.windows_ide.async_lsp_completion import AsyncLSPCompletion
from builder.windows_ide.swift_completion import detect_sourcekit_lsp
class FakeLSPClient:
    starts=0
    def __init__(self,executable,request_timeout=6.0): pass
    def start(self,workspace):
        type(self).starts+=1
        if type(self).starts==1: raise RuntimeError("C9 injected first-start failure for recovery test")
    @staticmethod
    def path_to_uri(path): return Path(path).resolve().as_uri()
    def open_document(self,path,text,version=1): pass
    def change_document(self,uri,text,version=2): pass
    def completion(self,uri,line,character,timeout=6.0,cancel_event=None):
        return [{"label":"LocalWidget","insertText":"LocalWidget","kind":7},{"label":"LocalFunction","insertText":"LocalFunction","kind":3}]
    def stop(self): pass
def wait_until(root,predicate,timeout=8):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        root.update()
        if predicate(): return True
        time.sleep(.025)
    root.update(); return bool(predicate())
def labels(app):
    if not app._completion_list or not app._completion_list.winfo_exists(): return []
    return [app._completion_list.get(i) for i in range(app._completion_list.size())]
def run():
    report={"stage":"C9","runner":"Windows GitHub Actions GUI runner","real_sourcekit_lsp":detect_sourcekit_lsp(),"checks":{},
            "notes":["UI integration uses deterministic mock LSP for repeatable checks.","Does not prove real SourceKit-LSP semantic completion or manual desktop use."]}
    root=tk.Tk(); root.title("SwiftStudio C9 GUI E2E"); app=SwiftStudioApp(root)
    try:
        with tempfile.TemporaryDirectory(prefix="swiftstudio-c9-") as tmp:
            project=Path(tmp)/"C9Project"; project.mkdir()
            source=project/"Main.swift"
            source.write_text("struct LocalWidget {}"+chr(10)+"struct LocalFunction {}"+chr(10)+chr(10)+"pri",encoding="utf-8")
            app.open_project_path(project,confirmed=True)
            report["checks"]["project_open"]=app.project_dir==project and bool(app.tree.get_children())
            root_node=app.tree.get_children()[0]
            file_node=next(n for n in app.tree.get_children(root_node) if Path(app.tree.item(n,"values")[0])==source)
            app.tree.selection_set(file_node); app._tree_selected()
            editor=app.editors[str(source)]["editor"]; root.update()
            report["checks"]["swift_file_open"]=editor.get("1.0","end-1c").endswith("pri")
            main_module.detect_sourcekit_lsp=lambda:"mock-sourcekit-lsp"
            app._lsp_completion=AsyncLSPCompletion("mock-sourcekit-lsp",str(project),client_factory=FakeLSPClient)
            editor.mark_set("insert","end-1c"); app._completion_manual(SimpleNamespace(widget=editor))
            report["checks"]["static_fallback_popup"]=bool(app._completion_popup and labels(app))
            report["checks"]["first_lsp_failure_logged"]=wait_until(root,lambda:"injected first-start failure" in app.output.get("1.0","end"))
            editor.delete("1.0","end"); editor.insert("1.0","Local"); editor.mark_set("insert","end-1c")
            app._show_completion(editor,force=True)
            recovered=wait_until(root,lambda:"LocalWidget" in labels(app) and "LocalFunction" in labels(app))
            report["checks"]["lsp_recovery_project_symbols"]=recovered
            if recovered:
                app._completion_list.selection_clear(0,"end"); app._completion_list.selection_set(0)
                app._completion_key_press(SimpleNamespace(widget=editor,keysym="Down",state=0))
                report["checks"]["popup_down_navigation"]=app._completion_list.curselection()==(1,)
                app._completion_key_press(SimpleNamespace(widget=editor,keysym="Up",state=0))
                report["checks"]["popup_up_navigation"]=app._completion_list.curselection()==(0,)
                app._completion_key_press(SimpleNamespace(widget=editor,keysym="Return",state=0))
                report["checks"]["completion_accept"]=editor.get("1.0","end-1c").endswith("LocalWidget")
            else:
                for k in ("popup_down_navigation","popup_up_navigation","completion_accept"): report["checks"][k]=False
            report["checks"]["lsp_client_recreated"]=FakeLSPClient.starts>=2
            report["checks"]["static_fallback_after_failure"]=report["checks"]["static_fallback_popup"] and report["checks"]["first_lsp_failure_logged"]
            report["result"]="PASS" if all(report["checks"].values()) else "FAIL"
    finally:
        try:
            if app._lsp_completion: app._lsp_completion.shutdown()
        except Exception: pass
        try: root.destroy()
        except tk.TclError: pass
    path=Path(os.environ.get("C9_REPORT_PATH","c9_completion_e2e_report.json"))
    path.write_text(json.dumps(report,indent=2),encoding="utf-8"); print(json.dumps(report,indent=2))
    if report.get("result")!="PASS": raise SystemExit("C9 Windows editor GUI E2E failed")
if __name__=="__main__": run()
