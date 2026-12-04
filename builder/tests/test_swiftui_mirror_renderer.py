import unittest
import tempfile
import json
from pathlib import Path

from builder.windows_ide.swiftui_mirror_helpers import static_color, font_spec, frame_dimensions, numeric_modifier, alignment_anchor, padding_insets, frame_flex, opacity_value, blend_color, truncate_lines, symbol_glyph, resolve_image_asset, DEVICE_PRESETS, device_preview_geometry, adaptive_text_wrap_width, capsule_polygon_points


class SwiftUIMirrorRendererHelperTests(unittest.TestCase):
    def test_device_preset_data_and_safe_area_insets(self):
        self.assertEqual(DEVICE_PRESETS["iPhone 16 (393 × 852)"]["width"], 393)
        self.assertEqual(DEVICE_PRESETS["iPhone 16 (393 × 852)"]["height"], 852)
        self.assertEqual(DEVICE_PRESETS["iPhone 16 (393 × 852)"]["safe_top"], 59)
        self.assertEqual(DEVICE_PRESETS["iPhone 16 (393 × 852)"]["safe_bottom"], 34)
        geometry = device_preview_geometry(400, 600, "iPhone 16 (393 × 852)")
        self.assertGreater(geometry["island_sensor_size"], geometry["island_sensor_inner_size"])
        self.assertGreater(geometry["island_sensor_inner_size"], 0)
        generic = device_preview_geometry(400, 600, "Generic iPhone (390 × 844)")
        self.assertEqual(generic["island_sensor_size"], 0)
        self.assertEqual(DEVICE_PRESETS["Generic iPhone (390 × 844)"]["safe_top"], 0)

    def test_geometry_fits_canvas_and_keeps_device_ratio(self):
        geometry = device_preview_geometry(400, 600, "iPhone 16 (393 × 852)")
        self.assertLessEqual(geometry["width"], 370)
        self.assertLessEqual(geometry["height"], 570)
        self.assertAlmostEqual(geometry["width"] / geometry["height"], 393 / 852, places=2)
        self.assertEqual(geometry["safe_top"], round(59 * geometry["scale"]))
        self.assertEqual(geometry["safe_bottom"], round(34 * geometry["scale"]))

    def test_dynamic_island_capsule_geometry(self):
        points = capsule_polygon_points(10, 20, 120, 36)
        self.assertEqual(len(points), 52)
        xs, ys = points[0::2], points[1::2]
        self.assertAlmostEqual(min(xs), 10, places=4)
        self.assertAlmostEqual(max(xs), 130, places=4)
        self.assertAlmostEqual(min(ys), 20, places=4)
        self.assertAlmostEqual(max(ys), 56, places=4)

    def test_adaptive_text_wrap_width_tracks_container(self):
        self.assertEqual(adaptive_text_wrap_width(250), 234)
        self.assertEqual(adaptive_text_wrap_width(120), 104)
        self.assertEqual(adaptive_text_wrap_width(60), 44)
        self.assertEqual(adaptive_text_wrap_width(12), 1)
        self.assertEqual(adaptive_text_wrap_width(500), 300)
        self.assertEqual(adaptive_text_wrap_width(None), 300)

    def test_alignment_anchor_conversion(self):
        self.assertEqual(alignment_anchor(".leading"), "w")
        self.assertEqual(alignment_anchor(".trailing"), "e")
        self.assertEqual(alignment_anchor(".top"), "n")
        self.assertEqual(alignment_anchor(".bottom"), "s")
        self.assertEqual(alignment_anchor(".topLeading"), "nw")
        self.assertEqual(alignment_anchor(".topTrailing"), "ne")
        self.assertEqual(alignment_anchor(".bottomLeading"), "sw")
        self.assertEqual(alignment_anchor(".bottomTrailing"), "se")
        self.assertEqual(alignment_anchor(".center"), "center")

    def test_basic_named_color_mapping(self):
        self.assertEqual(static_color("Color.blue", "#000000"), "#3977D5")
        self.assertEqual(static_color("Color.red", "#000000"), "#D94B4B")

    def test_rgb_color_components_are_converted_and_clamped(self):
        self.assertEqual(static_color("Color(red: 0.2, green: 0.5, blue: 1.0)", "fallback"), "#3380FF")
        self.assertEqual(static_color("Color(red: 1.2, green: -0.1, blue: 0.0)", "fallback"), "#FF0000")

    def test_unknown_color_uses_fallback(self):
        self.assertEqual(static_color("Color.custom", "#ABCDEF"), "#ABCDEF")

    def test_hex_color_is_preserved(self):
        self.assertEqual(static_color("#123456", "fallback"), "#123456")

    def test_clear_color_uses_valid_theme_fallback(self):
        self.assertEqual(static_color("Color.clear", "#FAFAFA"), "#FAFAFA")

    def test_semantic_fonts_and_custom_system_size(self):
        self.assertEqual(font_spec(".title2"), (20, True))
        self.assertEqual(font_spec(".body"), (13, False))
        self.assertEqual(font_spec(".system(size: 28, weight: .bold)"), (28, True))

    def test_explicit_frame_dimensions_are_bounded(self):
        self.assertEqual(frame_dimensions("width: 120, height: 80"), {"width": 120, "height": 80})
        self.assertEqual(frame_dimensions("width: 9999"), {"width": 500})

    def test_padding_edges_and_default(self):
        self.assertEqual(padding_insets(True), (10, 10, 10, 10))
        self.assertEqual(padding_insets(".horizontal, 12"), (12, 0, 12, 0))
        self.assertEqual(padding_insets(".leading, 8"), (8, 0, 0, 0))
        self.assertEqual(padding_insets(".bottom"), (0, 0, 0, 10))

    def test_frame_flexible_dimensions(self):
        self.assertEqual(frame_flex("maxWidth: .infinity"), {"maxWidth": True, "maxHeight": False})
        self.assertEqual(frame_flex("maxHeight: .infinity"), {"maxWidth": False, "maxHeight": True})
        self.assertEqual(frame_flex("width: 200"), {"maxWidth": False, "maxHeight": False})

    def test_opacity_parser_clamps_static_values(self):
        self.assertEqual(opacity_value("0.5"), 0.5)
        self.assertEqual(opacity_value("-0.2"), 0.0)
        self.assertEqual(opacity_value("1.5"), 1.0)

    def test_opacity_blends_hex_colors(self):
        self.assertEqual(blend_color("#D94B4B", "#FFFFFF", 0.5), "#ECA5A5")
        self.assertEqual(blend_color("#D94B4B", "#FFFFFF", 0), "#FFFFFF")
        self.assertEqual(blend_color("#D94B4B", "#FFFFFF", 1), "#D94B4B")

    def test_line_limit_helper_ellipsizes_overflow(self):
        self.assertEqual(truncate_lines("short text", 1, 12), "short text")
        result = truncate_lines("one two three four five six", 1, 12)
        self.assertTrue(result.endswith("…"))
        self.assertLessEqual(len(result), 12)
        self.assertEqual(truncate_lines("one two three four five six", 2, 12).count("\n"), 1)

    def test_symbol_glyph_known_and_unknown_fallbacks(self):
        self.assertEqual(symbol_glyph("star.fill"), "★")
        self.assertEqual(symbol_glyph("heart.fill"), "♥")
        self.assertEqual(symbol_glyph("checkmark"), "✓")
        self.assertEqual(symbol_glyph("unsupported.symbol"), "◇")


    def test_resolve_asset_file_in_resource_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            image = root / "Resources" / "Images" / "badge.png"
            image.parent.mkdir(parents=True)
            image.write_bytes(b"fixture")
            self.assertEqual(resolve_image_asset(root, "badge"), str(image.resolve()))
            self.assertIsNone(resolve_image_asset(root, "../badge"))
            self.assertIsNone(resolve_image_asset(root, "not-found"))

    def test_resolve_asset_catalog_imageset_filename(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            imageset = root / "Assets.xcassets" / "Logo.imageset"
            imageset.mkdir(parents=True)
            image = imageset / "logo.png"
            image.write_bytes(b"fixture")
            (imageset / "Contents.json").write_text(json.dumps({
                "images": [{"filename": "logo.png", "idiom": "universal"}],
                "info": {"version": 1, "author": "xcode"}
            }), encoding="utf-8")
            self.assertEqual(resolve_image_asset(root, "Logo"), str(image.resolve()))

    def test_numeric_modifier_clamps_values(self):
        self.assertEqual(numeric_modifier("padding(12)", maximum=24), 12)
        self.assertEqual(numeric_modifier("padding(-3)", maximum=24), 0)


if __name__ == "__main__":
    unittest.main()
