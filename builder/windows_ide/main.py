"""Early Windows UI prototype for SwiftStudio (Tkinter)."""
from pathlib import Path
import os
import uuid
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

try:
    from .project_templates import sanitize_project_name, write_project
    from .editor_helpers import SWIFT_PATTERNS, line_number_text, find_swift_tokens, project_tree_entries, completion_popup_position
    from .credential_store import load_github_token, store_github_token
    from .source_submission import collect_submission_files
    from .sync_preview import build_sync_preview
    from ..integration.github_actions_client import GitHubActionsClient, GitHubAPIError
    from .artifact_inspection import inspect_artifact_zip
    from .swift_completion import completion_candidates, completion_prefix, completion_suffix, detect_sourcekit_lsp
    from .async_lsp_completion import AsyncLSPCompletion
    from .swiftui_mirror_renderer import SwiftUIMirrorPreview
except ImportError:  # Running this file directly from the repository root
    from project_templates import sanitize_project_name, write_project
    from editor_helpers import SWIFT_PATTERNS, line_number_text, find_swift_tokens, project_tree_entries, completion_popup_position
    from credential_store import load_github_token, store_github_token
    from source_submission import collect_submission_files
    from sync_preview import build_sync_preview
    from builder.integration.github_actions_client import GitHubActionsClient, GitHubAPIError
    from builder.windows_ide.artifact_inspection import inspect_artifact_zip
    from builder.windows_ide.swift_completion import completion_candidates, completion_prefix, completion_suffix, detect_sourcekit_lsp
    from builder.windows_ide.async_lsp_completion import AsyncLSPCompletion
    from builder.windows_ide.swiftui_mirror_renderer import SwiftUIMirrorPreview


class SwiftStudioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SwiftStudio — Windows Prototype")
        self.root.geometry("1100x720")
        self.project_dir = None
        self.current_file = None
        self.editors = {}
        self._highlight_jobs = {}
        self._completion_popup = None
        self._completion_list = None
        self._completion_items = []
        self._completion_editor = None
        self._completion_job = None
        self._snippet_marks = []
        self._snippet_index = 0
        self._snippet_editor = None
        self._snippet_final_mark = None
        self._lsp_completion = None
        self._lsp_request_key = None
        self._completion_snapshot = None
        self._mirror_preview = None
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)
        self.github_client = None
        self.github_repository = None
        self.github_branch = None
        self.last_workflow_run_id = None
        self.last_workflow_run_url = None
        self._cloud_poll_job = None
        self._cloud_poll_run_id = None
        self._cloud_poll_interval_ms = 20000
        self._cloud_poll_inflight = False
        self._build_ui()
        self.root.after(50, self._poll_lsp_completion)

    def _build_ui(self):
        toolbar = ttk.Frame(self.root, padding=6)
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="New Project", command=self.new_project).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Open Project", command=self.open_project).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Save", command=self.save_file).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Save All", command=self.save_all).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Close Tab", command=self.close_active_tab).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Connect GitHub", command=self.connect_github).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Submit Source", command=self.submit_project).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Preview Sync", command=self.preview_source_sync).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Build (Cloud)", command=self.start_cloud_build).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Check Build", command=self.check_cloud_build).pack(side="left", padx=3)
        self.cloud_track_button = ttk.Button(toolbar, text="Auto Track", command=self.toggle_cloud_tracking)
        self.cloud_track_button.pack(side="left", padx=3)
        ttk.Button(toolbar, text="Check Swift LSP", command=self._check_sourcekit_lsp).pack(side="left", padx=3)

        split = ttk.Panedwindow(self.root, orient="horizontal")
        split.pack(fill="both", expand=True)
        left = ttk.Frame(split, width=240)
        right = ttk.Frame(split)
        split.add(left, weight=1)
        split.add(right, weight=4)
        ttk.Label(left, text="PROJECT FILES", padding=(8, 8)).pack(anchor="w")
        self.tree = ttk.Treeview(left, show="tree")
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.tree.bind("<<TreeviewSelect>>", self._tree_selected)

        self.notebook = ttk.Notebook(right)
        self.notebook.pack(fill="both", expand=True)
        self.notebook.bind("<<NotebookTabChanged>>", self._tab_changed)
        status = ttk.Frame(self.root, padding=(6, 3))
        status.pack(fill="x")
        self.status_var = tk.StringVar(value="No project open")
        ttk.Label(status, textvariable=self.status_var).pack(side="left")
        self.cursor_var = tk.StringVar(value="Ln 1, Col 1")
        ttk.Label(status, textvariable=self.cursor_var).pack(side="right")
        self.output = tk.Text(self.root, height=5, state="disabled", font=("Consolas", 9))
        self.output.pack(fill="x")

    def _display_tab_name(self, path: Path) -> str:
        if self.project_dir:
            try:
                return path.relative_to(self.project_dir).as_posix()
            except ValueError:
                pass
        return path.name

    def _refresh_tab_title(self, data):
        title = self._display_tab_name(data["path"])
        if data["dirty"]:
            title = "* " + title
        self.notebook.tab(data["tab"], text=title)

    def _create_editor_tab(self, path: Path):
        tab = ttk.Frame(self.notebook)
        editor_frame = ttk.Frame(tab)
        editor_frame.pack(fill="both", expand=True)
        gutter = tk.Text(
            editor_frame, width=5, padx=5, takefocus=0, borderwidth=0,
            background="#252526", foreground="#858585", state="disabled",
            wrap="none", font=("Consolas", 11),
        )
        gutter.pack(side="left", fill="y")
        editor = tk.Text(editor_frame, wrap="none", undo=True, font=("Consolas", 11))
        editor.pack(side="left", fill="both", expand=True)
        ybar = ttk.Scrollbar(editor_frame, orient="vertical")
        ybar.pack(side="right", fill="y")
        xbar = ttk.Scrollbar(tab, orient="horizontal", command=editor.xview)
        xbar.pack(fill="x")
        editor.configure(
            yscrollcommand=lambda first, last: self._sync_scroll(editor, gutter, ybar, first, last),
            xscrollcommand=xbar.set,
        )
        ybar.configure(command=lambda *args: self._scroll_pair(editor, gutter, *args))
        for tag, color in {
            "keyword": "#569CD6", "type": "#4EC9B0", "number": "#B5CEA8",
            "string": "#CE9178", "comment": "#6A9955",
        }.items():
            editor.tag_configure(tag, foreground=color)
        editor.bind("<KeyRelease>", self._editor_changed)
        editor.bind("<KeyRelease>", self._completion_key_release, add="+")
        editor.bind("<Control-space>", self._completion_manual, add="+")
        editor.bind("<KeyPress>", self._completion_key_press, add="+")
        editor.bind("<Shift-Tab>", self._snippet_previous, add="+")
        editor.bind("<ButtonRelease-1>", self._update_cursor_status)
        editor.bind("<MouseWheel>", self._mousewheel_sync)
        self.notebook.add(tab, text=self._display_tab_name(path))
        self.editors[str(path)] = {
            "path": path, "tab": tab, "editor": editor, "gutter": gutter,
            "scrollbar": ybar, "saved_content": "", "dirty": False,
        }
        self.notebook.select(tab)
        return editor

    def _open_swiftui_mirror(self):
        editor = self._active_editor()
        if not editor:
            messagebox.showinfo("SwiftUI Mirror", "Open a Swift file first.")
            return
        data = self._editor_data(editor)
        if not data or data["path"].suffix.lower() != ".swift":
            messagebox.showinfo("SwiftUI Mirror", "Select an open Swift source tab.")
            return
        if self._mirror_preview and self._mirror_preview.window.winfo_exists():
            self._mirror_preview.window.lift()
            self._mirror_preview.schedule_refresh(0)
            return
        self._mirror_preview = SwiftUIMirrorPreview(
            self.root, lambda: (self._active_editor().get("1.0", "end-1c") if self._active_editor() else "")
        )

    def _check_sourcekit_lsp(self):
        path = detect_sourcekit_lsp()
        if path:
            messagebox.showinfo(
                "Swift Language Server",
                "SourceKit-LSP executable found:\n" + path
                + "\n\nEditor completion will use asynchronous LSP requests when available; static candidates remain the fallback.",
            )
        else:
            messagebox.showinfo(
                "Swift Language Server",
                "SourceKit-LSP was not found. Install the official Swift Windows toolchain "
                "or configure it on PATH. Local fallback completion remains available.",
            )

    def _completion_manual(self, event=None):
        editor = event.widget if event and isinstance(event.widget, tk.Text) else self._active_editor()
        if editor:
            self._show_completion(editor, force=True)
        return "break"

    def _completion_key_release(self, event):
        editor = event.widget
        if event.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R",
                            "Left", "Right", "Up", "Down", "Home", "End", "Escape", "Return", "Tab"):
            return None
        if event.keysym == "period":
            self.root.after_idle(lambda: self._show_completion(editor, force=True, member=True))
            return None
        if event.char and (event.char.isalnum() or event.char in ("_", "@")):
            if self._completion_job:
                self.root.after_cancel(self._completion_job)
            self._completion_job = self.root.after(280, lambda: self._show_completion(editor))
        elif event.keysym == "BackSpace":
            self.root.after_idle(lambda: self._show_completion(editor))
        else:
            self._hide_completion()
        return None

    def _completion_key_press(self, event):
        if event.keysym == "Tab" and self._snippet_marks:
            if event.state & 0x1:
                self._snippet_previous()
            else:
                self._snippet_next()
            return "break"
        if not self._completion_popup or not self._completion_list:
            return None
        if event.keysym in ("Escape",):
            self._hide_completion()
            return "break"
        if event.keysym in ("Return", "Tab"):
            self._insert_completion()
            return "break"
        if event.keysym in ("Up", "Down"):
            current = self._completion_list.curselection()
            index = current[0] if current else 0
            size = self._completion_list.size()
            if size:
                index += -1 if event.keysym == "Up" else 1
                index %= size
            if size:
                self._completion_list.selection_clear(0, "end")
                self._completion_list.selection_set(index)
                self._completion_list.activate(index)
            return "break"
        return None

    def _show_completion(self, editor, force=False, member=False):
        self._completion_job = None
        if not editor.winfo_exists(): return
        data = self._editor_data(editor)
        if not data or data["path"].suffix.lower() != ".swift":
            self._hide_completion(); return
        before = editor.get("insert linestart", "insert")
        prefix = completion_prefix(before)
        if not force and len(prefix) < 2:
            self._hide_completion(); return
        if not member:
            member = before[:len(before)-len(prefix)].rstrip().endswith(".")
        static_items = completion_candidates(prefix, member_context=member, limit=25)
        if static_items: self._display_completion_items(editor, static_items)
        else: self._hide_completion()
        executable = detect_sourcekit_lsp()
        if not executable or not self.project_dir: return
        if self._lsp_completion is None:
            self._lsp_completion = AsyncLSPCompletion(executable, str(self.project_dir))
        key = str(data["path"]); snapshot = editor.get("1.0", "end-1c"); cursor = editor.index("insert")
        self._completion_snapshot = (editor, snapshot, cursor); self._lsp_request_key = key
        def apply(items, error):
            if self._completion_snapshot != (editor, snapshot, cursor):
                return
            if error:
                self._log(f"SourceKit-LSP completion unavailable; static fallback retained: {error}")
                return
            if editor.winfo_exists() and items:
                self._display_completion_items(editor, items)
        self._lsp_completion.request(key, data["path"], snapshot, len(editor.get("1.0","insert")), apply)

    def _display_completion_items(self, editor, items):
        if not items: return
        if self._completion_popup is None or not self._completion_popup.winfo_exists():
            popup=tk.Toplevel(self.root); popup.withdraw(); popup.overrideredirect(True); popup.attributes("-topmost",True)
            listing=tk.Listbox(popup,height=min(8,len(items)),width=32,font=("Consolas",10),exportselection=False)
            listing.pack(fill="both",expand=True); listing.bind("<Double-Button-1>",lambda _e:self._insert_completion())
            self._completion_popup,self._completion_list=popup,listing
        listing=self._completion_list
        labels=[it.label+(" — "+it.detail if it.detail else "") for it in items]
        listing.configure(width=max(24,min(58,max(len(x) for x in labels))),height=min(8,len(items)))
        listing.delete(0,"end")
        for label in labels: listing.insert("end",label)
        listing.selection_clear(0,"end"); listing.selection_set(0); listing.activate(0)
        self._completion_items=items; self._completion_editor=editor
        bbox=editor.bbox("insert")
        if bbox:
            x,y,_w,h=bbox
            anchor_x=editor.winfo_rootx()+x
            anchor_y=editor.winfo_rooty()+y
            self._completion_popup.update_idletasks()
            popup_w=self._completion_popup.winfo_reqwidth()
            popup_h=self._completion_popup.winfo_reqheight()
            px,py=completion_popup_position(anchor_x,anchor_y,h,popup_w,popup_h,editor.winfo_screenwidth(),editor.winfo_screenheight())
            self._completion_popup.geometry(f"+{px}+{py}")
        self._completion_popup.deiconify()

    def _poll_lsp_completion(self):
        if self._lsp_completion:
            for cb,items,error,*_ in self._lsp_completion.poll():
                try: cb(items,error)
                except Exception: pass
        if self.root.winfo_exists(): self.root.after(50,self._poll_lsp_completion)

    def _insert_completion(self):
        if not self._completion_editor or not self._completion_list:
            return
        selected = self._completion_list.curselection()
        if not selected or selected[0] >= len(self._completion_items):
            return
        item = self._completion_items[selected[0]]
        editor = self._completion_editor
        before = editor.get("insert linestart", "insert")
        after = editor.get("insert", "insert lineend")
        prefix = completion_prefix(before)
        suffix = completion_suffix(after)
        editor.delete(f"insert-{len(prefix)}c", f"insert+{len(suffix)}c")
        start_index = editor.index("insert")
        editor.insert("insert", item.insert_text)
        self._clear_snippet_marks()
        if item.snippet_placeholders:
            self._snippet_editor = editor
            self._snippet_marks = []
            for number, start, end in item.snippet_placeholders:
                start_mark = f"swiftstudio_snippet_{id(editor)}_{len(self._snippet_marks)}_start"
                end_mark = f"swiftstudio_snippet_{id(editor)}_{len(self._snippet_marks)}_end"
                editor.mark_set(start_mark, f"{start_index}+{start}c")
                editor.mark_set(end_mark, f"{start_index}+{end}c")
                editor.mark_gravity(start_mark, "left")
                editor.mark_gravity(end_mark, "right")
                self._snippet_marks.append((number, start_mark, end_mark))
            self._snippet_marks.sort(key=lambda entry: entry[0])
            self._snippet_index = 0
            if item.snippet_final_cursor is not None:
                self._snippet_final_mark = f"swiftstudio_snippet_final_{id(editor)}"
                editor.mark_set(self._snippet_final_mark, f"{start_index}+{item.snippet_final_cursor}c")
                editor.mark_gravity(self._snippet_final_mark, "left")
            self._snippet_select_current()
        elif item.snippet_final_cursor is not None:
            editor.mark_set("insert", f"{start_index}+{item.snippet_final_cursor}c")
        else:
            editor.mark_set("insert", f"{start_index}+{len(item.insert_text)}c")
        self._hide_completion()
        self._editor_changed(type("EditorEvent", (), {"widget": editor})())
        self._update_cursor_status()

    def _clear_snippet_marks(self):
        editor = self._snippet_editor
        if editor:
            for _, start_mark, end_mark in self._snippet_marks:
                for mark in (start_mark, end_mark):
                    try: editor.mark_unset(mark)
                    except tk.TclError: pass
        self._snippet_marks = []
        self._snippet_index = 0
        self._snippet_editor = None
        if editor and self._snippet_final_mark:
            try: editor.mark_unset(self._snippet_final_mark)
            except tk.TclError: pass
        self._snippet_final_mark = None

    def _snippet_select_current(self):
        if not self._snippet_editor or not self._snippet_marks: return
        _, start_mark, end_mark = self._snippet_marks[self._snippet_index]
        editor = self._snippet_editor
        editor.tag_remove("swiftstudio_snippet_active", "1.0", "end")
        editor.tag_add("swiftstudio_snippet_active", start_mark, end_mark)
        editor.tag_configure("swiftstudio_snippet_active", background="#CDE8FF")
        editor.mark_set("insert", end_mark)
        editor.tag_remove("sel", "1.0", "end")
        editor.tag_add("sel", start_mark, end_mark)
        editor.see(start_mark)

    def _snippet_next(self):
        if not self._snippet_marks: return False
        self._snippet_index += 1
        if self._snippet_index >= len(self._snippet_marks):
            editor = self._snippet_editor
            self._clear_snippet_marks()
            if editor:
                editor.tag_remove("swiftstudio_snippet_active", "1.0", "end")
                editor.tag_remove("sel", "1.0", "end")
                if self._snippet_final_mark:
                    editor.mark_set("insert", self._snippet_final_mark)
            return False
        self._snippet_select_current()
        return True

    def _snippet_previous(self, event=None):
        if self._snippet_marks:
            self._snippet_index = max(0, self._snippet_index - 1)
            self._snippet_select_current()
            return "break"
        return None

    def _hide_completion(self):
        if self._lsp_completion and self._lsp_request_key:
            self._lsp_completion.cancel(self._lsp_request_key)
        self._completion_snapshot = None
        if self._completion_popup and self._completion_popup.winfo_exists():
            self._completion_popup.withdraw()
        self._completion_items = []
        self._completion_editor = None

    def _scroll_pair(self, editor, gutter, *args):
        editor.yview(*args)
        gutter.yview(*args)

    def _sync_scroll(self, editor, gutter, scrollbar, first, last):
        scrollbar.set(first, last)
        gutter.yview_moveto(first)

    def _mousewheel_sync(self, event):
        editor = event.widget
        data = self._editor_data(editor)
        if data:
            self.root.after_idle(lambda: data["gutter"].yview_moveto(editor.yview()[0]))
        return None

    def _editor_data(self, editor):
        for data in self.editors.values():
            if data["editor"] is editor:
                return data
        return None

    def _editor_changed(self, event=None):
        editor = event.widget if event else self._active_editor()
        if not editor:
            return
        data = self._editor_data(editor)
        if data:
            if self._lsp_completion: self._lsp_completion.cancel(str(data["path"]))
            self._update_line_numbers(editor, data["gutter"])
            current = editor.get("1.0", "end-1c")
            data["dirty"] = current != data["saved_content"]
            self._refresh_tab_title(data)
        self._update_cursor_status(event)
        if self._mirror_preview and self._mirror_preview.window.winfo_exists():
            self._mirror_preview.schedule_refresh(600)
        if editor in self._highlight_jobs:
            self.root.after_cancel(self._highlight_jobs[editor])
        self._highlight_jobs[editor] = self.root.after(120, lambda: self._highlight_swift(editor))

    def _update_line_numbers(self, editor, gutter):
        numbered = line_number_text(editor.get("1.0", "end-1c"))
        gutter.configure(state="normal")
        gutter.delete("1.0", "end")
        gutter.insert("1.0", numbered)
        gutter.configure(state="disabled")
        gutter.yview_moveto(editor.yview()[0])

    def _highlight_swift(self, editor):
        self._highlight_jobs.pop(editor, None)
        data = self._editor_data(editor)
        if not data or data["path"].suffix != ".swift":
            return
        for tag in SWIFT_PATTERNS:
            editor.tag_remove(tag, "1.0", "end")
        content = editor.get("1.0", "end-1c")
        for tag, start, end in find_swift_tokens(content):
            editor.tag_add(tag, f"1.0+{start}c", f"1.0+{end}c")

    def _active_editor(self):
        selected = self.notebook.select()
        for data in self.editors.values():
            if str(data["tab"]) == selected:
                return data["editor"]
        return None

    def _active_data(self):
        editor = self._active_editor()
        return self._editor_data(editor) if editor else None

    def _tab_changed(self, _event=None):
        data = self._active_data()
        if data:
            self.current_file = data["path"]
            marker = " (modified)" if data["dirty"] else ""
            self.status_var.set(f"Editing: {data['path']}{marker}")
            self._update_cursor_status()
            if self._mirror_preview and self._mirror_preview.window.winfo_exists():
                self._mirror_preview.schedule_refresh(0)
        else:
            self.current_file = None
            self.status_var.set("No file open")
            self.cursor_var.set("Ln 1, Col 1")

    def _update_cursor_status(self, event=None):
        editor = event.widget if event and isinstance(event.widget, tk.Text) else self._active_editor()
        if not editor:
            return
        row, column = editor.index("insert").split(".")
        self.cursor_var.set(f"Ln {row}, Col {int(column) + 1}")

    def new_project(self):
        if not self._confirm_all_dirty():
            return
        name = simpledialog.askstring("New Swift Project", "Project name:")
        if not name:
            return
        try:
            safe_name = sanitize_project_name(name)
        except ValueError as exc:
            messagebox.showerror("Invalid project name", str(exc))
            return
        folder = filedialog.askdirectory(title="Choose location for the project")
        if not folder:
            return
        destination = Path(folder) / safe_name
        if destination.exists():
            messagebox.showerror("Project exists", "That folder already exists. Choose another name or location.")
            return
        try:
            write_project(destination, name)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Could not create project", str(exc))
            return
        self.open_project_path(destination, confirmed=True)

    def open_project(self):
        if not self._confirm_all_dirty():
            return
        folder = filedialog.askdirectory(title="Open Swift project folder")
        if folder:
            self.open_project_path(Path(folder), confirmed=True)

    def _confirm_all_dirty(self):
        dirty = [data for data in self.editors.values() if data["dirty"]]
        if not dirty:
            return True
        answer = messagebox.askyesnocancel(
            "Unsaved changes",
            f"{len(dirty)} file(s) have unsaved changes. Save all before continuing?",
        )
        if answer is None:
            return False
        if answer:
            return self.save_all()
        return True

    def _on_window_close(self):
        if self._confirm_all_dirty():
            self._stop_cloud_tracking()
            if self._lsp_completion:
                self._lsp_completion.shutdown()
                self._lsp_completion = None
            self.root.destroy()

    def open_project_path(self, path: Path, confirmed=False):
        if not confirmed and not self._confirm_all_dirty():
            return
        if self._lsp_completion:
            self._lsp_completion.shutdown()
            self._lsp_completion = None
        for editor, job in list(self._highlight_jobs.items()):
            self.root.after_cancel(job)
            self._highlight_jobs.pop(editor, None)
        for data in list(self.editors.values()):
            self.notebook.forget(data["tab"])
            data["tab"].destroy()
        self.editors.clear()
        self.project_dir = path
        self.current_file = None
        self.tree.delete(*self.tree.get_children())
        root_node = self.tree.insert("", "end", text=path.name, open=True, values=(str(path),))
        nodes = {".": root_node}
        for relative, name, full_path, is_dir in project_tree_entries(path):
            parent = str(Path(relative).parent).replace("\\", "/")
            parent_node = root_node if parent == "." else nodes.get(parent, root_node)
            if is_dir:
                node = self.tree.insert(parent_node, "end", text=name, open=False, values=(str(full_path),))
                nodes[relative] = node
            else:
                self.tree.insert(parent_node, "end", text=name, values=(str(full_path),))
        self.status_var.set(f"Project: {path}")
        self.cursor_var.set("Ln 1, Col 1")
        self._log(f"Opened project: {path}")

    def _tree_selected(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        if not values:
            return
        file_path = Path(values[0])
        if not file_path.is_file():
            return
        key = str(file_path)
        if key in self.editors:
            self.notebook.select(self.editors[key]["tab"])
            return
        try:
            content = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            messagebox.showerror("Open file failed", str(exc))
            return
        editor = self._create_editor_tab(file_path)
        editor.insert("1.0", content)
        data = self.editors[key]
        data["saved_content"] = content
        data["dirty"] = False
        self._update_line_numbers(editor, data["gutter"])
        self._highlight_swift(editor)
        self._refresh_tab_title(data)
        self._tab_changed()

    def _save_data(self, data):
        editor = data["editor"]
        content = editor.get("1.0", "end-1c")
        try:
            data["path"].write_text(content, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Save failed", f"{data['path']}\n\n{exc}")
            return False
        data["saved_content"] = content
        data["dirty"] = False
        self._refresh_tab_title(data)
        self._log(f"Saved: {data['path']}")
        return True

    def save_file(self):
        data = self._active_data()
        if not data:
            messagebox.showinfo("Save", "Open a file in the editor first.")
            return False
        if not self._save_data(data):
            return False
        self.status_var.set(f"Saved: {data['path']}")
        return True

    def save_all(self):
        for data in list(self.editors.values()):
            if data["dirty"] and not self._save_data(data):
                return False
        self._log("Save All completed.")
        return True

    def close_active_tab(self):
        data = self._active_data()
        if not data:
            return
        if data["dirty"]:
            answer = messagebox.askyesnocancel(
                "Unsaved changes",
                f"Save changes to {self._display_tab_name(data['path'])} before closing?",
            )
            if answer is None:
                return
            if answer and not self._save_data(data):
                return
        key = str(data["path"])
        editor = data["editor"]
        if editor in self._highlight_jobs:
            self.root.after_cancel(self._highlight_jobs.pop(editor))
        self.notebook.forget(data["tab"])
        data["tab"].destroy()
        self.editors.pop(key, None)
        self._tab_changed()
        self._log(f"Closed: {data['path']}")

    def connect_github(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Connect GitHub")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        frame = ttk.Frame(dialog, padding=12)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Repository (owner/name)").grid(row=0, column=0, sticky="w", pady=(0, 4))
        repository_var = tk.StringVar(value=self.github_repository or "")
        repository_entry = ttk.Entry(frame, textvariable=repository_var, width=42)
        repository_entry.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(frame, text="Branch").grid(row=2, column=0, sticky="w", pady=(0, 4))
        branch_var = tk.StringVar(value="main")
        branch_entry = ttk.Combobox(frame, textvariable=branch_var, width=40, state="readonly", values=("main",))
        branch_entry.grid(row=3, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(frame, text="Fine-grained Personal Access Token").grid(row=4, column=0, sticky="w", pady=(0, 4))
        token_var = tk.StringVar()
        token_entry = ttk.Entry(frame, textvariable=token_var, width=42, show="*")
        token_entry.grid(row=5, column=0, sticky="ew", pady=(0, 6))
        ttk.Label(
            frame,
            text="Leave the token blank to use one already stored in Windows Credential Manager.",
            wraplength=330,
        ).grid(row=6, column=0, sticky="w", pady=(0, 12))

        buttons = ttk.Frame(frame)
        buttons.grid(row=7, column=0, sticky="e")

        verified = {}

        verified = {}
        verification_inflight = {"value": False}

        def finish_verification(result):
            verification_inflight["value"] = False
            if not dialog.winfo_exists():
                return
            connect_button.configure(state="normal")
            client, canonical_name, branches, default_branch, token, error = result
            if error:
                messagebox.showerror("GitHub connection failed", error, parent=dialog)
                self._log(f"GitHub repository verification failed: {error}")
                return
            branch_entry.configure(values=branches, state="readonly")
            branch_var.set(default_branch if default_branch in branches else branches[0])
            verified.update(client=client, repository=canonical_name, token=token)
            repository_entry.configure(state="disabled")
            token_entry.configure(state="disabled")
            connect_button.configure(text="Confirm Connection")
            self.status_var.set(f"Verified GitHub repository: {canonical_name}")
            self._log(f"Repository verified. Choose a branch to connect: {canonical_name}")

        def connect():
            if not verified.get("client"):
                if verification_inflight["value"]:
                    return
                repository = repository_var.get().strip()
                token = token_var.get().strip()
                try:
                    if not token:
                        token = load_github_token()
                    if not token:
                        raise ValueError("Enter a token or store one in Windows Credential Manager first.")
                    client = GitHubActionsClient(token=token)
                except (ValueError, RuntimeError) as exc:
                    messagebox.showerror("GitHub connection failed", str(exc), parent=dialog)
                    return
                verification_inflight["value"] = True
                connect_button.configure(state="disabled")
                self.status_var.set("Verifying repository and loading branches…")

                def worker():
                    try:
                        repository_info = client.get_repository(repository)
                        canonical_name = repository_info.get("full_name")
                        if not canonical_name:
                            raise GitHubAPIError("GitHub did not return a repository name.")
                        branches = client.list_branches(canonical_name)
                        if not branches:
                            raise GitHubAPIError("No accessible branches were found in this repository.")
                        default_branch = repository_info.get("default_branch") or "main"
                        result = (client, canonical_name, branches, default_branch, token, None)
                    except (ValueError, RuntimeError, GitHubAPIError) as exc:
                        result = (None, None, None, None, None, str(exc))
                    try:
                        self.root.after(0, lambda: finish_verification(result))
                    except tk.TclError:
                        return

                threading.Thread(target=worker, daemon=True).start()
                return

            try:
                store_github_token(verified["token"])
            except (RuntimeError, ValueError) as exc:
                messagebox.showerror("Credential storage failed", str(exc), parent=dialog)
                return
            self.github_client = verified["client"]
            self.github_repository = verified["repository"]
            self.github_branch = branch_var.get()
            self.status_var.set(f"GitHub connected: {self.github_repository} ({self.github_branch})")
            self._log(f"Connected to GitHub repository: {self.github_repository} / branch {self.github_branch}")
            dialog.destroy()

        ttk.Button(buttons, text="Cancel", command=dialog.destroy).pack(side="right", padx=(6, 0))
        connect_button = ttk.Button(buttons, text="Verify Repository", command=connect)
        connect_button.pack(side="right")
        repository_entry.focus_set()
        dialog.bind("<Return>", lambda _event: connect())

    def submit_project(self):
        if not self.project_dir:
            messagebox.showinfo("Submit Source", "Open a project first.")
            return
        if not self.github_client or not self.github_repository or not self.github_branch:
            messagebox.showinfo("Submit Source", "Connect GitHub and select a repository and branch first.")
            return
        if not self.save_all():
            return
        try:
            files = collect_submission_files(self.project_dir)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Source selection failed", str(exc))
            return
        if not files:
            messagebox.showwarning("No files selected", "No eligible text files were found. Nothing was uploaded.")
            return

        total_bytes = sum(item.size_bytes for item in files)
        preview = tk.Toplevel(self.root)
        preview.title("Review Source Submission")
        preview.transient(self.root)
        preview.grab_set()
        preview.geometry("680x500")
        frame = ttk.Frame(preview, padding=12)
        frame.pack(fill="both", expand=True)
        ttk.Label(
            frame,
            text=f"Repository: {self.github_repository}\nBranch: {self.github_branch}\n"
                 f"Files: {len(files)}  |  Total: {total_bytes:,} bytes",
            justify="left",
        ).pack(anchor="w", pady=(0, 10))
        ttk.Label(frame, text="Selected files (filtered files are not listed):").pack(anchor="w")
        listing_frame = ttk.Frame(frame)
        listing_frame.pack(fill="both", expand=True, pady=(4, 10))
        listing = tk.Listbox(listing_frame, selectmode="none", font=("Consolas", 9))
        listing_scroll = ttk.Scrollbar(listing_frame, orient="vertical", command=listing.yview)
        listing.configure(yscrollcommand=listing_scroll.set)
        listing.pack(side="left", fill="both", expand=True)
        listing_scroll.pack(side="right", fill="y")
        for item in files:
            tags = []
            if item.is_binary:
                tags.append("BINARY")
            if item.relative_path.startswith(".github/workflows/") and Path(item.relative_path).suffix.lower() in {".yml", ".yaml"}:
                tags.append("WORKFLOW CONFIG")
            if item.review_warning:
                tags.append("REVIEW WARNING")
            suffix = f"  [{', '.join(tags)}]" if tags else ""
            listing.insert("end", f"{item.relative_path}  ({item.size_bytes:,} bytes){suffix}")
        review_warnings = [item.relative_path for item in files if item.review_warning]
        if review_warnings:
            ttk.Label(
                frame,
                text="Review filename warnings: " + ", ".join(review_warnings),
                foreground="#b06000", wraplength=630,
            ).pack(anchor="w", pady=(0, 6))
        message_var = tk.StringVar(value="SwiftStudio source submission")
        ttk.Label(frame, text="Commit message:").pack(anchor="w")
        message_entry = ttk.Entry(frame, textvariable=message_var)
        message_entry.pack(fill="x", pady=(3, 8))
        ttk.Label(
            frame,
            text="Review every file before continuing. Binary assets are supported within the same 1 MB per-file and 10 MB total limits. Automatic filtering is not a guarantee that secrets are absent. Existing files at these paths in the remote repository may be overwritten.",
            wraplength=630,
        ).pack(anchor="w", pady=(0, 8))

        buttons = ttk.Frame(frame)
        buttons.pack(anchor="e")
        def submit():
            commit_message = message_var.get().strip()
            if not commit_message:
                messagebox.showerror("Invalid commit message", "Enter a commit message.", parent=preview)
                return
            confirm = messagebox.askyesno(
                "Confirm GitHub upload",
                f"Upload and commit {len(files)} files to {self.github_repository} ({self.github_branch})?\n\n"
                "This changes the remote branch. Continue?",
                parent=preview,
            )
            if not confirm:
                return
            preview.destroy()
            client, repository, branch = self.github_client, self.github_repository, self.github_branch
            submission = {item.relative_path: item.content for item in files}
            self.status_var.set(f"Submitting {len(files)} files to GitHub…")
            self._log(f"Submitting {len(files)} reviewed files in background to {repository}/{branch}.")

            def worker():
                try:
                    commit_sha = client.push_files(repository, branch, submission, commit_message)
                    result = (commit_sha, None)
                except Exception as exc:
                    result = (None, str(exc))
                try:
                    self.root.after(0, lambda: self._handle_source_submission_result(repository, branch, result))
                except tk.TclError:
                    return

            threading.Thread(target=worker, daemon=True).start()
        ttk.Button(buttons, text="Cancel", command=preview.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(buttons, text="Review & Upload", command=submit).pack(side="right")
        message_entry.focus_set()

    def _handle_source_submission_result(self, repository, branch, result):
        commit_sha, error = result
        if error:
            self.status_var.set("GitHub source submission failed")
            messagebox.showerror("GitHub upload failed", error)
            self._log(f"Source submission failed: {error}")
            return
        self.status_var.set(f"Source submitted: {repository}/{branch}")
        self._log(f"Source committed to {repository}/{branch}: {commit_sha}")
        messagebox.showinfo(
            "Source submitted",
            f"Source files committed successfully.\nCommit: {commit_sha}",
        )

    def start_cloud_build(self):
        if not self.project_dir:
            messagebox.showinfo("Cloud Build", "Open a project first.")
            return
        if not self.github_client or not self.github_repository or not self.github_branch:
            messagebox.showinfo("Cloud Build", "Connect GitHub and select a repository and branch first.")
            return
        if not self.save_all():
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Prepare Cloud Build")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.geometry("500x420")
        frame = ttk.Frame(dialog, padding=12)
        frame.pack(fill="both", expand=True)

        request_id = f"swiftstudio-{uuid.uuid4().hex[:12]}"
        project_path_var = tk.StringVar(value=".")
        scheme_var = tk.StringVar(value="")
        workflow_var = tk.StringVar(value="swiftstudio-cloud-build.yml")
        target_var = tk.StringVar(value="Device IPA (unsigned)")

        ttk.Label(frame, text=f"Repository: {self.github_repository}").pack(anchor="w")
        ttk.Label(frame, text=f"Branch: {self.github_branch}").pack(anchor="w", pady=(0, 8))
        ttk.Label(frame, text="Workflow filename:").pack(anchor="w")
        ttk.Entry(frame, textvariable=workflow_var).pack(fill="x", pady=(2, 6))
        ttk.Label(frame, text="Build target:").pack(anchor="w")
        ttk.Combobox(frame, textvariable=target_var, state="readonly", values=("Device IPA (unsigned)", "iOS Simulator")).pack(fill="x", pady=(2, 6))
        ttk.Label(frame, text="Device IPA is unsigned and cannot be installed directly on a normal iPhone/iPad.").pack(anchor="w", pady=(0, 6))
        ttk.Label(frame, text="Project path in repository (usually .):").pack(anchor="w")
        ttk.Entry(frame, textvariable=project_path_var).pack(fill="x", pady=(2, 6))
        ttk.Label(frame, text="Scheme (optional; required if multiple shared schemes):").pack(anchor="w")
        ttk.Entry(frame, textvariable=scheme_var).pack(fill="x", pady=(2, 6))
        ttk.Label(frame, text=f"Request ID: {request_id}").pack(anchor="w", pady=(2, 8))
        ttk.Label(frame, text="The selected branch must already contain the SwiftStudio workflow file.", wraplength=440).pack(anchor="w", pady=(0, 6))

        buttons = ttk.Frame(frame)
        buttons.pack(anchor="e")
        def start_build():
            workflow = workflow_var.get().strip()
            project_path = project_path_var.get().strip()
            scheme = scheme_var.get().strip()
            target = {"Device IPA (unsigned)": "device_ipa", "iOS Simulator": "simulator"}.get(target_var.get().strip())
            if target not in {"simulator", "device_ipa"}:
                messagebox.showerror("Invalid build target", "Choose Simulator or Device IPA.", parent=dialog)
                return
            if not workflow or "/" in workflow or "\\" in workflow or workflow in {".", ".."}:
                messagebox.showerror("Invalid workflow", "Enter a workflow filename (not a path).", parent=dialog)
                return
            path_parts = project_path.split("/")
            if (
                not project_path
                or len(project_path) > 240
                or project_path.startswith("/")
                or "\\" in project_path
                or ":" in project_path
                or (project_path != "." and any(part in {".", "..", ""} for part in path_parts))
            ):
                messagebox.showerror(
                    "Invalid project path",
                    "Use a repository-relative path such as . or MyApp. Parent traversal is not allowed.",
                    parent=dialog,
                )
                return
            if any(ch in scheme for ch in "\r\n"):
                messagebox.showerror("Invalid scheme", "Scheme must be a single line.", parent=dialog)
                return
            confirmation = (
                f"Start a GitHub Actions build?\n\nRepository: {self.github_repository}\n"
                f"Branch: {self.github_branch}\nWorkflow: {workflow}\n"
                f"Build target: {target}\nProject path: {project_path}\nScheme: {scheme or '(auto)'}\n"
                f"Request ID: {request_id}\n\n"
                "The source files must already be committed to this branch; this button does not upload local edits.\n\n"
                "This starts a remote workflow and consumes GitHub Actions usage. Continue?"
            )
            if not messagebox.askyesno("Confirm Cloud Build", confirmation, parent=dialog):
                return
            dialog.destroy()
            inputs = {"request_id": request_id, "project_path": project_path, "target": target}
            if scheme:
                inputs["scheme"] = scheme
            client, repository, branch = self.github_client, self.github_repository, self.github_branch
            self.last_workflow_run_id = None
            self.last_workflow_run_url = None
            self.status_var.set("Dispatching cloud build…")
            self._log(f"Dispatching cloud build in background: {repository}/{branch} workflow={workflow}")

            def worker():
                try:
                    run_details = client.dispatch(repository, workflow, branch, inputs)
                    result = (run_details, None)
                except (GitHubAPIError, ValueError, KeyError) as exc:
                    result = (None, str(exc))
                try:
                    self.root.after(0, lambda: self._handle_cloud_dispatch_result(repository, branch, workflow, request_id, result))
                except tk.TclError:
                    return

            threading.Thread(target=worker, daemon=True).start()

        ttk.Button(buttons, text="Cancel", command=dialog.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(buttons, text="Start Build", command=start_build).pack(side="right")

    def _handle_cloud_dispatch_result(self, repository, branch, workflow, request_id, result):
        run_details, error = result
        if error:
            self.status_var.set("Cloud build dispatch failed")
            messagebox.showerror("Cloud build dispatch failed", error)
            self._log(f"Cloud build dispatch failed: {error}")
            return
        if isinstance(run_details, dict):
            self.last_workflow_run_id = run_details.get("workflow_run_id")
            self.last_workflow_run_url = run_details.get("html_url")
        self.status_var.set("Cloud build dispatch accepted")
        self._log(
            f"Cloud build dispatched: {repository}/{branch} workflow={workflow} request={request_id}"
        )
        details_message = "The workflow dispatch request was accepted."
        if self.last_workflow_run_id:
            details_message += f"\nRun ID: {self.last_workflow_run_id}"
        if self.last_workflow_run_url:
            details_message += f"\nRun URL: {self.last_workflow_run_url}"
        details_message += "\n\nUse Check Build to inspect status and download artifacts. Auto Track can follow this run automatically."
        messagebox.showinfo("Cloud build started", details_message)
        if self.last_workflow_run_id:
            self._start_cloud_tracking(int(self.last_workflow_run_id))

    def toggle_cloud_tracking(self):
        if self._cloud_poll_run_id is not None:
            self._stop_cloud_tracking()
            return
        if not self.last_workflow_run_id:
            messagebox.showinfo("Auto Track", "Start a cloud build first to obtain a Run ID.")
            return
        self._start_cloud_tracking(int(self.last_workflow_run_id))

    def _start_cloud_tracking(self, run_id):
        self._stop_cloud_tracking()
        if not self.github_client or not self.github_repository:
            return
        self._cloud_poll_run_id = run_id
        self._cloud_poll_inflight = False
        self.cloud_track_button.configure(text="Stop Tracking")
        self.status_var.set(f"Tracking GitHub Actions run {run_id}…")
        self._cloud_poll_job = self.root.after(1000, self._poll_cloud_build)

    def _stop_cloud_tracking(self):
        if self._cloud_poll_job is not None:
            try:
                self.root.after_cancel(self._cloud_poll_job)
            except tk.TclError:
                pass
        self._cloud_poll_job = None
        self._cloud_poll_run_id = None
        self._cloud_poll_inflight = False
        if hasattr(self, "cloud_track_button"):
            self.cloud_track_button.configure(text="Auto Track")

    def _poll_cloud_build(self):
        self._cloud_poll_job = None
        run_id = self._cloud_poll_run_id
        client = self.github_client
        repository = self.github_repository
        if run_id is None or not client or not repository:
            self._stop_cloud_tracking()
            return
        if self._cloud_poll_inflight:
            return
        self._cloud_poll_inflight = True

        def request_status():
            try:
                run = client.get_run(repository, run_id)
                result = (run, None)
            except (GitHubAPIError, ValueError, KeyError) as exc:
                result = (None, str(exc))
            try:
                self.root.after(0, lambda: self._handle_cloud_poll_result(run_id, result))
            except tk.TclError:
                # The window may have been closed while the request was running.
                return

        threading.Thread(target=request_status, daemon=True).start()

    def _handle_cloud_poll_result(self, run_id, result):
        if run_id != self._cloud_poll_run_id:
            return
        self._cloud_poll_inflight = False
        run, error = result
        if error:
            self.status_var.set(f"Run {run_id}: status check failed")
            self._log(f"Auto tracking run {run_id} failed: {error}")
            self._cloud_poll_job = self.root.after(self._cloud_poll_interval_ms, self._poll_cloud_build)
            return
        status = str(run.get("status", "unknown"))
        conclusion = str(run.get("conclusion") or "pending")
        self.status_var.set(f"Cloud run {run_id}: {status} ({conclusion})")
        self._log(f"Auto tracking run {run_id}: status={status}, conclusion={conclusion}")
        if status == "completed":
            self._stop_cloud_tracking()
            messagebox.showinfo("Cloud Build Completed", f"Run {run_id} completed: {conclusion}")
            return
        self._cloud_poll_job = self.root.after(self._cloud_poll_interval_ms, self._poll_cloud_build)

    def _show_build_diagnostics(self, run_id, run, jobs, artifact_count):
        window = tk.Toplevel(self.root)
        window.title(f"Build Diagnostics — Run {run_id}")
        window.transient(self.root)
        window.geometry("720x480")
        frame = ttk.Frame(window, padding=10)
        frame.pack(fill="both", expand=True)
        details = [
            f"Run ID: {run_id}",
            f"Status: {run.get('status', 'unknown')}",
            f"Conclusion: {run.get('conclusion') or 'not finished'}",
            f"Branch: {run.get('head_branch') or 'unknown'}",
            f"Commit: {str(run.get('head_sha') or '')[:12] or 'unknown'}",
            f"Artifacts available: {artifact_count}",
        ]
        run_url = run.get("html_url")
        if isinstance(run_url, str) and run_url:
            details.append(f"Run URL: {run_url}")
        details.extend(["", "JOBS AND STEPS", ""])
        for job in jobs if isinstance(jobs, list) else []:
            if not isinstance(job, dict):
                continue
            job_name = str(job.get("name") or "Unnamed job")
            job_status = str(job.get("status") or "unknown")
            job_conclusion = str(job.get("conclusion") or "pending")
            details.append(f"[{job_conclusion}] {job_name} — {job_status}")
            steps = job.get("steps", [])
            if isinstance(steps, list):
                failed_steps = [
                    step for step in steps
                    if isinstance(step, dict) and step.get("conclusion") in {"failure", "cancelled", "timed_out"}
                ]
                for step in failed_steps:
                    details.append(
                        f"  ! Step {step.get('number', '?')}: {step.get('name') or 'Unnamed step'} "
                        f"({step.get('conclusion') or 'unknown'})"
                    )
                if not failed_steps and job_conclusion == "success":
                    details.append("  All reported steps succeeded.")
            details.append("")
        if not jobs:
            details.append("No job details were returned for this run.")
        text_widget = tk.Text(frame, wrap="word", font=("Consolas", 10))
        scroll = ttk.Scrollbar(frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scroll.set)
        text_widget.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        text_widget.insert("1.0", "\n".join(details))
        text_widget.configure(state="disabled")
        log_jobs = [
            (job, f"{job.get('name') or 'Unnamed job'} (ID {job.get('id')})")
            for job in (jobs if isinstance(jobs, list) else [])
            if isinstance(job, dict) and isinstance(job.get("id"), int) and not isinstance(job.get("id"), bool)
        ]
        actions = ttk.Frame(window, padding=(10, 0, 10, 10))
        actions.pack(fill="x")
        ttk.Button(actions, text="View Selected Job Logs", command=lambda: self._view_job_logs(log_jobs)).pack(side="left")
        ttk.Button(actions, text="Close", command=window.destroy).pack(side="right")

    def _show_extracted_diagnostics(self, log_text):
        from builder.integration.github_actions_client import extract_diagnostics
        diagnostics = extract_diagnostics(log_text)
        window = tk.Toplevel(self.root)
        window.title("Extracted Build Diagnostics")
        window.geometry("760x420")
        frame = ttk.Frame(window, padding=8)
        frame.pack(fill="both", expand=True)
        text_widget = tk.Text(frame, wrap="word", font=("Consolas", 10))
        scroll = ttk.Scrollbar(frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scroll.set)
        text_widget.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        if diagnostics:
            text_widget.insert("1.0", "\n".join(diagnostics))
        else:
            text_widget.insert("1.0", "No error, warning, or note lines were detected in this log.")
        text_widget.configure(state="disabled")

    def _view_job_logs(self, log_jobs):
        if not log_jobs:
            messagebox.showinfo("Job Logs", "No job IDs were returned for this run.")
            return
        selector = tk.Toplevel(self.root)
        selector.title("Select Workflow Job")
        selector.transient(self.root)
        selector.geometry("500x140")
        frame = ttk.Frame(selector, padding=12)
        frame.pack(fill="both", expand=True)
        labels = [label for _job, label in log_jobs]
        selected = tk.StringVar(value=labels[0])
        ttk.Label(frame, text="Choose a job to download its log:").pack(anchor="w")
        combo = ttk.Combobox(frame, values=labels, textvariable=selected, state="readonly")
        combo.pack(fill="x", pady=(4, 10))
        def load_logs():
            chosen = next((job for job, label in log_jobs if label == selected.get()), None)
            if chosen is None:
                return
            selector.destroy()
            log_window = tk.Toplevel(self.root)
            log_window.title(f"Workflow Job Logs — {chosen.get('name', 'Job')}")
            log_window.geometry("800x560")
            log_frame = ttk.Frame(log_window, padding=8)
            log_frame.pack(fill="both", expand=True)
            log_text = tk.Text(log_frame, wrap="none", font=("Consolas", 9))
            vertical = ttk.Scrollbar(log_frame, orient="vertical", command=log_text.yview)
            horizontal = ttk.Scrollbar(log_frame, orient="horizontal", command=log_text.xview)
            log_text.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
            log_text.pack(side="left", fill="both", expand=True)
            vertical.pack(side="right", fill="y")
            horizontal.pack(side="bottom", fill="x")
            log_text.insert("1.0", "Downloading logs…")
            log_text.configure(state="disabled")
            controls = ttk.Frame(log_frame)
            controls.pack(fill="x", pady=(6, 0))
            ttk.Button(
                controls,
                text="Extract Diagnostics",
                command=lambda: self._show_extracted_diagnostics(log_text.get("1.0", "end")),
            ).pack(side="left")
            def worker():
                try:
                    logs = self.github_client.fetch_job_logs(self.github_repository, int(chosen["id"]))
                    result = (logs, None)
                except Exception as exc:
                    result = (None, str(exc))
                def finish():
                    if not log_window.winfo_exists():
                        return
                    log_text.configure(state="normal")
                    log_text.delete("1.0", "end")
                    log_text.insert("1.0", result[0] if result[0] is not None else f"Log download failed: {result[1]}")
                    log_text.configure(state="disabled")
                self.root.after(0, finish)
            threading.Thread(target=worker, daemon=True).start()
        ttk.Button(frame, text="Fetch Logs", command=load_logs).pack(anchor="e")
        combo.focus_set()

    def check_cloud_build(self):
        if not self.github_client or not self.github_repository:
            messagebox.showinfo("Cloud Build Status", "Connect GitHub and select a repository first.")
            return
        if getattr(self, "_cloud_check_inflight", False):
            return
        default_id = str(self.last_workflow_run_id or "")
        run_id_text = simpledialog.askstring(
            "Cloud Build Status",
            "GitHub Actions Run ID:",
            initialvalue=default_id,
            parent=self.root,
        )
        if run_id_text is None:
            return
        run_id_text = run_id_text.strip()
        if not run_id_text.isdigit() or int(run_id_text) <= 0:
            messagebox.showerror("Invalid Run ID", "Enter a positive numeric run ID.")
            return
        run_id = int(run_id_text)
        client, repository = self.github_client, self.github_repository
        self._cloud_check_inflight = True
        self.status_var.set(f"Checking cloud run {run_id}…")
        self._log(f"Checking cloud run {run_id} in background.")

        def worker():
            try:
                run = client.get_run(repository, run_id)
                jobs_response = client.list_jobs(repository, run_id)
                artifacts_response = client.list_artifacts(repository, run_id)
                result = (run, jobs_response, artifacts_response, None)
            except (GitHubAPIError, ValueError, KeyError) as exc:
                result = (None, None, None, str(exc))
            try:
                self.root.after(0, lambda: self._handle_cloud_check_result(run_id, result))
            except tk.TclError:
                return

        threading.Thread(target=worker, daemon=True).start()

    def _handle_cloud_check_result(self, run_id, result):
        self._cloud_check_inflight = False
        run, jobs_response, artifacts_response, error = result
        if error:
            self.status_var.set(f"Cloud run {run_id}: status check failed")
            messagebox.showerror("Cloud Build Status", error)
            self._log(f"Cloud build status check failed: {error}")
            return
        status = str(run.get("status", "unknown"))
        conclusion = str(run.get("conclusion") or "not finished")
        artifacts = artifacts_response.get("artifacts", []) if isinstance(artifacts_response, dict) else []
        valid_artifacts = [
            item for item in artifacts
            if isinstance(item, dict) and item.get("id") and item.get("name") and not item.get("expired")
        ]
        jobs = jobs_response.get("jobs", []) if isinstance(jobs_response, dict) else []
        self._show_build_diagnostics(run_id, run, jobs, len(valid_artifacts))
        self.status_var.set(f"Cloud run {run_id}: {status} ({conclusion})")
        self._log(f"Cloud run {run_id}: status={status}, conclusion={conclusion}, jobs={len(jobs)}, artifacts={len(valid_artifacts)}")
        if not valid_artifacts:
            return

        artifact_names = [str(item["name"]) for item in valid_artifacts]
        selected = simpledialog.askstring(
            "Download Build Artifact",
            "Artifact name (leave blank to skip):\n" + "\n".join(artifact_names),
            parent=self.root,
        )
        if not selected:
            return
        chosen = next((item for item in valid_artifacts if item["name"] == selected.strip()), None)
        if chosen is None:
            messagebox.showerror("Artifact", "That artifact name was not found in the run.")
            return
        destination = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save GitHub Actions Artifact ZIP",
            initialfile=f"{chosen['name']}.zip",
            defaultextension=".zip",
            filetypes=[("ZIP archive", "*.zip"), ("All files", "*.*")],
        )
        if not destination:
            return
        overwrite = False
        if Path(destination).exists():
            overwrite = messagebox.askyesno(
                "Confirm overwrite",
                "The selected file already exists. Replace it?",
                parent=self.root,
            )
            if not overwrite:
                return
        client, repository = self.github_client, self.github_repository
        artifact_id, artifact_name = int(chosen["id"]), str(chosen["name"])
        self.status_var.set(f"Downloading artifact {artifact_name}…")
        self._log(f"Downloading artifact {artifact_name} in background.")

        def download_worker():
            try:
                client.download_artifact(repository, artifact_id, destination, allow_overwrite=overwrite)
                metadata_result = inspect_artifact_zip(Path(destination))
                result = (metadata_result, None)
            except Exception as exc:
                result = (None, str(exc))
            try:
                self.root.after(0, lambda: self._handle_artifact_download_result(
                    run_id, artifact_name, destination, result
                ))
            except tk.TclError:
                return

        threading.Thread(target=download_worker, daemon=True).start()

    def _handle_artifact_download_result(self, run_id, artifact_name, destination, result):
        metadata_result, error = result
        if error:
            self.status_var.set(f"Run {run_id}: artifact download failed")
            messagebox.showerror("Artifact Download Failed", error)
            self._log(f"Artifact download failed for run {run_id}: {error}")
            return
        details = [f"Artifact: {artifact_name}", f"Saved ZIP: {destination}", ""]
        for metadata in metadata_result.get("metadata", []):
            details.extend([
                f"App: {metadata.get('artifact') or 'unknown'}",
                f"Bundle ID: {metadata.get('bundle_identifier') or 'unknown'}",
                f"Target: {metadata.get('build_target') or 'unknown'}",
                f"Signing: {metadata.get('code_signing') or 'unknown'}",
                f"App artifact size: {metadata.get('artifact_size_bytes') if metadata.get('artifact_size_bytes') is not None else 'unknown'} bytes",
                f"SHA-256: {metadata.get('sha256') or 'unknown'}",
                f"Checksum/size verified: {metadata.get('checksum_verified') if metadata.get('checksum_verified') is not None else 'not checked'}",
                f"Installable on physical devices: {metadata.get('installable_on_physical_devices') if metadata.get('installable_on_physical_devices') is not None else 'unknown'}",
                "",
            ])
        if metadata_result.get("warnings"):
            details.extend(["Inspection warnings:"] + metadata_result["warnings"])
        if not metadata_result.get("metadata") and not metadata_result.get("warnings"):
            details.append("No app metadata was available in the downloaded artifact.")
        self.status_var.set(f"Artifact downloaded: {artifact_name}")
        messagebox.showinfo("Artifact Downloaded", "\n".join(details))
        self._log(f"Downloaded artifact {artifact_name} from run {run_id}.")

    def preview_source_sync(self):
        """Show a read-only local/remote source sync preview."""
        if not self.project_dir:
            messagebox.showinfo("Sync Preview", "Open a project first.")
            return
        if not self.github_client or not self.github_repository or not self.github_branch:
            messagebox.showinfo("Sync Preview", "Connect GitHub and select a repository and branch first.")
            return
        if not self.save_all():
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("Source Sync Preview (Read-only)")
        dialog.transient(self.root)
        dialog.geometry("760x560")
        frame = ttk.Frame(dialog, padding=12)
        frame.pack(fill="both", expand=True)
        status = tk.StringVar(value="Fetching local and remote file lists…")
        ttk.Label(frame, textvariable=status).pack(anchor="w", pady=(0, 8))
        notebook = ttk.Notebook(frame)
        notebook.pack(fill="both", expand=True)
        lists = {}
        for title in ("Additions", "Updates", "Deletion Candidates"):
            tab = ttk.Frame(notebook, padding=8)
            notebook.add(tab, text=title)
            box = tk.Listbox(tab, font=("Consolas", 9))
            scroll = ttk.Scrollbar(tab, orient="vertical", command=box.yview)
            box.configure(yscrollcommand=scroll.set)
            box.pack(side="left", fill="both", expand=True)
            scroll.pack(side="right", fill="y")
            lists[title] = box
        ttk.Label(
            frame,
            text="Read-only preview: nothing is committed or deleted. Deletion candidates are not confirmed deletions.",
            wraplength=720,
        ).pack(anchor="w", pady=(8, 4))
        ttk.Button(frame, text="Close", command=dialog.destroy).pack(anchor="e")

        client, repository, branch, project = self.github_client, self.github_repository, self.github_branch, self.project_dir

        def worker():
            try:
                selected = collect_submission_files(project)
                local_files = {item.relative_path: item.content for item in selected}
                existing = set()
                root = Path(project)
                for current, dirs, names in os.walk(root, followlinks=False):
                    dirs[:] = [name for name in dirs if not (Path(current) / name).is_symlink()]
                    for name in names:
                        path = Path(current) / name
                        if path.is_symlink() or not path.is_file():
                            continue
                        try:
                            existing.add(path.relative_to(root).as_posix())
                        except ValueError:
                            continue
                remote = client.list_repository_tree(repository, branch)
                preview = build_sync_preview(local_files, remote, existing)
                result = (preview, None)
            except Exception as exc:
                result = (None, str(exc))
            def finish():
                if not dialog.winfo_exists():
                    return
                if result[1]:
                    status.set("Preview failed — no changes made.")
                    messagebox.showerror("Sync Preview Failed", result[1], parent=dialog)
                    return
                preview = result[0]
                for title, key in (("Additions", "additions"), ("Updates", "updates"), ("Deletion Candidates", "deletions")):
                    lists[title].delete(0, "end")
                    for path in preview[key]:
                        lists[title].insert("end", path)
                status.set(
                    f"Preview complete: {len(preview['additions'])} additions, "
                    f"{len(preview['updates'])} updates, {len(preview['deletions'])} deletion candidates. "
                    f"Repository: {repository} / {branch}"
                )
                self._log("Read-only sync preview completed; no remote changes made.")
            self.root.after(0, finish)
        threading.Thread(target=worker, daemon=True).start()

    def _log(self, text):
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")


def main():
    root = tk.Tk()
    SwiftStudioApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
