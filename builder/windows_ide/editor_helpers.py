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
        allow_workflows_dir = relative_current == Path(".") and ".github" in dirs
        allow_workflows_child = relative_current == Path(".github")
        dirs[:] = sorted(
            name for name in dirs
            if not (current_path / name).is_symlink()
            and name.lower() not in TREE_IGNORED_DIRS
            and (
                not name.startswith(".")
                or (allow_workflows_dir and name == ".github")
                or (allow_workflows_child and name == "workflows")
            )
        )
        if relative_current == Path(".github") / "workflows":
            dirs[:] = []
        for name in dirs:
            item = current_path / name
            relative = relative_current / name
            entries.append((relative.as_posix(), name, item, True))
        for name in sorted(files, key=str.lower):
            item = current_path / name
            if item.is_symlink() or (name.startswith(".") and name != ".gitignore"):
                continue
            if relative_current == Path(".github") and name != "workflows":
                continue
            if relative_current == Path(".github") / "workflows" and Path(name).suffix.lower() not in {".yml", ".yaml"}:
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


def completion_popup_position(anchor_x, anchor_y, anchor_height, popup_width, popup_height, screen_width, screen_height, margin=8):
    """Place completion popup below the caret when possible, otherwise above; clamp to screen."""
    margin = max(0, int(margin))
    sw, sh = max(1, int(screen_width)), max(1, int(screen_height))
    pw, ph = max(1, int(popup_width)), max(1, int(popup_height))
    x = max(margin, min(int(anchor_x), sw - pw - margin))
    below = int(anchor_y) + max(0, int(anchor_height)) + ph + margin <= sh
    y = int(anchor_y) + max(0, int(anchor_height)) if below else int(anchor_y) - ph
    y = max(margin, min(y, sh - ph - margin))
    return x, y
