"""Safe project-file selection for explicit SwiftStudio GitHub submissions.

This module only selects and reads files. It does not upload or commit anything.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import re

ALLOWED_TEXT_SUFFIXES = {
    ".swift", ".plist", ".pbxproj", ".xcworkspacedata", ".xcscheme",
    ".xml", ".json", ".yaml", ".yml", ".md", ".txt", ".xcconfig",
    ".strings", ".stringsdict", ".entitlements", ".storyboard", ".xib",
    ".metal", ".h", ".m", ".mm", ".c", ".cc", ".cpp", ".hpp",
    ".sh", ".py", ".toml", ".gitignore", ".svg",
}
ALLOWED_BINARY_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".heic", ".tif", ".tiff",
    ".pdf", ".ico", ".icns", ".mp3", ".wav", ".m4a", ".mp4", ".mov",
    ".ttf", ".otf",
}
IGNORED_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", "__pycache__",
    "build", "dist", "DerivedData", ".swiftpm", "node_modules",
    "Pods", "Carthage", ".venv", "venv",
}
IGNORED_DIRS_LOWER = {name.lower() for name in IGNORED_DIRS}
IGNORED_NAMES = {
    ".ds_store", "thumbs.db", "desktop.ini", ".env", ".env.local",
    ".env.development", ".env.production", ".env.test",
}
REVIEW_NAME_PATTERNS = (
    re.compile(r"(secret|credential|token|password|passwd|private.?key)", re.I),
)
HIGH_RISK_NAMES = {
    "credentials.json", "credentials.yaml", "credentials.yml", "id_rsa",
    "id_ed25519", "id_ecdsa", "authorized_keys",
}
MAX_FILE_BYTES = 1_000_000
MAX_TOTAL_BYTES = 10_000_000
MAX_FILES = 1000


@dataclass(frozen=True)
class SubmissionFile:
    relative_path: str
    content: str | bytes
    size_bytes: int
    review_warning: str = ""
    is_binary: bool = False


def _is_ignored(relative: Path) -> bool:
    parts = relative.parts
    is_workflow_file = (
        len(parts) >= 3
        and parts[0] == ".github"
        and parts[1] == "workflows"
        and relative.suffix.lower() in {".yml", ".yaml"}
        and not any(part.startswith(".") for part in parts[2:])
    )
    if any(part.startswith(".") and not (part == ".gitignore" and index == len(parts) - 1)
           for index, part in enumerate(parts)) and not is_workflow_file:
        return True
    if any(part.lower() in IGNORED_DIRS_LOWER for part in parts[:-1]):
        return True
    name = relative.name.lower()
    if name in IGNORED_NAMES:
        return True
    if name in HIGH_RISK_NAMES:
        return True
    suffix = relative.suffix.lower()
    if suffix not in ALLOWED_TEXT_SUFFIXES and suffix not in ALLOWED_BINARY_SUFFIXES and name != ".gitignore":
        return True
    return False


def collect_submission_files(
    project_root: str | Path,
    *,
    max_file_bytes: int = MAX_FILE_BYTES,
    max_total_bytes: int = MAX_TOTAL_BYTES,
    max_files: int = MAX_FILES,
) -> list[SubmissionFile]:
    """Collect safe, UTF-8 text files in stable order and prune excluded directories.

    Hidden files/directories (except safe workflow definitions and root .gitignore),
    known generated folders, known high-risk credential files, binary/non-whitelisted
    files, symlinks and oversized files are skipped. Suspicious filename matches are
    included with a review warning rather than silently excluded.
    Files that exceed the remaining total-byte budget are skipped without stopping
    collection, so later smaller eligible files can still be included.
    """
    root = Path(project_root).resolve()
    if not root.is_dir():
        raise ValueError("Project root must be an existing directory.")
    if min(max_file_bytes, max_total_bytes, max_files) < 0:
        raise ValueError("Submission limits must be non-negative.")

    selected: list[SubmissionFile] = []
    total = 0
    for current, dirs, names in os.walk(root, followlinks=False):
        current_path = Path(current)
        relative_dir = current_path.relative_to(root)
        dirs[:] = sorted(
            name for name in dirs
            if not (current_path / name).is_symlink()
            and (not name.startswith(".") or (relative_dir == Path(".") and name == ".github"))
            and name.lower() not in IGNORED_DIRS_LOWER
        )
        for name in sorted(names, key=str.casefold):
            candidate = current_path / name
            relative = relative_dir / name
            if _is_ignored(relative) or candidate.is_symlink() or not candidate.is_file():
                continue
            try:
                size = candidate.stat().st_size
            except OSError:
                continue
            if size > max_file_bytes:
                continue
            suffix = relative.suffix.lower()
            is_binary = suffix in ALLOWED_BINARY_SUFFIXES
            try:
                raw = candidate.read_bytes()
                content = raw if is_binary else raw.decode("utf-8")
            except (OSError, UnicodeError):
                continue
            if not is_binary and "\x00" in content:
                continue
            if len(selected) >= max_files:
                return selected
            if total + size > max_total_bytes:
                continue
            warning_parts = []
            if relative.parts[:2] == (".github", "workflows") and suffix in {".yml", ".yaml"}:
                warning_parts.append("Workflow configuration: review carefully; it controls GitHub Actions execution.")
            if any(pattern.search(name) for pattern in REVIEW_NAME_PATTERNS):
                warning_parts.append("Review filename: it may indicate sensitive content.")
            warning = " ".join(warning_parts)
            selected.append(SubmissionFile(relative.as_posix(), content, size, warning, is_binary))
            total += size
    return selected
