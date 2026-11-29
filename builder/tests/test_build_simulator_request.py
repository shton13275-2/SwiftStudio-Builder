import json
import plistlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from builder.integration.build_simulator_request import build_simulator_request, discover_container


class SimulatorRequestBuildTests(unittest.TestCase):
    def make_project(self, workspace):
        project_root = workspace / "project"
        project_root.mkdir()
        (project_root / "Demo.xcodeproj").mkdir()
        return project_root

    def fake_xcode_run(self, schemes):
        def fake_run(command, capture_output, text, check):
            if "-list" in command:
                listing = {"project": {"schemes": schemes}}
                return type("Completed", (), {"returncode": 0, "stdout": json.dumps(listing), "stderr": ""})()
            if "-derivedDataPath" in command:
                derived_data = Path(command[command.index("-derivedDataPath") + 1])
                app = derived_data / "Build" / "Products" / "Debug-iphonesimulator" / "Demo.app"
                app.mkdir(parents=True, exist_ok=True)
                (app / "Demo").write_bytes(b"fake executable")
                (app / "Info.plist").write_bytes(plistlib.dumps({
                    "CFBundleIdentifier": "org.example.demo",
                    "CFBundleExecutable": "Demo",
                }))
                return type("Completed", (), {"returncode": 0, "stdout": "Build succeeded", "stderr": ""})()
            return type("Completed", (), {"returncode": 0, "stdout": "", "stderr": ""})()
        return fake_run

    def test_prefers_single_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Demo.xcodeproj").mkdir()
            (root / "Demo.xcworkspace").mkdir()
            self.assertEqual(discover_container(root)[0], "workspace")

    def test_ignores_containers_in_generated_folders_case_insensitively(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "DerivedData" / "Products" / "Demo.xcodeproj").mkdir(parents=True)
            (root / "build" / "Cache.xcworkspace").mkdir(parents=True)
            self.assertIsNone(discover_container(root))

    def test_ignores_internal_project_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "Demo.xcodeproj"
            (project / "project.xcworkspace").mkdir(parents=True)
            detected = discover_container(root)
            self.assertEqual(detected[0], "project")
            # macOS may expose temporary paths through /var or its /private alias.
            self.assertEqual(detected[1].resolve(), project.resolve())

    def test_fails_when_multiple_project_containers_are_ambiguous(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "One.xcodeproj").mkdir()
            (root / "Two.xcodeproj").mkdir()
            self.assertIsNone(discover_container(root))

    def test_symlinked_project_container_is_not_selected(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root = Path(tmp)
            (root / "External.xcodeproj").symlink_to(Path(outside), target_is_directory=True)
            self.assertIsNone(discover_container(root))

    def test_builds_and_packages_single_scheme_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            self.make_project(workspace)
            request = {"request_id": "req-1", "project_path": "project", "target": "simulator"}
            with patch("builder.integration.build_simulator_request.subprocess.run", side_effect=self.fake_xcode_run(["Demo"])):
                result = build_simulator_request(request, workspace)
            self.assertTrue(result["success"], result.get("diagnostics"))
            self.assertEqual(result["scheme"], "Demo")
            self.assertTrue(any(item["name"].endswith("-Simulator.zip") for item in result["artifacts"]))

    def test_requires_scheme_when_multiple_schemes_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            self.make_project(workspace)
            request = {"request_id": "req-2", "project_path": "project", "target": "simulator"}
            with patch("builder.integration.build_simulator_request.subprocess.run", side_effect=self.fake_xcode_run(["Demo", "Tests"])):
                result = build_simulator_request(request, workspace)
            self.assertFalse(result["success"])
            self.assertIn("Multiple schemes", result["diagnostics"][0])

    def test_explicit_scheme_selects_requested_scheme(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            self.make_project(workspace)
            request = {"request_id": "req-3", "project_path": "project", "target": "simulator", "scheme": "Tests"}
            with patch("builder.integration.build_simulator_request.subprocess.run", side_effect=self.fake_xcode_run(["Demo", "Tests"])):
                result = build_simulator_request(request, workspace)
            self.assertTrue(result["success"], result.get("diagnostics"))
            self.assertEqual(result["scheme"], "Tests")


if __name__ == "__main__":
    unittest.main()
