"""Early Windows UI prototype for SwiftStudio (Tkinter)."""
from pathlib import Path
import re
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

try:
    from .project_templates import sanitize_project_name, write_project
except ImportError:  # Running this file directly from the repository root
    from project_templates import sanitize_project_name, write_project


SWIFT_PATTERNS = {
    "keyword": re.compile(r"\b(?:import|struct|class|enum|protocol|extension|func|var|let|return|if|else|switch|case|for|while|in|guard|private|public|static|async|await|throws|try|catch|defer|init|self|some|any|where)\b"),
    "type": re.compile(r"\b(?:String|Int|Double|Float|Bool|Array|Dictionary|Set|Optional|View|App|Scene|Color|Text|Image|Button|VStack|HStack|ZStack|List|NavigationStack|WindowGroup)\b"),
    "number": re.compile(r"\b\d+(?:\.\d+)?\b"),
    "string": re.compile(r'"(?:\\.|[^"\\])*"'),
    "comment": re.compile(r"//[^\\n]*"),
}


def line_number_text(content: str) -> str:
    """Return a numbered line list for a text buffer."""
    count = max(1, content.count("\n") + 1)
    return "\n".join(str(i) for i in range(1, count + 1))


def find_swift_tokens(content: str):
    """Return token ranges for simple syntax highlighting; not a Swift parser."""
    matches = []
    for tag, pattern in SWIFT_PATTERNS.items():
        for match in pattern.finditer(content):
            matches.append((tag, match.start(), match.end()))
    return sorted(matches, key=lambda item: item[1])


class SwiftStudioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SwiftStudio — Windows Prototype")
        self.root.geometry("1100x720")
        self.project_dir = None
        self.current_file = None
        self._highlight_job = None
        self._build_ui()

    def _build_ui(self):
        toolbar = ttk.Frame(self.root, padding=6)
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="New Project", command=self.new_project).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Open Project", command=self.open_project).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Save", command=self.save_file).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Build (Cloud)", command=self.build_placeholder).pack(side="left", padx=3)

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

        editor_frame = ttk.Frame(right)
        editor_frame.pack(fill="both", expand=True)
        self.line_numbers = tk.Text(
            editor_frame, width=5, padx=5, takefocus=0, borderwidth=0,
            background="#252526", foreground="#858585", state="disabled",
            wrap="none", font=("Consolas", 11),
        )
        self.line_numbers.pack(side="left", fill="y")
        self.editor = tk.Text(editor_frame, wrap="none", undo=True, font=("Consolas", 11))
        self.editor.pack(side="left", fill="both", expand=True)
        ybar = ttk.Scrollbar(editor_frame, orient="vertical", command=self._scroll_editor)
        ybar.pack(side="right", fill="y")
        xbar = ttk.Scrollbar(right, orient="horizontal", command=self.editor.xview)
        xbar.pack(fill="x")
        self.editor.configure(yscrollcommand=self._on_editor_scroll, xscrollcommand=xbar.set)
        self.line_numbers.configure(yscrollcommand=ybar.set)

        for tag, color in {
            "keyword": "#569CD6", "type": "#4EC9B0", "number": "#B5CEA8",
            "string": "#CE9178", "comment": "#6A9955",
        }.items():
            self.editor.tag_configure(tag, foreground=color)
        self.editor.bind("<KeyRelease>", self._editor_changed)
        self.editor.bind("<ButtonRelease-1>", self._update_cursor_status)
        self.editor.bind("<MouseWheel>", self._mousewheel_sync)
        status = ttk.Frame(self.root, padding=(6, 3))
        status.pack(fill="x")
        self.status_var = tk.StringVar(value="No project open")
        ttk.Label(status, textvariable=self.status_var).pack(side="left")
        self.cursor_var = tk.StringVar(value="Ln 1, Col 1")
        ttk.Label(status, textvariable=self.cursor_var).pack(side="right")
        self.output = tk.Text(self.root, height=5, state="disabled", font=("Consolas", 9))
        self.output.pack(fill="x")

    def _scroll_editor(self, *args):
        self.editor.yview(*args)
        self.line_numbers.yview(*args)

    def _on_editor_scroll(self, first, last):
        self.line_numbers.yview_moveto(first)
        self.root.after_idle(lambda: self.line_numbers.yview_moveto(self.editor.yview()[0]))

    def _mousewheel_sync(self, event):
        self.root.after_idle(lambda: self.line_numbers.yview_moveto(self.editor.yview()[0]))
        return None

    def _editor_changed(self, _event=None):
        self._update_line_numbers()
        self._update_cursor_status()
        if self._highlight_job is not None:
            self.root.after_cancel(self._highlight_job)
        self._highlight_job = self.root.after(120, self._highlight_swift)

    def _update_line_numbers(self):
        content = self.editor.get("1.0", "end-1c")
        numbered = line_number_text(content)
        self.line_numbers.configure(state="normal")
        self.line_numbers.delete("1.0", "end")
        self.line_numbers.insert("1.0", numbered)
        self.line_numbers.configure(state="disabled")
        self.line_numbers.yview_moveto(self.editor.yview()[0])

    def _highlight_swift(self):
        self._highlight_job = None
        for tag in SWIFT_PATTERNS:
            self.editor.tag_remove(tag, "1.0", "end")
        if not self.current_file or self.current_file.suffix != ".swift":
            return
        content = self.editor.get("1.0", "end-1c")
        for tag, start, end in find_swift_tokens(content):
            self.editor.tag_add(tag, f"1.0+{start}c", f"1.0+{end}c")

    def _update_cursor_status(self, _event=None):
        row, column = self.editor.index("insert").split(".")
        self.cursor_var.set(f"Ln {row}, Col {int(column) + 1}")

    def new_project(self):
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
        self.open_project_path(destination)

    def open_project(self):
        folder = filedialog.askdirectory(title="Open Swift project folder")
        if folder:
            self.open_project_path(Path(folder))

    def open_project_path(self, path: Path):
        self.project_dir = path
        self.current_file = None
        self.editor.delete("1.0", "end")
        self._update_line_numbers()
        self.tree.delete(*self.tree.get_children())
        root_node = self.tree.insert("", "end", text=path.name, open=True, values=(str(path),))
        for item in sorted(path.rglob("*")):
            if item.is_file() and not any(part.startswith(".") for part in item.relative_to(path).parts):
                self.tree.insert(root_node, "end", text=str(item.relative_to(path)), values=(str(item),))
        self.status_var.set(f"Project: {path}")
        self.cursor_var.set("Ln 1, Col 1")
        self._log(f"Opened project: {path}")

    def _tree_selected(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        node = selection[0]
        values = self.tree.item(node, "values")
        if not values:
            return
        file_path = Path(values[0])
        if not file_path.is_file():
            return
        try:
            content = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            messagebox.showerror("Open file failed", str(exc))
            return
        self.current_file = file_path
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", content)
        self._update_line_numbers()
        self._highlight_swift()
        self._update_cursor_status()
        self.status_var.set(f"Editing: {file_path}")

    def save_file(self):
        if not self.current_file:
            messagebox.showinfo("Save", "Select a file in the project tree first.")
            return
        try:
            self.current_file.write_text(self.editor.get("1.0", "end-1c"), encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))
            return
        self._log(f"Saved: {self.current_file}")
        self.status_var.set(f"Saved: {self.current_file}")

    def build_placeholder(self):
        messagebox.showinfo(
            "Cloud build not connected",
            "The cloud-build API is implemented in the Builder library, but this UI prototype is not connected to it yet."
        )
        self._log("Build requested from UI prototype: cloud integration is not wired yet.")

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
