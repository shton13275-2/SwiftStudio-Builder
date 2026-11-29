import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from builder.windows_ide.artifact_inspection import inspect_artifact_zip


class ArtifactInspectionTests(unittest.TestCase):
    def _create_artifact(self, root: Path, *, mismatch=False):
        payload = b"unsigned IPA test bytes"
        digest = hashlib.sha256(payload).hexdigest()
        manifest = {
            "artifact": "DemoApp.ipa",
            "sha256": ("0" * 64 if mismatch else digest),
            "artifact_size_bytes": len(payload),
            "bundle_identifier": "org.example.demo",
            "build_target": "iOS Device",
            "code_signing": "disabled",
            "installable_on_physical_devices": False,
        }
        archive_path = root / "artifact.zip"
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("run-output/DemoApp.ipa", payload)
            archive.writestr("run-output/DemoApp.ipa.manifest.json", json.dumps(manifest))
        return archive_path

    def test_reads_manifest_and_verifies_embedded_artifact_hash_and_size(self):
        with tempfile.TemporaryDirectory() as temp:
            archive_path = self._create_artifact(Path(temp))
            result = inspect_artifact_zip(archive_path)
            self.assertEqual(len(result["metadata"]), 1)
            metadata = result["metadata"][0]
            self.assertEqual(metadata["bundle_identifier"], "org.example.demo")
            self.assertEqual(metadata["build_target"], "iOS Device")
            self.assertTrue(metadata["checksum_verified"])
            self.assertEqual(metadata["artifact_size_bytes"], len(b"unsigned IPA test bytes"))
            self.assertEqual(result["warnings"], [])

    def test_reports_manifest_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            result = inspect_artifact_zip(self._create_artifact(Path(temp), mismatch=True))
            self.assertFalse(result["metadata"][0]["checksum_verified"])
            self.assertTrue(result["warnings"])

    def test_rejects_unsafe_archive_member_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "unsafe.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("../outside.txt", "bad")
            result = inspect_artifact_zip(path)
            self.assertEqual(result["metadata"], [])
            self.assertIn("unsafe member paths", result["warnings"][0])

    def test_rejects_windows_drive_and_colon_paths_in_zip_members(self):
        for unsafe_name in ("C:/outside.txt", "folder/file:stream.txt"):
            with tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "unsafe-path.zip"
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr(unsafe_name, "unsafe")
                result = inspect_artifact_zip(path)
                self.assertEqual(result["metadata"], [])
                self.assertIn("unsafe member paths", result["warnings"][0])

    def test_duplicate_artifact_basenames_are_not_verified_ambiguously(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            payload = b"expected bytes"
            digest = hashlib.sha256(payload).hexdigest()
            manifest = {
                "artifact": "DemoApp.ipa",
                "sha256": digest,
                "artifact_size_bytes": len(payload),
            }
            archive_path = root / "duplicate.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("one/DemoApp.ipa", payload)
                archive.writestr("two/DemoApp.ipa", b"different bytes")
                archive.writestr("one/DemoApp.ipa.manifest.json", json.dumps(manifest))
            result = inspect_artifact_zip(archive_path)
            self.assertIsNone(result["metadata"][0]["checksum_verified"])
            self.assertTrue(any("ambiguous" in warning.lower() for warning in result["warnings"]))

    def test_no_manifest_returns_clear_warning(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "plain.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("readme.txt", "no metadata")
            result = inspect_artifact_zip(path)
            self.assertEqual(result["metadata"], [])
            self.assertIn("No manifest", result["warnings"][0])


if __name__ == "__main__":
    unittest.main()
