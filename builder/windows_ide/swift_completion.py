"""Local Swift completion candidates and Swift toolchain discovery.

The local candidate provider is intentionally lightweight. It is a fallback and does
not claim to perform type-aware Swift or SwiftUI analysis.
"""
from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import re


@dataclass(frozen=True)
class CompletionItem:
    label: str
    insert_text: str
    kind: str = "keyword"
    detail: str = ""
    snippet_placeholders: tuple = ()
    snippet_final_cursor: int | None = None


_GENERAL_ITEMS = (
    ("import", "import", "keyword"), ("struct", "struct", "keyword"),
    ("class", "class", "keyword"), ("enum", "enum", "keyword"),
    ("protocol", "protocol", "keyword"), ("extension", "extension", "keyword"),
    ("func", "func", "keyword"), ("var", "var", "keyword"), ("let", "let", "keyword"),
    ("return", "return", "keyword"), ("if", "if", "keyword"), ("else", "else", "keyword"),
    ("switch", "switch", "keyword"), ("case", "case", "keyword"),
    ("for", "for", "keyword"), ("while", "while", "keyword"),
    ("guard", "guard", "keyword"), ("private", "private", "keyword"),
    ("public", "public", "keyword"), ("static", "static", "keyword"),
    ("async", "async", "keyword"), ("await", "await", "keyword"),
    ("throws", "throws", "keyword"), ("try", "try", "keyword"),
    ("catch", "catch", "keyword"), ("init", "init", "keyword"),
    ("self", "self", "keyword"), ("some", "some", "keyword"),
    ("any", "any", "keyword"), ("String", "String", "type"),
    ("Int", "Int", "type"), ("Double", "Double", "type"),
    ("Bool", "Bool", "type"), ("Array", "Array", "type"),
    ("Dictionary", "Dictionary", "type"), ("Set", "Set", "type"),
    ("Optional", "Optional", "type"), ("View", "View", "type"),
    ("App", "App", "type"), ("Scene", "Scene", "type"),
    ("Color", "Color", "swiftui"), ("Text", "Text", "swiftui"),
    ("Image", "Image", "swiftui"), ("Button", "Button", "swiftui"),
    ("VStack", "VStack", "swiftui"), ("HStack", "HStack", "swiftui"),
    ("ZStack", "ZStack", "swiftui"), ("List", "List", "swiftui"),
    ("NavigationStack", "NavigationStack", "swiftui"),
    ("ScrollView", "ScrollView", "swiftui"), ("Spacer", "Spacer", "swiftui"),
    ("Label", "Label", "swiftui"), ("Form", "Form", "swiftui"),
    ("TextField", "TextField", "swiftui"), ("Toggle", "Toggle", "swiftui"),
    ("Slider", "Slider", "swiftui"), ("ProgressView", "ProgressView", "swiftui"),
    ("sheet", "sheet", "swiftui"), ("alert", "alert", "swiftui"),
    ("padding", "padding", "swiftui"), ("frame", "frame", "swiftui"),
    ("foregroundStyle", "foregroundStyle", "swiftui"),
    ("background", "background", "swiftui"), ("font", "font", "swiftui"),
    ("onTapGesture", "onTapGesture", "swiftui"), ("task", "task", "swiftui"),
)
_ATTRIBUTE_ITEMS = (
    ("@State", "@State", "swiftui"),
    ("@Binding", "@Binding", "swiftui"),
    ("@StateObject", "@StateObject", "swiftui"),
    ("@ObservedObject", "@ObservedObject", "swiftui"),
    ("@Environment", "@Environment", "swiftui"),
    ("@EnvironmentObject", "@EnvironmentObject", "swiftui"),
    ("@FocusState", "@FocusState", "swiftui"),
    ("@AppStorage", "@AppStorage", "swiftui"),
    ("@SceneStorage", "@SceneStorage", "swiftui"),
    ("@Published", "@Published", "swiftui"),
    ("@ViewBuilder", "@ViewBuilder", "swiftui"),
    ("@MainActor", "@MainActor", "attribute"),
)


_MEMBER_ITEMS = (
    ("self", "self", "keyword"), ("description", "description", "member"),
    ("count", "count", "member"), ("isEmpty", "isEmpty", "member"),
    ("first", "first", "member"), ("last", "last", "member"),
    ("map", "map", "member"), ("filter", "filter", "member"),
    ("sorted", "sorted", "member"), ("contains", "contains", "member"),
    ("append", "append", "member"), ("remove", "remove", "member"),
    ("lowercased", "lowercased", "member"), ("uppercased", "uppercased", "member"),
    ("trimmingCharacters", "trimmingCharacters", "member"),
    ("opacity()", "opacity()", "swiftui"), ("scaleEffect()", "scaleEffect()", "swiftui"),
    ("offset()", "offset()", "swiftui"), ("rotationEffect()", "rotationEffect()", "swiftui"),
    ("animation()", "animation()", "swiftui"), ("transition()", "transition()", "swiftui"),
    ("navigationTitle()", "navigationTitle()", "swiftui"),
    ("toolbar()", "toolbar()", "swiftui"), ("disabled()", "disabled()", "swiftui"),
    ("accessibilityLabel()", "accessibilityLabel()", "swiftui"),
    ("padding()", "padding()", "swiftui"), ("frame()", "frame()", "swiftui"),
    ("foregroundStyle()", "foregroundStyle()", "swiftui"),
    ("foregroundColor()", "foregroundColor()", "swiftui"),
    ("background()", "background()", "swiftui"), ("font()", "font()", "swiftui"),
    ("fontWeight()", "fontWeight()", "swiftui"),
    ("multilineTextAlignment()", "multilineTextAlignment()", "swiftui"),
    ("lineLimit()", "lineLimit()", "swiftui"),
    ("cornerRadius()", "cornerRadius()", "swiftui"), ("clipShape()", "clipShape()", "swiftui"),
    ("border()", "border()", "swiftui"), ("shadow()", "shadow()", "swiftui"),
    ("overlay()", "overlay()", "swiftui"), ("onTapGesture()", "onTapGesture()", "swiftui"),
    ("onAppear()", "onAppear()", "swiftui"), ("onDisappear()", "onDisappear()", "swiftui"),
    ("task()", "task()", "swiftui"), ("sheet()", "sheet()", "swiftui"),
    ("alert()", "alert()", "swiftui"), ("safeAreaPadding()", "safeAreaPadding()", "swiftui"),
    ("scrollContentBackground()", "scrollContentBackground()", "swiftui"),
    ("listStyle()", "listStyle()", "swiftui"),
)


def completion_candidates(prefix: str, member_context: bool = False, limit: int = 30):
    """Return prefix-filtered fallback candidates; no type-aware inference."""
    prefix = (prefix or "").strip()
    source = _ATTRIBUTE_ITEMS if prefix.startswith("@") else _MEMBER_ITEMS if member_context else _GENERAL_ITEMS
    normalized = prefix.casefold()
    results = []
    seen = set()
    for label, insert, kind in source:
        if normalized and not label.casefold().startswith(normalized):
            continue
        if label in seen:
            continue
        seen.add(label)
        results.append(CompletionItem(label, insert, kind))
    return results[:max(0, int(limit))]


def detect_sourcekit_lsp(explicit_path: str | None = None):
    """Find sourcekit-lsp executable using explicit path, PATH, then common installs."""
    candidates = []
    if explicit_path:
        candidates.append(explicit_path)
    for command in ("sourcekit-lsp", "sourcekit-lsp.exe"):
        found = shutil.which(command)
        if found:
            candidates.append(found)

    roots = []
    for env_name in ("SWIFT_HOME", "SWIFT_TOOLCHAIN_PATH"):
        value = os.environ.get(env_name)
        if value:
            roots.append(Path(value))
    roots.extend((
        Path(os.environ.get("ProgramFiles", r"C:\\Program Files")) / "Swift",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Swift",
    ))
    for root in roots:
        candidates.extend((root / "bin" / "sourcekit-lsp.exe", root / "bin" / "sourcekit-lsp"))
        # Swift's Windows installer may place IDE tools in versioned toolchain
        # directories instead of a flat Swift\\bin directory.
        toolchains = root / "Toolchains"
        if toolchains.is_dir():
            try:
                for toolchain in toolchains.iterdir():
                    if not toolchain.is_dir():
                        continue
                    for bin_dir in (
                        toolchain / "usr" / "bin",
                        toolchain / "bin",
                    ):
                        candidates.extend((
                            bin_dir / "sourcekit-lsp.exe",
                            bin_dir / "sourcekit-lsp",
                        ))
            except OSError:
                pass

    for item in candidates:
        try:
            path = Path(item).expanduser()
            if path.is_file():
                return str(path.resolve())
        except (OSError, ValueError):
            continue
    return None


def parse_lsp_snippet(snippet: str):
    """Expand snippet text and return placeholder ranges plus final cursor offset."""
    source = str(snippet or "")
    placeholders = []
    final_cursor = None

    def parse(value):
        nonlocal final_cursor
        result = []
        i = 0
        while i < len(value):
            ch = value[i]
            if ch == "\\" and i + 1 < len(value) and value[i + 1] in "$}":
                result.append(value[i + 1]); i += 2; continue
            if ch != "$":
                result.append(ch); i += 1; continue
            if i + 1 < len(value) and value[i + 1].isdigit():
                j = i + 1
                while j < len(value) and value[j].isdigit(): j += 1
                index = int(value[i + 1:j])
                if index == 0: final_cursor = len("".join(result))
                i = j; continue
            if i + 1 >= len(value) or value[i + 1] != "{":
                result.append("$"); i += 1; continue
            depth = 1; j = i + 2
            while j < len(value) and depth:
                if value[j] == "\\" and j + 1 < len(value):
                    j += 2; continue
                if value[j] == "{": depth += 1
                elif value[j] == "}": depth -= 1
                j += 1
            if depth:
                result.append(value[i:]); break
            body = value[i + 2:j - 1]
            colon = body.find(":"); pipe = body.find("|")
            if colon >= 0:
                try: index = int(body[:colon])
                except ValueError: index = None
                content = parse(body[colon + 1:])
            elif pipe >= 0 and body.endswith("|"):
                try: index = int(body[:pipe])
                except ValueError: index = None
                choices = body[pipe + 1:-1].split(",")
                content = choices[0].replace("\\|", "|") if choices else ""
            else:
                try: index = int(body)
                except ValueError: index = None
                content = ""
            start = len("".join(result))
            result.append(content)
            end = start + len(content)
            if index == 0: final_cursor = start
            elif index is not None and content: placeholders.append((index, start, end))
            i = j
        return "".join(result)

    expanded = parse(source)
    placeholders.sort(key=lambda entry: (entry[0], entry[1]))
    return expanded, placeholders, final_cursor


def expand_lsp_snippet(snippet: str) -> str:
    """Expand snippet placeholders to plain text for non-interactive consumers."""
    return parse_lsp_snippet(snippet)[0]


def completion_prefix(text_before_cursor: str):
    """Return the current identifier prefix, or empty if cursor isn't after one."""
    match = re.search(r"@[A-Za-z_][A-Za-z0-9_]*$|@$", text_before_cursor)
    if match:
        return match.group(0)
    match = re.search(r"[A-Za-z_][A-Za-z0-9_]*$", text_before_cursor)
    return match.group(0) if match else ""

def completion_suffix(text_after_cursor: str):
    """Return the remainder of the identifier under the cursor, if any."""
    match = re.match(r"[A-Za-z_][A-Za-z0-9_]*", text_after_cursor or "")
    return match.group(0) if match else ""
