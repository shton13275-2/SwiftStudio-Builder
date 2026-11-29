import unittest
from pathlib import Path


class CloudBuildWorkflowTemplateTests(unittest.TestCase):
    def template(self):
        root = Path(__file__).resolve().parents[2]
        return (root / "templates" / "swiftstudio-cloud-build.yml").read_text(encoding="utf-8")

    def test_template_calls_reusable_builder(self):
        content = self.template()
        self.assertIn("shton13275-2/SwiftStudio-Builder/.github/workflows/builder-integration.yml@main", content)
        self.assertIn("target: ${{ inputs.target }}", content)
        self.assertIn("default: device_ipa", content)
        self.assertIn("device_ipa", content)

    def test_template_exposes_request_path_and_scheme_inputs(self):
        content = self.template()
        self.assertIn("request_id:", content)
        self.assertIn("project_path:", content)
        self.assertIn("scheme:", content)
        self.assertIn("default: .", content)


if __name__ == "__main__":
    unittest.main()
