import unittest

from builder.integration.validate_build_request import validate_request


class BuildRequestValidationTests(unittest.TestCase):
    def valid(self):
        return {
            "schema_version": "1.0",
            "request_id": "sample-001",
            "target": "inspect",
            "project_path": "builder/samples",
        }

    def test_valid_request(self):
        self.assertEqual(validate_request(self.valid()), [])

    def test_optional_scheme_is_valid(self):
        request = self.valid()
        request["scheme"] = "HelloIOS"
        self.assertEqual(validate_request(request), [])

    def test_rejects_empty_scheme(self):
        request = self.valid()
        request["scheme"] = " "
        self.assertTrue(any("scheme" in e for e in validate_request(request)))

    def test_repository_root_project_path_is_valid(self):
        request = self.valid()
        request["project_path"] = "."
        self.assertEqual(validate_request(request), [])

    def test_rejects_dot_segments_inside_paths(self):
        request = self.valid()
        request["project_path"] = "./folder"
        self.assertTrue(validate_request(request))
        request["project_path"] = "folder/./project"
        self.assertTrue(validate_request(request))

    def test_rejects_missing_fields(self):
        self.assertTrue(any("Missing fields" in e for e in validate_request({"schema_version": "1.0"})))

    def test_rejects_unknown_fields(self):
        request = self.valid()
        request["extra"] = "bad"
        self.assertTrue(any("Unknown fields" in e for e in validate_request(request)))

    def test_rejects_unhashable_target_without_crashing(self):
        request = self.valid()
        request["target"] = ["simulator"]
        self.assertTrue(any("target" in e for e in validate_request(request)))

    def test_rejects_unsupported_target(self):
        request = self.valid()
        request["target"] = "ipa"
        self.assertTrue(any("target" in e for e in validate_request(request)))

    def test_rejects_parent_path(self):
        request = self.valid()
        request["project_path"] = "../outside"
        self.assertTrue(any(".." in e for e in validate_request(request)))

    def test_rejects_absolute_path(self):
        request = self.valid()
        request["project_path"] = "/tmp/project"
        self.assertTrue(any("relative" in e for e in validate_request(request)))

    def test_rejects_windows_path(self):
        request = self.valid()
        request["project_path"] = "C:\\project"
        self.assertTrue(any("relative" in e for e in validate_request(request)))

    def test_rejects_bad_request_id(self):
        request = self.valid()
        request["request_id"] = "bad request!"
        self.assertTrue(any("request_id" in e for e in validate_request(request)))


if __name__ == "__main__":
    unittest.main()
