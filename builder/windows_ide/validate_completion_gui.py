"""Windows Tk GUI smoke coverage for completion snippet acceptance/navigation."""
from pathlib import Path
import tkinter as tk

from builder.windows_ide.main import SwiftStudioApp
from builder.windows_ide.swift_completion import CompletionItem


def run():
    root = tk.Tk()
    root.withdraw()
    app = SwiftStudioApp(root)
    path = Path("SnippetSmoke.swift")
    tab = app._create_editor_tab(path)
    editor = app.editors[str(path)]["editor"]
    editor.insert("1.0", "func na")
    editor.mark_set("insert", "end-1c")

    listing = tk.Listbox(root)
    listing.insert("end", "function snippet")
    listing.selection_set(0)
    app._completion_list = listing
    app._completion_editor = editor
    app._completion_items = [
        CompletionItem(
            "function snippet",
            "func name(arg: Type) {  }",
            "snippet",
            "",
            ((1, 5, 9), (2, 10, 13), (3, 15, 19)),
            22,
        )
    ]
    app._insert_completion()
    content = editor.get("1.0", "end-1c")
    if content != "func name(arg: Type) {  }":
        raise AssertionError(f"completion insertion text mismatch: {content!r}")
    selected = editor.get("sel.first", "sel.last")
    if selected != "name":
        raise AssertionError(f"first placeholder selection mismatch: {selected!r}")
    app._snippet_next()
    selected = editor.get("sel.first", "sel.last")
    if selected != "arg":
        raise AssertionError(f"second placeholder selection mismatch: {selected!r}")
    app._snippet_previous()
    selected = editor.get("sel.first", "sel.last")
    if selected != "name":
        raise AssertionError(f"Shift-Tab navigation mismatch: {selected!r}")
    app._snippet_next()
    app._snippet_next()
    app._snippet_next()
    if app._snippet_marks:
        raise AssertionError("snippet navigation did not exit after final Tab")
    if editor.index("insert") != "1.23":
        raise AssertionError(f"final cursor placement mismatch: {editor.index('insert')}")
    root.destroy()
    print("Completion snippet GUI smoke passed: insertion, placeholder selection, forward/back navigation and $0 cursor.")


if __name__ == "__main__":
    run()
