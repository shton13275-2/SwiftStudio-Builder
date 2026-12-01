import unittest
import tempfile
import json
from pathlib import Path

from builder.windows_ide.swiftui_mirror_helpers import static_color, font_spec, frame_dimensions, numeric_modifier, alignment_anchor, padding_insets, frame_flex, opacity_value, blend_color, truncate_lines, symbol_glyph, resolve_image_asset


class SwiftUIMirrorRendererHelperTests(unittest.TestCase):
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
