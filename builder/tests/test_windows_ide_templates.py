import ast
import unittest
import tempfile
from pathlib import Path

from builder.windows_ide.project_templates import create_project_files, sanitize_project_name
from builder.windows_ide.editor_helpers import line_number_text, find_swift_tokens, project_tree_entries


class ProjectTemplateTests(unittest.TestCase):
    def test_windows_ui_module_has_valid_python_syntax(self):
        path = Path(__file__).parents[1] / "windows_ide" / "main.py"
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        compile(tree, str(path), "exec")

    def test_editor_has_save_all_close_and_dirty_confirmation_actions(self):
        path = Path(__file__).parents[1] / "windows_ide" / "main.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        app_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "SwiftStudioApp")
        methods = {node.name for node in app_class.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        self.assertTrue({"save_all", "close_active_tab", "_confirm_all_dirty", "_on_window_close", "connect_github", "submit_project", "start_cloud_build", "toggle_cloud_tracking", "_start_cloud_tracking", "_stop_cloud_tracking", "_poll_cloud_build", "_handle_cloud_poll_result", "_show_build_diagnostics", "_view_job_logs", "_show_extracted_diagnostics"}.issubset(methods))

    def test_editor_completion_popup_and_lsp_detection_are_integrated(self):
        path = Path(__file__).parents[1] / "windows_ide" / "main.py"
        source = path.read_text(encoding="utf-8")
        for expected in (
            "_completion_manual", "_completion_key_release", "_completion_key_press",
            "_show_completion", "_insert_completion", "_hide_completion",
            "Control-space", "Check Swift LSP", "completion_candidates",
        ):
            self.assertIn(expected, source)

    def test_cloud_build_dialog_offers_and_dispatches_targets(self):
        path = Path(__file__).parents[1] / "windows_ide" / "main.py"
        source = path.read_text(encoding="utf-8")
        self.assertIn('values=("Device IPA (unsigned)", "iOS Simulator")', source)
        self.assertIn('"Device IPA (unsigned)": "device_ipa"', source)
        self.assertIn('"iOS Simulator": "simulator"', source)
        self.assertIn('"target": target', source)

    def test_source_submission_preview_labels_binary_assets(self):
        path = Path(__file__).parents[1] / "windows_ide" / "main.py"
        source = path.read_text(encoding="utf-8")
        self.assertIn("if item.is_binary:", source)
        self.assertIn('tags.append("BINARY")', source)
        self.assertIn("item.content for item in files", source)

    def test_artifact_metadata_inspection_is_connected_to_download_flow(self):
        path = Path(__file__).parents[1] / "windows_ide" / "main.py"
        source = path.read_text(encoding="utf-8")
        self.assertIn("inspect_artifact_zip(Path(destination))", source)
        for field in ("bundle_identifier", "build_target", "code_signing", "sha256", "checksum_verified"):
            self.assertIn(f"metadata.get('{field}')", source)

    def test_line_numbers_follow_newline_count(self):
        self.assertEqual(line_number_text("first" + chr(10) + "second" + chr(10) + "third"), "1" + chr(10) + "2" + chr(10) + "3")
        self.assertEqual(line_number_text(""), "1")

    def test_swift_highlighting_detects_basic_tokens(self):
        tokens = find_swift_tokens('let title: String = "Hi"' + chr(10) + '// comment')
        kinds = [kind for kind, _start, _end in tokens]
        self.assertIn("keyword", kinds)
        self.assertIn("type", kinds)
        self.assertIn("string", kinds)
        self.assertIn("comment", kinds)

    def test_project_tree_helper_prunes_generated_folders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "DerivedData" / "Generated").mkdir(parents=True)
            (root / "DerivedData" / "Generated" / "Fake.swift").write_text("generated", encoding="utf-8")
            (root / "build" / "Cache").mkdir(parents=True)
            (root / "build" / "Cache" / "Other.swift").write_text("generated", encoding="utf-8")
            paths = [entry[0] for entry in project_tree_entries(root)]
            self.assertEqual(paths, [])

    def test_project_tree_helper_skips_symlinks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            external = root.parent / "outside"
            external.mkdir(exist_ok=True)
            (external / "secret.swift").write_text("secret", encoding="utf-8")
            link = root / "linked"
            try:
                link.symlink_to(external, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Symlink creation unavailable in this environment")
            self.assertEqual(project_tree_entries(root), [])

    def test_project_tree_helper_rejects_missing_root(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                project_tree_entries(Path(temp) / "missing")

    def test_project_tree_helper_shows_xcode_project_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project = root / "Demo.xcodeproj"
            (project / "xcshareddata" / "xcschemes").mkdir(parents=True)
            (project / "project.pbxproj").write_text("project", encoding="utf-8")
            (project / "xcshareddata" / "xcschemes" / "Demo.xcscheme").write_text("scheme", encoding="utf-8")
            paths = [entry[0] for entry in project_tree_entries(root)]
            self.assertIn("Demo.xcodeproj", paths)
            self.assertIn("Demo.xcodeproj/project.pbxproj", paths)
            self.assertIn("Demo.xcodeproj/xcshareddata/xcschemes/Demo.xcscheme", paths)

    def test_project_tree_helper_lists_nested_directories_and_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Sources" / "Views").mkdir(parents=True)
            (root / "Sources" / "Views" / "MainView.swift").write_text("struct MainView {}", encoding="utf-8")
            (root / ".hidden").mkdir()
            (root / ".hidden" / "secret.txt").write_text("skip", encoding="utf-8")
            entries = project_tree_entries(root)
            relative_paths = [entry[0] for entry in entries]
            self.assertIn("Sources", relative_paths)
            self.assertIn("Sources/Views", relative_paths)
            self.assertIn("Sources/Views/MainView.swift", relative_paths)
            self.assertNotIn(".hidden", relative_paths)
            self.assertNotIn(".hidden/secret.txt", relative_paths)

    def test_generates_swiftui_xcode_project(self):
        files = create_project_files("DemoApp")
        self.assertIn("Sources/DemoAppApp.swift", files)
        self.assertIn("Sources/ContentView.swift", files)
        self.assertIn("DemoApp.xcodeproj/project.pbxproj", files)
        self.assertIn("DemoApp.xcodeproj/xcshareddata/xcschemes/DemoApp.xcscheme", files)
        self.assertIn("@main", files["Sources/DemoAppApp.swift"])
        self.assertIn("struct ContentView: View", files["Sources/ContentView.swift"])
        self.assertIn("PBXNativeTarget", files["DemoApp.xcodeproj/project.pbxproj"])
        self.assertIn('BlueprintName="DemoApp"', files["DemoApp.xcodeproj/xcshareddata/xcschemes/DemoApp.xcscheme"])

    def test_bundle_identifier_replaces_underscores(self):
        files = create_project_files("Demo_App")
        self.assertIn("Bundle identifier: org.swiftstudio.demo-app", files["README.md"])

    def test_sanitizes_name(self):
        self.assertEqual(sanitize_project_name("My App!"), "MyApp")

    def test_prefixes_digit(self):
        self.assertEqual(sanitize_project_name("123Test"), "App123Test")

    def test_rejects_empty_after_sanitization(self):
        with self.assertRaises(ValueError):
            sanitize_project_name("!!!")


if __name__ == "__main__":
    unittest.main()
