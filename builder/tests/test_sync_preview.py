import hashlib
import unittest

from builder.windows_ide.sync_preview import build_sync_preview


def blob_sha(content):
    raw = content.encode("utf-8") if isinstance(content, str) else content
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


class SyncPreviewTests(unittest.TestCase):
    def test_detects_additions_updates_and_conservative_deletions(self):
        local = {"App.swift": "new content", "Keep.swift": "same", "Changed.swift": "new"}
        remote = {
            "App.swift": blob_sha("old"),
            "Keep.swift": blob_sha("same"),
            "Changed.swift": blob_sha("old"),
            "Removed.swift": blob_sha("removed"),
            "Assets/Old.png": blob_sha(b"old image"),
            "credentials.json": blob_sha("sensitive"),
            ".github/workflows/build.yml": blob_sha("workflow"),
            "build/generated.swift": blob_sha("generated"),
            "notes.unknown": blob_sha("unknown"),
        }
        existing = {"App.swift", "Keep.swift", "Changed.swift", "Assets/filtered.png"}
        preview = build_sync_preview(local, remote, existing)
        self.assertEqual(preview["additions"], [])
        self.assertEqual(preview["updates"], ["App.swift", "Changed.swift"])
        self.assertEqual(preview["deletions"], ["Assets/Old.png", "Removed.swift"])

    def test_new_binary_asset_is_detected_and_excluded_local_files_protected(self):
        local = {"Assets/new.png": b"png"}
        remote = {"Assets/old.png": blob_sha(b"old")}
        preview = build_sync_preview(local, remote, {"Assets/new.png", "Assets/filtered.png"})
        self.assertEqual(preview, {"additions": ["Assets/new.png"], "updates": [], "deletions": ["Assets/old.png"]})

    def test_rejects_non_dictionary_inputs(self):
        with self.assertRaises(TypeError):
            build_sync_preview([], {})
        with self.assertRaises(TypeError):
            build_sync_preview({}, [])


if __name__ == "__main__":
    unittest.main()
