"""Early Windows UI prototype for SwiftStudio (Tkinter)."""
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from project_templates import sanitize_project_name, write_project

class SwiftStudioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SwiftStudio — Windows Prototype")
        self.root.geometry("1100x720")
        self.project_dir = None
        self.current_file = None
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
        self.editor = tk.Text(right, wrap="none", undo=True, font=("Consolas", 11))
        self.editor.pack(fill="both", expand=True)
        status = ttk.Frame(self.root, padding=(6, 3))
        status.pack(fill="x")
        self.status_var = tk.StringVar(value="No project open")
        ttk.Label(status, textvariable=self.status_var).pack(side="left")
        self.output = tk.Text(self.root, height=5, state="disabled", font=("Consolas", 9))
        self.output.pack(fill="x")

    def new_project(self):
        name = simpledialog.askstring("New Swift Project", "Project name:")
        if not name:
            return
        try:\n            safe_name = sanitize_project_name(name)\n        except ValueError as exc:\n            messagebox.showerror("Invalid project name", str(exc))\n            return\n        folder = filedialog.askdirectory(title="Choose location for the project")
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
        self.tree.delete(*self.tree.get_children())
        root_node = self.tree.insert("", "end", text=path.name, open=True, values=(str(path),))
        for item in sorted(path.rglob("*")):
            if item.is_file() and not any(part.startswith(".") for part in item.relative_to(path).parts):
                self.tree.insert(root_node, "end", text=str(item.relative_to(path)), values=(str(item),))
        self.status_var.set(f"Project: {path}")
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
