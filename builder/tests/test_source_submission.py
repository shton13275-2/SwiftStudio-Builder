import tempfile
import unittest
from pathlib import Path

from builder.windows_ide.source_submission import collect_submission_files


class SourceSubmissionSelectionTests(unittest.TestCase):
    def test_selects_project_text_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ContentView.swift").write_text("struct ContentView {}\n", encoding="utf-8")
            (root / "Info.plist").write_text("<plist/>", encoding="utf-8")
            result = collect_submission_files(root)
            self.assertEqual([f.relative_path for f in result], ["ContentView.swift", "Info.plist"])

    def test_includes_xcode_project_container_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project = root / "Demo.xcodeproj"
            schemes = project / "xcshareddata" / "xcschemes"
            schemes.mkdir(parents=True)
            (project / "project.pbxproj").write_text("project settings", encoding="utf-8")
            (schemes / "Demo.xcscheme").write_text("scheme settings", encoding="utf-8")
            selected = collect_submission_files(root)
            self.assertEqual(
                [item.relative_path for item in selected],
                ["Demo.xcodeproj/project.pbxproj", "Demo.xcodeproj/xcshareddata/xcschemes/Demo.xcscheme"],
            )

    def test_excludes_hidden_generated_secret_and_binary_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".hidden.swift").write_text("hidden", encoding="utf-8")
            (root / ".env").write_text("SECRET=value", encoding="utf-8")
            (root / "AuthToken.swift").write_text("token", encoding="utf-8")
            (root / "DerivedData").mkdir()
            (root / "DerivedData" / "Generated.swift").write_text("generated", encoding="utf-8")
            (root / "image.png").write_bytes(b"not text")
            (root / "bad.swift").write_bytes(b"\xff\xfe")
            result = collect_submission_files(root)
            self.assertEqual(result, [])

    def test_ignores_nul_binary_and_oversized_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "binary.swift").write_bytes(b"abc\x00def")
            (root / "large.swift").write_text("12345", encoding="utf-8")
            result = collect_submission_files(root, max_file_bytes=4)
            self.assertEqual(result, [])

    def test_symlinks_are_skipped(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            external = root.parent / "external.swift"
            external.write_text("outside", encoding="utf-8")
            link = root / "linked.swift"
            try:
                link.symlink_to(external)
            except (OSError, NotImplementedError):
                self.skipTest("Symlink creation unavailable in this environment")
            self.assertEqual(collect_submission_files(root), [])

    def test_skips_file_over_remaining_total_budget_and_keeps_later_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "A.swift").write_text("1234", encoding="utf-8")
            (root / "B.swift").write_text("12", encoding="utf-8")
            result = collect_submission_files(root, max_total_bytes=2)
            self.assertEqual([item.relative_path for item in result], ["B.swift"])

    def test_total_bytes_and_file_count_limits(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("A.swift", "B.swift", "C.swift"):
                (root / name).write_text("123", encoding="utf-8")
            self.assertEqual(len(collect_submission_files(root, max_files=2)), 2)
            self.assertEqual(len(collect_submission_files(root, max_total_bytes=5)), 1)

    def test_invalid_root_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                collect_submission_files(Path(temp) / "missing")


if __name__ == "__main__":
    unittest.main()
