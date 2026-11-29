import json
import tempfile
import unittest
from pathlib import Path

from builder.integration.result_report import create_result, write_result, validate_result


class ResultReportTests(unittest.TestCase):
    def test_creates_success_result(self):
        result = create_result(
            "req-01",
            "success",
            "0.6.0",
            diagnostics=[{"level": "info", "message": "Build passed."}],
            toolchain={"runner_os": "macOS"},
            artifacts=[{"name": "sample.zip", "size_bytes": 42, "sha256": None, "download_url": None}],
        )
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["request_id"], "req-01")
        self.assertEqual(result["schema_version"], "1.0")

    def test_result_validation_rejects_schema_mismatch(self):
        result = create_result(
            "req-invalid", "failure", "0.6.0",
            diagnostics=[{"severity": "error", "message": "Bad field name."}],
        )
        self.assertTrue(validate_result(result))

    def test_validation_rejects_unhashable_status_and_level(self):
        result = create_result("req", "success", "0.6.0")
        result["status"] = ["success"]
        self.assertTrue(validate_result(result))
        result = create_result("req", "success", "0.6.0", diagnostics=[{"level": ["info"], "message": "test"}])
        self.assertTrue(validate_result(result))

    def test_rejects_non_hex_sha_and_boolean_size(self):
        result = create_result("req", "success", "0.6.0", artifacts=[
            {"name": "a.zip", "size_bytes": True, "sha256": "z" * 64, "download_url": None}
        ])
        errors = validate_result(result)
        self.assertTrue(any("size_bytes" in error for error in errors))
        self.assertTrue(any("sha256" in error for error in errors))

    def test_rejects_invalid_status(self):
        with self.assertRaises(ValueError):
            create_result("req-01", "unknown", "0.6.0")

    def test_writes_json_file(self):
        result = create_result("req-02", "failure", "0.6.0")
        with tempfile.TemporaryDirectory() as directory:
            path = write_result(result, Path(directory) / "nested" / "result.json")
            parsed = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(parsed["status"], "failure")
            self.assertEqual(parsed["request_id"], "req-02")


if __name__ == "__main__":
    unittest.main()
