import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from builder.integration.execute_build_request import execute_request
from builder.integration.result_report import validate_result


class ExecuteBuildRequestTests(unittest.TestCase):
    def make_request(self, target="inspect", project_path="project"):
        return {
            "schema_version": "1.0",
            "request_id": "test-001",
            "target": target,
            "project_path": project_path,
        }

    def test_inspect_request_produces_valid_result_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            project = workspace / "project"
            project.mkdir()
            (project / "Main.swift").write_text("print(\"hello\")\n", encoding="utf-8")
            result = execute_request(self.make_request(), workspace, workspace / "inspection.json")
            self.assertEqual(result["status"], "success")
            self.assertEqual(validate_result(result), [])
            report = json.loads((workspace / "inspection.json").read_text(encoding="utf-8"))
            self.assertEqual(report["counts"]["swift_files"], 1)

    def test_device_ipa_target_reports_missing_xcode_container(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            (workspace / "project").mkdir()
            result = execute_request(self.make_request(target="device_ipa"), workspace, workspace / "inspection.json")
            self.assertEqual(result["status"], "failure")
            self.assertIn("Could not uniquely detect", result["diagnostics"][0]["message"])
            self.assertEqual(validate_result(result), [])

    def test_simulator_target_reports_missing_xcode_container(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            (workspace / "project").mkdir()
            result = execute_request(self.make_request(target="simulator"), workspace, workspace / "inspection.json")
            self.assertEqual(result["status"], "failure")
            self.assertIn("Could not uniquely detect", result["diagnostics"][0]["message"])
            self.assertEqual(validate_result(result), [])

    def test_device_ipa_result_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            artifact = workspace / "Demo.ipa"
            artifact.write_bytes(b"unsigned-ipa")
            request = self.make_request(target="device_ipa")
            with patch("builder.integration.execute_build_request.build_device_ipa_request", return_value={
                "success": True, "diagnostics": ["Device build succeeded."],
                "toolchain": {"swift_version": "Swift 6", "xcode_version": "Xcode 26", "sdk": "iOS Device"},
                "artifacts": [{"path": artifact, "name": artifact.name}],
            }):
                result = execute_request(request, workspace, workspace / "inspection.json")
            self.assertEqual(result["status"], "success")
            self.assertEqual(result["toolchain"]["sdk"], "iOS Device")
            self.assertEqual(result["artifacts"][0]["size_bytes"], len(b"unsigned-ipa"))
            self.assertEqual(validate_result(result), [])

    def test_simulator_request_converts_build_artifacts_to_result_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            artifact = workspace / "sample.zip"
            artifact.write_bytes(b"artifact")
            request = self.make_request(target="simulator")
            with patch("builder.integration.execute_build_request.build_simulator_request", return_value={
                "success": True,
                "diagnostics": ["Build succeeded."],
                "toolchain": {"swift_version": "Swift 6", "xcode_version": "Xcode 26", "sdk": "iOS Simulator"},
                "artifacts": [{"path": artifact, "name": artifact.name}],
            }):
                result = execute_request(request, workspace, workspace / "inspection.json")
            self.assertEqual(result["status"], "success")
            self.assertEqual(result["toolchain"]["xcode_version"], "Xcode 26")
            self.assertEqual(result["artifacts"][0]["size_bytes"], 8)
            self.assertEqual(validate_result(result), [])

    def test_simulator_runner_exception_returns_structured_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            with patch("builder.integration.execute_build_request.build_simulator_request", side_effect=RuntimeError("test error")):
                result = execute_request(self.make_request(target="simulator"), workspace, workspace / "inspection.json")
            self.assertEqual(result["status"], "failure")
            self.assertIn("RuntimeError", result["diagnostics"][0]["message"])
            self.assertEqual(validate_result(result), [])

    def test_rejects_project_path_symlink_escape(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            workspace = Path(tmp)
            (workspace / "project").symlink_to(Path(outside), target_is_directory=True)
            result = execute_request(self.make_request(), workspace, workspace / "inspection.json")
            self.assertEqual(result["status"], "failure")
            self.assertIn("escapes", result["diagnostics"][0]["message"])

    def test_missing_project_directory_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = execute_request(self.make_request(project_path="missing"), Path(tmp), Path(tmp) / "inspection.json")
            self.assertEqual(result["status"], "failure")
            self.assertIn("existing directory", result["diagnostics"][0]["message"])


if __name__ == "__main__":
    unittest.main()
