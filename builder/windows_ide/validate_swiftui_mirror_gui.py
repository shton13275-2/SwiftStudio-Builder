"""Windows Tk smoke test for the SwiftUI Mirror preview window."""
import tkinter as tk
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from builder.windows_ide.swiftui_mirror_renderer import SwiftUIMirrorPreview


SAMPLE = """
struct MirrorSmokeView: View {
    var body: some View {
        VStack(spacing: 12) {
            Text("Mirror smoke").font(.title2)
            HStack {
                Text("Left").frame(width: 80)
                Text("Right").foregroundStyle(Color.blue)
            }
            Button("Disabled action") { shouldNeverRun() }
        }
    }
}
"""


def _all_widgets(widget):
    for child in widget.winfo_children():
        yield child
        yield from _all_widgets(child)


def run_smoke_test():
    root = tk.Tk()
    try:
        root.withdraw()
        preview = SwiftUIMirrorPreview(root, lambda: SAMPLE)
        root.update()
        texts = [w.cget("text") for w in _all_widgets(preview.content_frame)
                 if isinstance(w, (tk.Label, tk.Button))]
        expected = {"Mirror smoke", "Left", "Right", "Disabled action"}
        missing = expected - set(texts)
        if missing:
            raise AssertionError(f"Preview widgets missing expected text: {sorted(missing)}")
        button = next(w for w in _all_widgets(preview.content_frame)
                     if isinstance(w, tk.Button) and w.cget("text") == "Disabled action")
        if button.cget("state") != "disabled":
            raise AssertionError("Preview action buttons must remain non-interactive.")
        preview.toggle_theme()
        root.update()
        if not preview.dark:
            raise AssertionError("Dark theme toggle did not change state.")
        preview.schedule_refresh(0)
        root.update()
        print("SwiftUI Mirror GUI smoke passed: nested stacks, static text, disabled Button, theme toggle, refresh.")
        preview.close()
        root.update()
    finally:
        root.destroy()


if __name__ == "__main__":
    run_smoke_test()
