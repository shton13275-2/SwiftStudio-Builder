"""Safe project-file selection for explicit SwiftStudio GitHub submissions.

This module only selects and reads files. It does not upload or commit anything.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

ALLOWED_TEXT_SUFFIXES = {
    ".swift", ".plist", ".pbxproj", ".xcworkspacedata", ".xcscheme",
    ".xml", ".json", ".yaml", ".yml", ".md", ".txt", ".xcconfig",
    ".strings", ".stringsdict", ".entitlements", ".storyboard", ".xib",
    ".metal", ".h", ".m", ".mm", ".c", ".cc", ".cpp", ".hpp",
    ".sh", ".py", ".toml", ".gitignore",
}
IGNORED_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", "__pycache__",
    "build", "dist", "DerivedData", ".swiftpm", "node_modules",
    "Pods", "Carthage", ".venv", "venv",
}
IGNORED_NAMES = {
    ".ds_store", "thumbs.db", "desktop.ini", ".env", ".env.local",
    ".env.development", ".env.production", ".env.test",
}
SECRET_NAME_PATTERNS = (
    re.compile(r"(secret|credential|token|password|passwd|private.?key)", re.I),
)
MAX_FILE_BYTES = 1_000_000
MAX_TOTAL_BYTES = 10_000_000
MAX_FILES = 1000


@dataclass(frozen=True)
class SubmissionFile:
    relative_path: str
    content: str
    size_bytes: int


def _is_ignored(relative: Path) -> bool:
    parts = relative.parts
    hidden_parts = [
        part for index, part in enumerate(parts)
        if part.startswith(".")
        and part not in {".xcodeproj", ".xcworkspace"}
        and not (part == ".gitignore" and index == len(parts) - 1)
    ]
    if hidden_parts:
        return True
    if any(part.lower() in {name.lower() for name in IGNORED_DIRS} for part in parts[:-1]):
        return True
    name = relative.name.lower()
    if name in IGNORED_NAMES:
        return True
    if any(pattern.search(relative.name) for pattern in SECRET_NAME_PATTERNS):
        return True
    if relative.suffix.lower() not in ALLOWED_TEXT_SUFFIXES and name != ".gitignore":
        return True
    return False


def collect_submission_files(project_root: str | Path, *, max_file_bytes: int = MAX_FILE_BYTES,
                            max_total_bytes: int = MAX_TOTAL_BYTES, max_files: int = MAX_FILES) -> list[SubmissionFile]:
    """Collect safe, UTF-8 text project files in stable order.

    Hidden files/directories, known generated folders, likely-secret names,
    binary/non-whitelisted files, symlinks and oversized files are skipped.
    """
    root = Path(project_root).resolve()
    if not root.is_dir():
        raise ValueError("Project root must be an existing directory.")

    selected: list[SubmissionFile] = []
    total = 0
    for candidate in sorted(root.rglob("*"), key=lambda p: p.as_posix().casefold()):
        try:
            relative = candidate.relative_to(root)
        except ValueError:
            continue
        if _is_ignored(relative) or candidate.is_symlink() or not candidate.is_file():
            continue
        try:
            size = candidate.stat().st_size
        except OSError:
            continue
        if size > max_file_bytes:
            continue
        try:
            content = candidate.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        # Guard against text files with embedded NULs (commonly binary data).
        if "\x00" in content:
            continue
        if len(selected) >= max_files or total + size > max_total_bytes:
            break
        selected.append(SubmissionFile(relative.as_posix(), content, size))
        total += size
    return selected
