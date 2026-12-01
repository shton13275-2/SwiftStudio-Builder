"""Windows Tk smoke test for the SwiftUI Mirror preview window."""
import tkinter as tk
import sys
import tempfile
import struct
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from builder.windows_ide.swiftui_mirror_renderer import SwiftUIMirrorPreview
from builder.windows_ide.swiftui_mirror_helpers import adaptive_text_wrap_width


SAMPLE = """
struct MirrorSmokeView: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Mirror smoke").font(.title2)
            VStack(alignment: .trailing, spacing: 4) {
                Text("Stack alignment trailing")
                Text("Stack alignment trailing child")
            }.frame(width: 150, height: 48)
            HStack(alignment: .bottom, spacing: 8) {
                Text("Stack alignment top")
                Text("Stack alignment bottom")
            }.frame(height: 36)
            VStack {
                Text("Spacer vertical start")
                Spacer()
                Text("Spacer vertical end")
            }.frame(height: 90)
            HStack {
                Text("Spacer horizontal start")
                Spacer()
                Text("Spacer horizontal end")
            }.frame(width: 180)
            Text("LineLimit smoke test text that is intentionally much longer than a single line width to verify the local preview truncates this string").lineLimit(1)
            Image(systemName: "star.fill")
            Image("smokeAsset")
            Color.blue.frame(width: 40, height: 20)
            Color(red: 0.2, green: 0.5, blue: 1.0).frame(width: 40, height: 20)
            RoundedRectangle(cornerRadius: 14).fill(Color.blue).background(Color.red).opacity(0.5).frame(width: 120, height: 60)
            Circle().stroke(Color.red, lineWidth: 3).frame(width: 44, height: 44)
            Divider()
            VStack { Text("Background child") }.background(Color(red: 0.2, green: 0.5, blue: 1.0)).foregroundStyle(Color.red)
            Text("Frame trailing").frame(width: 140, alignment: .trailing)
            Text("Flexible width").frame(maxWidth: .infinity).padding(.horizontal, 12)
            Text("Bold weight").fontWeight(.bold)
            Text("Half opacity").foregroundStyle(Color.red).opacity(0.5)
            Text("Overlay base").frame(width: 120, height: 40).overlay(alignment: .topTrailing) {
                Text("Badge").frame(width: 30, height: 20).background(Color.red)
            }
            Text("Clip shape sample").clipShape(Circle())
            VStack { Text("Inherited bold") }.fontWeight(.bold)
            VStack { Text("Inherited title") }.font(.title2)
            HStack { Text("Sized container") }.frame(width: 180, height: 60).padding(.horizontal, 8)
            VStack { Text("Flexible container") }.frame(maxWidth: .infinity)
            HStack(alignment: .bottom) {
                Text("Left").frame(width: 80)
                Text("Right").foregroundStyle(Color.blue)
            }
            Button(action: { shouldNeverRun() }) { Text("Disabled action") }
            ScrollView(.horizontal) {
                HStack { Text("Scrollable card").frame(width: 500) }
            }.background(Color.green).opacity(0.5)
            ZStack(alignment: .topLeading) {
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
    asset_temp = tempfile.TemporaryDirectory()
    asset_root = asset_temp.name
    try:
        root.withdraw()
            # Build a valid 1x1 RGBA PNG using only the standard library.
            def png_chunk(kind, payload):
                return (struct.pack(">I", len(payload)) + kind + payload
                        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))

            png_data = (b"\x89PNG\r\n\x1a\n"
                        + png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
                        + png_chunk(b"IDAT", zlib.compress(b"\x00\x33\x66\xcc\xff"))
                        + png_chunk(b"IEND", b""))
        (Path(asset_root) / "smokeAsset.png").write_bytes(png_data)
        preview = SwiftUIMirrorPreview(root, lambda: SAMPLE, lambda: asset_root)
        root.update()
        if preview.device_name.get() != "iPhone 16 (393 × 852)" or not preview.safe_area_enabled.get():
            raise AssertionError("Default preview should select iPhone 16 and Safe Area.")
        if preview.window.attributes("-topmost"):
            raise AssertionError("Always-on-top should be disabled by default.")
        preview.always_on_top.set(True)
        preview._toggle_always_on_top()
        if not preview.window.attributes("-topmost"):
            raise AssertionError("Always-on-top toggle should enable the topmost window attribute.")
        preview.always_on_top.set(False)
        preview._toggle_always_on_top()
        if preview.window.attributes("-topmost"):
            raise AssertionError("Always-on-top toggle should disable the topmost window attribute.")
        if preview.canvas.type(preview.dynamic_island) != "polygon":
            raise AssertionError("Dynamic Island should use a capsule polygon shape.")
        if preview.canvas.itemcget(preview.dynamic_island, "state") != "normal":
            raise AssertionError("iPhone 16 preset should show Dynamic Island.")
        if preview.canvas.itemcget(preview.island_sensor, "state") != "normal":
            raise AssertionError("iPhone preset should show camera sensor detail.")
        preview.device_name.set("Generic iPhone (390 × 844)")
        preview._resize()
        if preview.canvas.itemcget(preview.dynamic_island, "state") != "hidden":
            raise AssertionError("Generic device preset should not show Dynamic Island.")
        if preview.canvas.itemcget(preview.island_sensor, "state") != "hidden":
            raise AssertionError("Generic preset should hide Dynamic Island sensor detail.")
        preview.device_name.set("iPhone 16 (393 × 852)")
        preview.safe_area_enabled.set(False)
        preview._resize()
        if preview.canvas.itemcget(preview.safe_area_outline, "state") != "hidden":
            raise AssertionError("Safe-area guide must hide when toggle is disabled.")
        # Regression: renderer failures should be surfaced, not leave a blank window.
        original_source = preview.get_source
        preview.get_source = lambda: (_ for _ in ()).throw(RuntimeError("forced smoke render failure"))
        preview.refresh()
        if "rendering error" not in preview.status.get().lower():
            raise AssertionError("A render exception should update preview status to an error state.")
        if "forced smoke render failure" not in preview.diagnostics.get():
            raise AssertionError("Render exception text should be visible in diagnostics.")
        error_labels = [w for w in _all_widgets(preview.content_frame)
                        if isinstance(w, tk.Label) and "Preview rendering failed" in w.cget("text")]
        if not error_labels or "forced smoke render failure" not in error_labels[0].cget("text"):
            raise AssertionError("Render exception should be shown in the preview error placeholder.")
        preview.get_source = original_source
        preview.refresh()
        if "rendering error" in preview.status.get().lower():
            raise AssertionError("Preview should recover after restoring valid source.");

        preview.safe_area_enabled.set(True)
        preview._resize()
        root_text = next(w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Label) and w.cget("text") == "Mirror smoke")
        parent_width = root_text.master.winfo_width()
        expected_wrap = adaptive_text_wrap_width(parent_width)
        if root_text.cget("wraplength") != expected_wrap:
            raise AssertionError(f"Text wraplength should use the shared adaptive helper: expected {expected_wrap}, got {root_text.cget('wraplength')}.")
        root_text = next(w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Label) and w.cget("text") == "Mirror smoke")
        parent_width = root_text.master.winfo_width()
        expected_wrap = adaptive_text_wrap_width(parent_width)
        if root_text.cget("wraplength") != expected_wrap:
            raise AssertionError(f"Text wraplength should use the shared adaptive helper: expected {expected_wrap}, got {root_text.cget('wraplength')}.")
        texts = [w.cget("text") for w in _all_widgets(preview.content_frame)
                 if isinstance(w, (tk.Label, tk.Button))]
        expected = {"Mirror smoke", "Spacer vertical start", "Spacer vertical end", "Spacer horizontal start", "Spacer horizontal end", "Stack alignment trailing", "Stack alignment trailing child", "Stack alignment top", "Stack alignment bottom", "Frame trailing", "Flexible width", "Bold weight", "Half opacity", "Inherited bold", "Inherited title", "Sized container", "Flexible container", "Left", "Right", "Disabled action", "Scrollable card", "Overlay base", "Badge", "Clip shape sample"}
        missing = expected - set(texts)
        if missing:
            raise AssertionError(f"Preview widgets missing expected text: {sorted(missing)}")
        vertical_end = next(w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Label) and w.cget("text") == "Spacer vertical end")
        vertical_spacer = next(w for w in vertical_end.master.winfo_children() if isinstance(w, tk.Frame) and w is not vertical_end)
        if vertical_spacer.pack_info().get("expand") != 1 or vertical_spacer.pack_info().get("fill") != "y":
            raise AssertionError(f"VStack Spacer should expand vertically, got {vertical_spacer.pack_info()}")
        horizontal_end = next(w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Label) and w.cget("text") == "Spacer horizontal end")
        horizontal_spacer = next(w for w in horizontal_end.master.winfo_children() if isinstance(w, tk.Frame) and w is not horizontal_end)
        if horizontal_spacer.pack_info().get("expand") != 1 or horizontal_spacer.pack_info().get("fill") != "x":
            raise AssertionError(f"HStack Spacer should expand horizontally, got {horizontal_spacer.pack_info()}")
        trailing_stack = next(w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Frame) and getattr(w, "_mirror_orientation", None) == "vertical" and any(isinstance(c, tk.Label) and c.cget("text") == "Stack alignment trailing" for c in w.winfo_children()))
        trailing_child = next(c for c in trailing_stack.winfo_children() if isinstance(c, tk.Label) and c.cget("text") == "Stack alignment trailing")
        if trailing_child.pack_info().get("anchor") != "e":
            raise AssertionError(f"VStack trailing alignment should use east anchor, got {trailing_child.pack_info()}")
        bottom_stack = next(w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Frame) and getattr(w, "_mirror_orientation", None) == "horizontal" and any(isinstance(c, tk.Label) and c.cget("text") == "Stack alignment top" for c in w.winfo_children()))
        bottom_child = next(c for c in bottom_stack.winfo_children() if isinstance(c, tk.Label) and c.cget("text") == "Stack alignment top")
        if bottom_child.pack_info().get("anchor") != "s":
            raise AssertionError(f"HStack bottom alignment should use south anchor, got {bottom_child.pack_info()}")
        image_widget = next((w for w in _all_widgets(preview.content_frame)
                             if isinstance(w, tk.Label) and getattr(w, "_mirror_asset_placeholder", None) == "smokeAsset"
                             and getattr(w, "_mirror_asset_path", None)), None)
        if image_widget is None or not image_widget.cget("image"):
            raise AssertionError("local PNG asset should load as an actual Tk image, not only a placeholder.")
        symbol_label = next((w for w in _all_widgets(preview.content_frame)
                             if isinstance(w, tk.Label) and getattr(w, "_mirror_symbol_name", None) == "star.fill"), None)
        if symbol_label is None:
            raise AssertionError("system-symbol preview should retain the parsed symbol name star.fill.")
        if getattr(symbol_label, "_mirror_symbol_glyph", None) != "★":
            raise AssertionError("star.fill should map to the expected Unicode stand-in glyph.")
        badge_label = next(w for w in _all_widgets(preview.content_frame)
                           if isinstance(w, tk.Label) and w.cget("text") == "Badge")
        if not badge_label.place_info():
            raise AssertionError("Overlay badge should be placed as an independent layer over its base view.")
        clip_warning = preview.diagnostics.get()
        if "cannot be pixel-clipped" not in clip_warning:
            raise AssertionError(f"clipShape limitation should be explicitly reported, got {clip_warning!r}")
        line_limit_label = next(w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Label) and w.cget("text").startswith("LineLimit smoke"))
        if not line_limit_label.cget("text").endswith("…") or "\n" in line_limit_label.cget("text"):
            raise AssertionError(f"lineLimit(1) should truncate to one ellipsized line, got {line_limit_label.cget('text')!r}")
        color_view_frames = [w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Frame)]
        if not any(w.cget("background") == "#3977D5" and w.cget("width") == 40 and w.cget("height") == 20 for w in color_view_frames):
            raise AssertionError("Color.blue view should render as a sized blue frame.")
        if not any(w.cget("background") == "#3380FF" and w.cget("width") == 40 and w.cget("height") == 20 for w in color_view_frames):
            raise AssertionError("Static RGB Color view should render as a sized frame.")
        background_frame = next((w for w in _all_widgets(preview.content_frame)
                                if isinstance(w, tk.Frame) and w.cget("background") == "#3380FF"), None)
        if background_frame is None:
            raise AssertionError("Static RGB background should be applied to a container frame.")
        inherited_color = next(w for w in _all_widgets(preview.content_frame)
                              if isinstance(w, tk.Label) and w.cget("text") == "Background child")
        if inherited_color.cget("foreground") != "#D94B4B":
            raise AssertionError(f"Container foreground modifier should be inherited by child text, got {inherited_color.cget('foreground')!r}")
        half_opacity = next(w for w in _all_widgets(preview.content_frame)
                            if isinstance(w, tk.Label) and w.cget("text") == "Half opacity")
        if half_opacity.cget("foreground") != "#ECA5A5":
            raise AssertionError(f"Half opacity should blend red with the light background, got {half_opacity.cget('foreground')!r}")
        sized_label = next(w for w in _all_widgets(preview.content_frame)
                           if isinstance(w, tk.Label) and w.cget("text") == "Sized container")
        sized_frame = sized_label.master
        if sized_frame.cget("width") != 180 or sized_frame.cget("height") != 60:
            raise AssertionError(f"Container frame dimensions should be respected, got {(sized_frame.cget('width'), sized_frame.cget('height'))}.")
        if sized_frame.pack_info().get("padx") != 10:
            raise AssertionError(f"Horizontal container padding should include the base margin, got {sized_frame.pack_info()}")
        flex_label = next(w for w in _all_widgets(preview.content_frame)
                          if isinstance(w, tk.Label) and w.cget("text") == "Flexible container")
        if flex_label.master.pack_info().get("fill") != "x":
            raise AssertionError(f"Flexible container width should stretch, got {flex_label.master.pack_info()}")
        scroll_frames = [w for w in _all_widgets(preview.content_frame) if hasattr(w, "_mirror_scroll_canvas")]
        if not scroll_frames:
            raise AssertionError("ScrollView should create a scrollable canvas.")
        scroll_frame = scroll_frames[0]
        if str(scroll_frame._mirror_scrollbar.cget("orient")) != "horizontal":
            raise AssertionError(f"Horizontal ScrollView should use a horizontal scrollbar; got {scroll_frame._mirror_scrollbar.cget('orient')!r}, node orientation={getattr(scroll_frame, '_mirror_scroll_orientation', 'not stored')!r}.")
        root.update()
        scroll_canvas = scroll_frame._mirror_scroll_canvas
        if scroll_canvas.cget("background") != "#A2D1B4":
            raise AssertionError(f"ScrollView background with opacity should tint its canvas, got {scroll_canvas.cget('background')!r}")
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
            raise AssertionError("ZStack children should use aligned place geometry, not sequential pack.")
        positions = [(w.place_info().get("x"), w.place_info().get("y")) for w in overlay_labels]
        if positions[0] != positions[1]:
            raise AssertionError(f"ZStack top-leading layers should align at the same origin; got {positions}")
        if any(w.place_info().get("x") != "0" or w.place_info().get("y") != "0" for w in overlay_labels):
            raise AssertionError(f"ZStack top-leading placement should start at origin: {[w.place_info() for w in overlay_labels]}")
        leading_text = next(w for w in _all_widgets(preview.content_frame)
                            if isinstance(w, tk.Label) and w.cget("text") == "Mirror smoke")
        if leading_text.cget("anchor") != "w":
            raise AssertionError(f"VStack leading alignment should set label anchor west, got {leading_text.cget('anchor')!r}")
        flex_text = next(w for w in _all_widgets(preview.content_frame)
                        if isinstance(w, tk.Label) and w.cget("text") == "Flexible width")
        if flex_text.pack_info().get("fill") != "x":
            raise AssertionError(f"maxWidth infinity should stretch horizontally, got {flex_text.pack_info()}")
        bold_text = next(w for w in _all_widgets(preview.content_frame)
                         if isinstance(w, tk.Label) and w.cget("text") == "Bold weight")
        if "bold" not in str(bold_text.cget("font")).lower():
            raise AssertionError(f"fontWeight bold should use bold font, got {bold_text.cget('font')}")
        inherited_bold = next(w for w in _all_widgets(preview.content_frame)
                               if isinstance(w, tk.Label) and w.cget("text") == "Inherited bold")
        if "bold" not in str(inherited_bold.cget("font")).lower():
            raise AssertionError(f"Container fontWeight should inherit bold, got {inherited_bold.cget('font')!r}")
        inherited_title = next(w for w in _all_widgets(preview.content_frame)
                               if isinstance(w, tk.Label) and w.cget("text") == "Inherited title")
        if "20" not in str(inherited_title.cget("font")):
            raise AssertionError(f"Container title font should inherit size 20, got {inherited_title.cget('font')!r}")
        trailing_text = next(w for w in _all_widgets(preview.content_frame)
                             if isinstance(w, tk.Label) and w.cget("text") == "Frame trailing")
        if trailing_text.cget("anchor") != "e":
            raise AssertionError(f"frame alignment trailing should set label anchor east, got {trailing_text.cget('anchor')!r}")
        hstack_text = next(w for w in _all_widgets(preview.content_frame)
                           if isinstance(w, tk.Label) and w.cget("text") == "Left")
        if hstack_text.cget("anchor") != "s":
            raise AssertionError(f"HStack bottom alignment should set child anchor south, got {hstack_text.cget('anchor')!r}")
        shape_canvases = [w for w in _all_widgets(preview.content_frame) if isinstance(w, tk.Canvas) and w.find_all()]
        if len(shape_canvases) < 2:
            raise AssertionError("Static shape nodes should draw on Canvas widgets.")
        rounded_shape = next((w for w in shape_canvases if str(w.cget("width")) == "120" and str(w.cget("height")) == "60"), None)
        if rounded_shape is None or rounded_shape.find_all() != (1,):
            raise AssertionError("RoundedRectangle should preserve explicit size and draw one shape.")
        if rounded_shape.cget("background") != "#ECA5A5":
            raise AssertionError("Shape background opacity should blend with the preview theme.")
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
        print("SwiftUI Mirror GUI smoke passed: device presets, Safe Area, Dynamic Island/status UI, adaptive Text wrapping, images/symbols, shapes, stacks, text, disabled Button, alignment, ZStack, ScrollView, theme toggle, refresh.")
        preview.close()
        root.update()
        asset_temp.cleanup()
    finally:
        asset_temp.cleanup()
        root.destroy()


if __name__ == "__main__":
    run_smoke_test()
