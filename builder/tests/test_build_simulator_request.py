import json
import plistlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from builder.integration.build_simulator_request import build_simulator_request, discover_container


class SimulatorRequestBuildTests(unittest.TestCase):
    def test_prefers_single_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Demo.xcodeproj").mkdir()
            (root / "Demo.xcworkspace").mkdir()
            self.assertEqual(discover_container(root)[0], "workspace")

    def test_fails_when_multiple_project_containers_are_ambiguous(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "One.xcodeproj").mkdir()
            (root / "Two.xcodeproj").mkdir()
            self.assertIsNone(discover_container(root))

    def test_builds_and_packages_single_scheme_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            project_root = workspace / "project"
            project_root.mkdir()
            (project_root / "Demo.xcodeproj").mkdir()
            app = workspace / "build-output" / "req-1" / "DerivedData" / "Build" / "Products" / "Debug-iphonesimulator" / "Demo.app"
            app.mkdir(parents=True)
            (app / "Demo").write_bytes(b"fake executable")
            (app / "Info.plist").write_bytes(plistlib.dumps({
                "CFBundleIdentifier": "org.example.demo",
                "CFBundleExecutable": "Demo",
            }))

            def fake_run(command, capture_output, text, check):
                if "-list" in command:
                    return type("Completed", (), {
                        "returncode": 0,
                        "stdout": json.dumps({"project": {"schemes": ["Demo"]}}),
                        "stderr": "",
                    })()
                return type("Completed", (), {"returncode": 0, "stdout": "Build succeeded", "stderr": ""})()

            request = {"request_id": "req-1", "project_path": "project", "target": "simulator"}
            with patch("builder.integration.build_simulator_request.subprocess.run", side_effect=fake_run):
                result = build_simulator_request(request, workspace)
            self.assertTrue(result["success"], result.get("diagnostics"))
            self.assertEqual(result["scheme"], "Demo")
            self.assertTrue(any(item["name"].endswith("-Simulator.zip") for item in result["artifacts"]))

    def test_requires_scheme_when_multiple_schemes_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            project_root = workspace / "project"
            project_root.mkdir()
            (project_root / "Demo.xcodeproj").mkdir()

            def fake_run(command, capture_output, text, check):
                return type("Completed", (), {
                    "returncode": 0,
                    "stdout": json.dumps({"project": {"schemes": ["Demo", "Tests"]}}),
                    "stderr": "",
                })()

            with patch("builder.integration.build_simulator_request.subprocess.run", side_effect=fake_run):
                result = build_simulator_request({"request_id": "req-2", "project_path": "project"}, workspace)
            self.assertFalse(result["success"])
            self.assertIn("Multiple schemes", result["diagnostics"][0])


if __name__ == "__main__":
    unittest.main()
