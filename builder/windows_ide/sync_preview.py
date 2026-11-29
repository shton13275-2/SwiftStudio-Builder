"""Pure helpers for previewing a conservative local-to-remote source sync."""
from __future__ import annotations

import hashlib
import re
from pathlib import PurePosixPath

SAFE_SYNC_SUFFIXES = {
    ".swift", ".plist", ".pbxproj", ".xcworkspacedata", ".xcscheme",
    ".xml", ".json", ".yaml", ".yml", ".md", ".txt", ".xcconfig",
    ".strings", ".stringsdict", ".entitlements", ".storyboard", ".xib",
    ".metal", ".h", ".m", ".mm", ".c", ".cc", ".cpp", ".hpp",
    ".sh", ".py", ".toml", ".gitignore", ".svg", ".png", ".jpg", ".jpeg",
    ".gif", ".webp", ".heic", ".tif", ".tiff", ".pdf", ".ico", ".icns",
    ".mp3", ".wav", ".m4a", ".mp4", ".mov", ".ttf", ".otf",
}
PROTECTED_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", "__pycache__", "build",
    "dist", "deriveddata", ".swiftpm", "node_modules", "pods", "carthage",
    ".venv", "venv",
}
PROTECTED_NAMES = {
    ".env", ".env.local", ".env.development", ".env.production", ".env.test",
    ".ds_store", "thumbs.db", "desktop.ini", "credentials.json",
    "credentials.yaml", "credentials.yml", "id_rsa", "id_ed25519",
    "id_ecdsa", "authorized_keys",
}
SECRET_NAME = re.compile(r"(secret|credential|token|password|passwd|private.?key)", re.I)


def _is_deletion_candidate(path: str) -> bool:
    pure = PurePosixPath(path)
    if not path or path.startswith("/") or any(part in {"", ".", ".."} for part in path.split("/")):
        return False
    if any(part.startswith(".") for part in pure.parts):
        return False
    if any(part.lower() in PROTECTED_DIRS for part in pure.parts[:-1]):
        return False
    name = pure.name.lower()
    if name in PROTECTED_NAMES or SECRET_NAME.search(name):
        return False
    return pure.suffix.lower() in SAFE_SYNC_SUFFIXES


def _git_blob_sha(content: str | bytes) -> str:
    raw = content.encode("utf-8") if isinstance(content, str) else content
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\\0" + raw).hexdigest()


def build_sync_preview(local_files: dict[str, str | bytes], remote_files: dict[str, str], local_existing_paths: set[str] | None = None) -> dict[str, list[str]]:
    """Calculate changes without making any network or repository modifications.

    Deletion candidates are restricted to supported source/assets. Existing local
    files omitted by submission filtering are protected by local_existing_paths.
    """
    if not isinstance(local_files, dict) or not isinstance(remote_files, dict):
        raise TypeError("local_files and remote_files must be dictionaries.")
    local_paths = set(local_files)
    existing_paths = local_existing_paths if local_existing_paths is not None else local_paths
    additions = sorted(path for path in local_paths if path not in remote_files)
    updates = sorted(path for path in local_paths if path in remote_files and _git_blob_sha(local_files[path]) != remote_files[path])
    deletions = sorted(
        path for path in remote_files
        if path not in existing_paths and _is_deletion_candidate(path)
    )
    return {"additions": additions, "updates": updates, "deletions": deletions}
