import unittest

from builder.windows_ide.swiftui_mirror_renderer import SwiftUIMirrorPreview, _static_color


class SwiftUIMirrorRendererTests(unittest.TestCase):
    def test_basic_named_color_mapping(self):
        self.assertEqual(_static_color("Color.blue", "#000000"), "#3977D5")
        self.assertEqual(_static_color("Color.red", "#000000"), "#D94B4B")

    def test_unknown_color_uses_fallback(self):
        self.assertEqual(_static_color("Color.custom", "#ABCDEF"), "#ABCDEF")

    def test_renderer_class_imports_without_creating_window(self):
        self.assertTrue(callable(SwiftUIMirrorPreview))


if __name__ == "__main__":
    unittest.main()
