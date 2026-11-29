import unittest
from builder.windows_ide.project_templates import create_project_files, sanitize_project_name

class ProjectTemplateTests(unittest.TestCase):
    def test_generates_swiftui_files(self):
        files = create_project_files("DemoApp")
        self.assertIn("Sources/DemoAppApp.swift", files)
        self.assertIn("Sources/ContentView.swift", files)
        self.assertIn("@main", files["Sources/DemoAppApp.swift"])
        self.assertIn("struct ContentView: View", files["Sources/ContentView.swift"])

    def test_sanitizes_name(self):
        self.assertEqual(sanitize_project_name("My App!"), "MyApp")

    def test_prefixes_digit(self):
        self.assertEqual(sanitize_project_name("123Test"), "App123Test")

    def test_rejects_empty_after_sanitization(self):
        with self.assertRaises(ValueError):
            sanitize_project_name("!!!")

if __name__ == "__main__":
    unittest.main()
