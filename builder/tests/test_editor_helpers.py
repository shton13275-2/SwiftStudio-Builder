import tempfile
import unittest
from pathlib import Path

from builder.windows_ide.editor_helpers import project_tree_entries, completion_popup_position


class ProjectTreeEntriesTests(unittest.TestCase):
    def test_exposes_only_workflow_directory_and_yaml_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "build.yml").write_text("name: Build", encoding="utf-8")
            (workflows / "build.yaml").write_text("name: Build", encoding="utf-8")
            (workflows / ".hidden.yml").write_text("hidden", encoding="utf-8")
            (workflows / "notes.txt").write_text("not workflow", encoding="utf-8")
            (root / ".other").mkdir()
            (root / ".other" / "hidden.swift").write_text("hidden", encoding="utf-8")
            (root / "App.swift").write_text("struct App {}", encoding="utf-8")

            paths = [entry[0] for entry in project_tree_entries(root)]
            self.assertIn(".github", paths)
            self.assertIn(".github/workflows", paths)
            self.assertIn(".github/workflows/build.yml", paths)
            self.assertIn(".github/workflows/build.yaml", paths)
            self.assertIn("App.swift", paths)
            self.assertNotIn(".github/workflows/.hidden.yml", paths)
            self.assertNotIn(".github/workflows/notes.txt", paths)
            self.assertNotIn(".other", paths)
            self.assertNotIn(".other/hidden.swift", paths)

    def test_workflow_files_are_only_direct_yaml_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            workflows = root / ".github" / "workflows"
            nested = workflows / "nested"
            nested.mkdir(parents=True)
            (nested / "build.yml").write_text("nested", encoding="utf-8")
            paths = [entry[0] for entry in project_tree_entries(root)]
            self.assertNotIn(".github/workflows/nested", paths)
            self.assertNotIn(".github/workflows/nested/build.yml", paths)

    def test_completion_popup_position_placement_and_screen_clamping(self):
        self.assertEqual(completion_popup_position(100, 100, 20, 200, 120, 800, 600), (100, 120))
        self.assertEqual(completion_popup_position(700, 500, 20, 200, 120, 800, 600), (592, 380))
        self.assertEqual(completion_popup_position(-30, 10, 20, 200, 120, 800, 600), (8, 30))


if __name__ == "__main__":
    unittest.main()
