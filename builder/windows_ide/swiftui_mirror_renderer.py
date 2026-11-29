"""Tk renderer for SwiftUI Mirror's safe, static preview subset."""
import tkinter as tk
from tkinter import ttk

try:
    from .swiftui_mirror_parser import PreviewNode, PreviewParseResult, parse_swiftui_preview
except ImportError:
    from swiftui_mirror_parser import PreviewNode, PreviewParseResult, parse_swiftui_preview


_BASIC_COLORS = {
    "red": "#D94B4B", "blue": "#3977D5", "green": "#45A36A",
    "orange": "#D98A34", "purple": "#8A62C2", "pink": "#D46A9A",
    "yellow": "#D6B53C", "black": "#111111", "white": "#FFFFFF",
    "gray": "#808080", "grey": "#808080", "clear": "",
}


def _static_color(raw, default):
    if not raw:
        return default
    value = str(raw).strip()
    for name, color in _BASIC_COLORS.items():
        if name in value.lower():
            return color
    if value.startswith("#") and len(value) in (4, 7):
        return value
    return default


class SwiftUIMirrorPreview:
    """Window displaying a safe parse-and-render approximation; no Swift execution."""

    def __init__(self, root, get_source):
        self.root = root
        self.get_source = get_source
        self.window = tk.Toplevel(root)
        self.window.title("SwiftUI Mirror — Approximate Preview")
        self.window.geometry("520x720")
        self.window.minsize(360, 500)
        self.dark = False
        self.pending_job = None

        header = ttk.Frame(self.window, padding=(8, 6))
        header.pack(fill="x")
        ttk.Label(header, text="SwiftUI Mirror", font=("Segoe UI", 10, "bold")).pack(side="left")
        ttk.Button(header, text="Toggle Light / Dark", command=self.toggle_theme).pack(side="right")
        self.status = tk.StringVar(value="Local approximation · Swift is not executed")
        ttk.Label(self.window, textvariable=self.status, foreground="#777777").pack(fill="x", padx=10)

        center = ttk.Frame(self.window, padding=8)
        center.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(center, background="#D9DDE2", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.phone = self.canvas.create_rectangle(0, 0, 0, 0, fill="#FFFFFF", outline="#555555", width=2)
        self.content_window = self.canvas.create_window(0, 0, anchor="nw")
        self.diagnostics = tk.StringVar(value="")
        ttk.Label(self.window, textvariable=self.diagnostics, wraplength=480, justify="left").pack(fill="x", padx=10, pady=(0, 8))
        self.canvas.bind("<Configure>", self._resize)
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh()

    def _resize(self, event=None):
        width = max(200, min(340, self.canvas.winfo_width() - 40))
        height = int(width * 1.95)
        x = (self.canvas.winfo_width() - width) // 2
        y = max(10, (self.canvas.winfo_height() - height) // 2)
        self.canvas.coords(self.phone, x, y, x + width, y + height)
        self.canvas.coords(self.content_window, x + 10, y + 12)
        self.canvas.itemconfigure(self.content_window, width=width - 20, height=height - 24)

    def toggle_theme(self):
        self.dark = not self.dark
        self.refresh()

    def schedule_refresh(self, delay_ms=600):
        if self.pending_job:
            try:
                self.window.after_cancel(self.pending_job)
            except tk.TclError:
                pass
        self.pending_job = self.window.after(delay_ms, self.refresh)

    def refresh(self):
        if not self.window.winfo_exists():
            return
        self.pending_job = None
        source = self.get_source() or ""
        parsed = parse_swiftui_preview(source)
        bg = "#1D1D1F" if self.dark else "#FFFFFF"
        fg = "#F5F5F7" if self.dark else "#111111"
        self.canvas.itemconfigure(self.phone, fill=bg)
        if hasattr(self, "content_frame") and self.content_frame.winfo_exists():
            self.content_frame.destroy()
        self.content_frame = tk.Frame(self.canvas, background=bg)
        self.canvas.itemconfigure(self.content_window, window=self.content_frame)
        self.content_frame.pack_propagate(False)
        if parsed.root:
            self._render_node(self.content_frame, parsed.root, bg, fg)
            self.status.set("Mirror approximation · auto-refresh · no Swift execution")
        else:
            tk.Label(self.content_frame, text="No supported view found", background=bg, foreground=fg).pack(pady=20)
            self.status.set("Preview unavailable for current source")
        messages = [d.message for d in parsed.diagnostics]
        self.diagnostics.set("Warnings: " + "; ".join(messages[:4]) if messages else "No parser warnings for supported syntax.")

    def _render_node(self, parent, node: PreviewNode, bg, fg):
        if node.kind in ("VStack", "HStack", "ZStack"):
            orientation = "horizontal" if node.kind == "HStack" else "vertical"
            frame = tk.Frame(parent, background=bg)
            frame._mirror_orientation = orientation
            frame.pack(fill="both", expand=node.kind != "HStack", padx=3, pady=3)
            if node.kind == "ZStack":
                # Layering is represented as a vertical sequence, not true overlap.
                for child in node.children:
                    self._render_node(frame, child, bg, fg)
            else:
                for child in node.children:
                    self._render_node(frame, child, bg, fg, orientation)
            return frame

        label_text = node.text or ("Button" if node.kind == "Button" else "Image placeholder" if node.kind == "Image" else "")
        foreground = _static_color(node.modifiers.get("foregroundStyle") or node.modifiers.get("foregroundColor"), fg)
        background = _static_color(node.modifiers.get("background"), bg)
        if node.kind == "Button":
            widget = tk.Button(parent, text=label_text, relief="groove", background=background, foreground=foreground, state="disabled")
        elif node.kind == "Spacer":
            widget = tk.Frame(parent, background=bg, height=8)
        else:
            font_style = "bold" if "title" in str(node.modifiers.get("font", "")).lower() else "normal"
            widget = tk.Label(parent, text=label_text, background=background, foreground=foreground, font=("Segoe UI", 12, font_style), anchor="w")
        padding = node.modifiers.get("padding")
        pad = 5
        if isinstance(padding, str):
            try:
                pad = max(0, min(24, int(float(padding))))
            except (ValueError, TypeError):
                pass
        pack_side = "left" if getattr(parent, "_mirror_orientation", "vertical") == "horizontal" else "top"
        widget.pack(side=pack_side, fill="x" if pack_side == "top" else "none", padx=pad, pady=pad)
        return widget

    def close(self):
        if self.pending_job:
            try:
                self.window.after_cancel(self.pending_job)
            except tk.TclError:
                pass
        self.window.destroy()
