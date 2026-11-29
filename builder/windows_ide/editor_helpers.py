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


def project_tree_entries(root_path):
    """List visible files and directories as relative paths, parent-first."""
    root = Path(root_path)
    if not root.is_dir():
        raise ValueError("Project root must be an existing directory.")
    entries = []
    for item in root.rglob("*"):
        relative = item.relative_to(root)
        hidden_parts = [
            part for index, part in enumerate(relative.parts)
            if part.startswith(".")
            and part not in {".xcodeproj", ".xcworkspace"}
            and not (part == ".gitignore" and index == len(relative.parts) - 1)
        ]
        if hidden_parts or item.is_symlink():
            continue
        entries.append((relative.as_posix(), item.name, item, item.is_dir()))
    return sorted(entries, key=lambda entry: (len(Path(entry[0]).parts), str(Path(entry[0]).parent).lower(), not entry[3], entry[1].lower()))
