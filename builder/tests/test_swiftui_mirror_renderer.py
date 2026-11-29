import unittest

from builder.windows_ide.swiftui_mirror_helpers import static_color


class SwiftUIMirrorRendererHelperTests(unittest.TestCase):
    def test_basic_named_color_mapping(self):
        self.assertEqual(static_color("Color.blue", "#000000"), "#3977D5")
        self.assertEqual(static_color("Color.red", "#000000"), "#D94B4B")

    def test_unknown_color_uses_fallback(self):
        self.assertEqual(static_color("Color.custom", "#ABCDEF"), "#ABCDEF")

    def test_hex_color_is_preserved(self):
        self.assertEqual(static_color("#123456", "fallback"), "#123456")


if __name__ == "__main__":
    unittest.main()
