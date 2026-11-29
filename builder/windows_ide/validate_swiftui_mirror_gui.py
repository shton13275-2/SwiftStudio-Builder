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
            Button(action: { shouldNeverRun() }) { Text("Disabled action") }
            ScrollView(.horizontal) {
                HStack { Text("Scrollable card").frame(width: 500) }
            }
            ZStack {
                Text("Overlay background").frame(width: 180, height: 100).background(Color.blue)
                Text("Overlay foreground").frame(width: 100, height: 40)
            }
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
        expected = {"Mirror smoke", "Left", "Right", "Disabled action", "Scrollable card"}
        missing = expected - set(texts)
        if missing:
            raise AssertionError(f"Preview widgets missing expected text: {sorted(missing)}")
        scroll_frames = [w for w in _all_widgets(preview.content_frame) if hasattr(w, "_mirror_scroll_canvas")]
        if not scroll_frames:
            raise AssertionError("ScrollView should create a scrollable canvas.")
        scroll_frame = scroll_frames[0]
        if str(scroll_frame._mirror_scrollbar.cget("orient")) != "horizontal":
            raise AssertionError(f"Horizontal ScrollView should use a horizontal scrollbar; got {scroll_frame._mirror_scrollbar.cget('orient')!r}, node orientation={getattr(scroll_frame, '_mirror_scroll_orientation', 'not stored')!r}.")
        root.update()
        scroll_canvas = scroll_frame._mirror_scroll_canvas
        scroll_region = scroll_canvas.bbox("all")
        if not scroll_region or scroll_region[2] <= scroll_canvas.winfo_width():
            raise AssertionError(f"Horizontal content should overflow and be scrollable; bbox={scroll_region}, viewport={scroll_canvas.winfo_width()}.")
        scroll_range = scroll_frame._mirror_scrollbar.get()
        if scroll_range[1] >= 1.0:
            raise AssertionError(f"Horizontal scrollbar should have a nontrivial scroll range, got {scroll_range}.")
        overlay_labels = [w for w in _all_widgets(preview.content_frame)
                         if isinstance(w, tk.Label) and w.cget("text") in ("Overlay background", "Overlay foreground")]
        if len(overlay_labels) != 2:
            raise AssertionError("ZStack should render both overlay layers.")
        if any(not w.place_info() for w in overlay_labels):
            raise AssertionError("ZStack children should use centered place geometry, not sequential pack.")
        centers = [(int(w.place_info().get("x", 0)) + w.winfo_reqwidth() / 2,
                    int(w.place_info().get("y", 0)) + w.winfo_reqheight() / 2) for w in overlay_labels]
        if abs(centers[0][0] - centers[1][0]) > 1 or abs(centers[0][1] - centers[1][1]) > 1:
            raise AssertionError(f"ZStack layers should be centered together; got {centers}")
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
        print("SwiftUI Mirror GUI smoke passed: nested stacks, static text, disabled Button, ZStack overlay, ScrollView scrollbar, theme toggle, refresh.")
        preview.close()
        root.update()
    finally:
        root.destroy()


if __name__ == "__main__":
    run_smoke_test()
