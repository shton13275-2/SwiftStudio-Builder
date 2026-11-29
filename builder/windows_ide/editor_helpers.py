"""Pure helpers for the SwiftStudio editor; safe to import without Tkinter."""
import re
from pathlib import Path


SWIFT_PATTERNS = {
    "keyword": re.compile(r"\b(?:import|struct|class|enum|protocol|extension|func|var|let|return|if|else|switch|case|for|while|in|guard|private|public|static|async|await|throws|try|catch|defer|init|self|some|any|where)\b"),
    "type": re.compile(r"\b(?:String|Int|Double|Float|Bool|Array|Dictionary|Set|Optional|View|App|Scene|Color|Text|Image|Button|VStack|HStack|ZStack|List|NavigationStack|WindowGroup)\b"),
    "number": re.compile(r"\b\d+(?:\.\d+)?\b"),
    "string": re.compile(r'"(?:\\.|[^"\\])*"'),
    "comment": re.compile(r"//[^\n]*"),
}


def line_number_text(content: str) -> str:
    """Return a numbered line list for a text buffer."""
    count = max(1, content.count("\n") + 1)
    return "\n".join(str(i) for i in range(1, count + 1))


def find_swift_tokens(content: str):
    """Return token ranges for simple syntax highlighting; not a Swift parser."""
    matches = []
    for tag, pattern in SWIFT_PATTERNS.items():
        for match in pattern.finditer(content):
            matches.append((tag, match.start(), match.end()))
    return sorted(matches, key=lambda item: item[1])


TREE_IGNORED_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", "__pycache__", ".swiftpm",
    "build", "dist", "deriveddata", "node_modules", "pods", "carthage",
    ".venv", "venv",
}


def project_tree_entries(root_path):
    """List visible project files parent-first, pruning generated folders and symlinks."""
    import os

    root = Path(root_path)
    if not root.is_dir():
        raise ValueError("Project root must be an existing directory.")
    entries = []
    for current, dirs, files in os.walk(root, followlinks=False):
        current_path = Path(current)
        relative_current = current_path.relative_to(root)
        dirs[:] = sorted(
            name for name in dirs
            if not (current_path / name).is_symlink()
            and (name in {".xcodeproj", ".xcworkspace"} or not name.startswith("."))
            and name.lower() not in TREE_IGNORED_DIRS
        )
        for name in dirs:
            item = current_path / name
            relative = relative_current / name
            entries.append((relative.as_posix(), name, item, True))
        for name in sorted(files, key=str.lower):
            item = current_path / name
            if item.is_symlink() or (name.startswith(".") and name != ".gitignore"):
                continue
            relative = relative_current / name
            entries.append((relative.as_posix(), name, item, False))
    return sorted(
        entries,
        key=lambda entry: (
            len(Path(entry[0]).parts),
            str(Path(entry[0]).parent).lower(),
            not entry[3],
            entry[1].lower(),
        ),
    )
