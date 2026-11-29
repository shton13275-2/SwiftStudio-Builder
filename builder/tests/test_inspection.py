import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from run_builder import inspect_project


class ProjectInspectionTests(unittest.TestCase):
    def test_detects_swift_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "Package.swift").write_text("// package", encoding="utf-8")
            (root / "Sources").mkdir()
            (root / "Sources" / "App.swift").write_text("print(1)", encoding="utf-8")
            result = inspect_project(root)
            self.assertTrue(result["detected"])
            self.assertIn("Swift Package", result["project_types"])
            self.assertEqual(result["counts"]["swift_files"], 1)

    def test_detects_xcode_project_container(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "Demo.xcodeproj").mkdir()
            (root / "Demo.xcodeproj" / "project.pbxproj").write_text("// project", encoding="utf-8")
            result = inspect_project(root)
            self.assertIn("Xcode Project", result["project_types"])
            self.assertEqual(result["counts"]["xcode_projects"], 1)
            self.assertEqual(result["xcode_projects"], ["Demo.xcodeproj"])

    def test_skips_generated_folders_case_insensitively(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            generated = root / "deriveddata" / "Generated.swift"
            generated.parent.mkdir()
            generated.write_text("print(0)", encoding="utf-8")
            result = inspect_project(root)
            self.assertFalse(result["detected"])
            self.assertEqual(result["counts"]["swift_files"], 0)

    def test_empty_folder_is_not_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = inspect_project(pathlib.Path(tmp))
            self.assertFalse(result["detected"])
            self.assertEqual(result["project_types"], [])


if __name__ == "__main__":
    unittest.main()
