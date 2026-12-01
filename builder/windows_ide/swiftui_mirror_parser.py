"""Pure parser for a conservative SwiftUI Mirror subset.

This module never evaluates Swift code. It reads static syntax into data-only nodes.
Unsupported/dynamic constructs are reported rather than executed.
"""
from dataclasses import dataclass, field
import json
import re
from typing import Any


@dataclass(frozen=True)
class PreviewDiagnostic:
    message: str
    severity: str = "warning"


@dataclass
class PreviewNode:
    kind: str
    text: str = ""
    children: list["PreviewNode"] = field(default_factory=list)
    modifiers: dict[str, Any] = field(default_factory=dict)
    source_start: int = -1
    source_end: int = -1


@dataclass
class PreviewParseResult:
    root: PreviewNode | None
    diagnostics: list[PreviewDiagnostic] = field(default_factory=list)


_TOKEN_RE = re.compile(
    r'(?P<space>\s+)|(?P<comment>//[^\n]*|/\*[\s\S]*?\*/)|'
    r'(?P<string>"(?:\\.|[^"\\])*")|(?P<identifier>[A-Za-z_][A-Za-z0-9_]*)|'
    r'(?P<number>\d+(?:\.\d+)?)|(?P<symbol>.)',
    re.MULTILINE,
)
SUPPORTED_CONTAINERS = {"VStack", "HStack", "ZStack", "LazyVStack", "LazyHStack", "ScrollView", "Form", "Group"}
SUPPORTED_LEAF = {"Text", "Button", "Spacer", "Image", "Color", "Rectangle", "RoundedRectangle", "Circle", "Capsule", "Ellipse", "Divider"}
SUPPORTED_MODIFIERS = {"padding", "frame", "background", "foregroundStyle",
                       "foregroundColor", "font", "fontWeight", "cornerRadius", "opacity", "multilineTextAlignment", "lineLimit", "fill", "stroke", "strokeBorder", "overlay", "clipShape"}


def _lex(source: str):
    tokens = []
    for match in _TOKEN_RE.finditer(source):
        kind = match.lastgroup
        if kind in ("space", "comment"):
            continue
        tokens.append((kind, match.group(), match.start(), match.end()))
    return tokens


def _unquote(token: str) -> str:
    try:
        return json.loads(token)
    except json.JSONDecodeError:
        return token[1:-1]

class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.diagnostics = []

    def peek(self, value=None):
        if self.i >= len(self.tokens):
            return None
        token = self.tokens[self.i]
        return token if value is None or token[1] == value else None

    def take(self, value=None):
        token = self.peek(value)
        if token is not None:
            self.i += 1
        return token

    def skip_group(self, opening, closing):
        if not self.take(opening):
            return []
        collected = []
        depth = 1
        while self.i < len(self.tokens) and depth:
            token = self.take()
            if token[1] == opening:
                depth += 1
            elif token[1] == closing:
                depth -= 1
            if depth:
                collected.append(token)
        if depth:
            self.diagnostics.append(PreviewDiagnostic(f"Unclosed {opening}{closing} group."))
        return collected

    def string_arg(self):
        if not self.take("("):
            return ""
        value = ""
        depth = 1
        while self.i < len(self.tokens) and depth:
            t = self.take()
            if t[1] == "(":
                depth += 1
            elif t[1] == ")":
                depth -= 1
            elif depth == 1 and t[0] == "string" and not value:
                value = _unquote(t[1])
        if depth:
            self.diagnostics.append(PreviewDiagnostic("Unclosed argument list."))
        return value

    def parse_button_arguments(self, tokens):
        button_text = ""
        label_node = None
        index = 0
        paren_depth = 0
        brace_depth = 0
        while index < len(tokens):
            token = tokens[index]
            if paren_depth == 0 and brace_depth == 0 and token[0] == "string" and not button_text:
                button_text = _unquote(token[1])
            if (paren_depth == 0 and brace_depth == 0 and token[1] == "label"
                    and index + 2 < len(tokens) and tokens[index + 1][1] == ":"
                    and tokens[index + 2][1] == "{"):
                depth = 1
                end = index + 3
                label_tokens = []
                while end < len(tokens) and depth:
                    current = tokens[end]
                    if current[1] == "{":
                        depth += 1
                    elif current[1] == "}":
                        depth -= 1
                    if depth:
                        label_tokens.append(current)
                    end += 1
                label_parser = _Parser(label_tokens)
                label_node = label_parser.parse_node()
                self.diagnostics.extend(label_parser.diagnostics)
                if not label_node:
                    self.diagnostics.append(PreviewDiagnostic("Button label argument has no supported static view."))
                index = end
                continue
            if token[1] == "(":
                paren_depth += 1
            elif token[1] == ")":
                paren_depth = max(0, paren_depth - 1)
            elif token[1] == "{":
                brace_depth += 1
            elif token[1] == "}":
                brace_depth = max(0, brace_depth - 1)
            index += 1
        return button_text, label_node

    def parse_static_label(self):
        if self.peek("label"):
            self.take("label")
            self.take(":")
        if not self.peek("{"):
            return None
        label_tokens = self.skip_group("{", "}")
        label_parser = _Parser(label_tokens)
        label_node = label_parser.parse_node()
        self.diagnostics.extend(label_parser.diagnostics)
        if not label_node:
            self.diagnostics.append(PreviewDiagnostic("Button label closure has no supported static view."))
            return None
        return label_node

    def parse_node(self):
        start_token = self.peek()
        if not start_token or start_token[0] != "identifier":
            return None
        name = self.take()[1]
        if name not in SUPPORTED_CONTAINERS | SUPPORTED_LEAF:
            self.diagnostics.append(PreviewDiagnostic(f"Unsupported SwiftUI node: {name}"))
            # Consume this unsupported expression's own argument/closure groups so
            # nested supported views are not accidentally rendered as its siblings.
            if self.peek("("):
                self.skip_group("(", ")")
            if self.peek("{"):
                self.skip_group("{", "}")
            return None
        text = ""
        children = []
        container_modifiers = {}
        has_button_arguments = False
        button_argument_label = None
        if name == "Color":
            if self.peek("("):
                args = self.skip_group("(", ")")
                container_modifiers["color"] = "Color(" + "".join(token[1] for token in args) + ")"
            elif self.peek("."):
                self.take(".")
                color_name = self.take()
                if color_name and color_name[0] == "identifier":
                    container_modifiers["color"] = "Color." + color_name[1]
                else:
                    self.diagnostics.append(PreviewDiagnostic("Color view requires a static color name."))
        elif self.peek("("):
            if name == "RoundedRectangle":
                args = self.skip_group("(", ")")
                raw_args = "".join(token[1] for token in args)
                radius = re.search(r"cornerRadius\s*:\s*(\d+(?:\.\d+)?)", raw_args)
                if radius:
                    container_modifiers["cornerRadius"] = radius.group(1)
            elif name in SUPPORTED_CONTAINERS:
                args = self.skip_group("(", ")")
                raw_args = "".join(token[1] for token in args)
                spacing = re.search(r"spacing\s*:\s*(\d+(?:\.\d+)?)", raw_args)
                if spacing:
                    container_modifiers["spacing"] = spacing.group(1)
                alignment = re.search(r"alignment\s*:\s*(\.[A-Za-z]+)", raw_args)
                if alignment:
                    container_modifiers["alignment"] = alignment.group(1)
                if name == "ScrollView":
                    axis = "horizontal" if "horizontal" in raw_args and "vertical" not in raw_args else "vertical"
                    container_modifiers["orientation"] = axis
            else:
                if name == "Button":
                    has_button_arguments = True
                    button_args = self.skip_group("(", ")")
                    text, button_argument_label = self.parse_button_arguments(button_args)
                elif name == "Image":
                    image_args = self.skip_group("(", ")")
                    system_name_index = next((i for i, token in enumerate(image_args) if token[1] == "systemName"), None)
                    symbol_literal = next((token[1] for token in image_args[system_name_index + 1:] if token[0] == "string"), None) if system_name_index is not None else None
                    image_literal = next((token[1] for token in image_args if token[0] == "string"), None)
                    if symbol_literal:
                        container_modifiers["imageSource"] = "systemSymbol"
                        container_modifiers["imageName"] = _unquote(symbol_literal)
                        text = container_modifiers["imageName"]
                    elif image_literal:
                        container_modifiers["imageSource"] = "asset"
                        container_modifiers["imageName"] = _unquote(image_literal)
                        text = container_modifiers["imageName"]
                    else:
                        self.diagnostics.append(PreviewDiagnostic("Image requires a static asset name or systemName; dynamic image is not rendered."))
                else:
                    text = self.string_arg()
        if name in SUPPORTED_CONTAINERS:
            if self.peek("{"):
                self.take("{")
                while self.i < len(self.tokens) and not self.peek("}"):
                    before = self.i
                    child = self.parse_node()
                    if child:
                        children.append(child)
                    if self.i == before:
                        skipped = self.take()
                        self.diagnostics.append(PreviewDiagnostic(
                            f"Skipped unsupported syntax near {skipped[1]!r}."
                            if skipped else "Unrecognized child syntax."
                        ))
                end = self.take("}")
                if not end:
                    self.diagnostics.append(PreviewDiagnostic(f"Unclosed {name} child block."))
            else:
                self.diagnostics.append(PreviewDiagnostic(f"{name} requires a child block."))
        elif name == "Button":
            # Actions are skipped; only static label syntax is parsed.
            if button_argument_label:
                children.append(button_argument_label)
                if not text:
                    text = button_argument_label.text or "Button"
            if text:
                if self.peek("{"):
                    self.skip_group("{", "}")
                if self.peek("label"):
                    label_node = self.parse_static_label()
                    if label_node:
                        children.append(label_node)
            elif has_button_arguments:
                label_node = self.parse_static_label()
                if label_node:
                    children.append(label_node)
                    text = label_node.text or "Button"
            else:
                if self.peek("{"):
                    self.skip_group("{", "}")
                if self.peek("label"):
                    label_node = self.parse_static_label()
                    if label_node:
                        children.append(label_node)
                        text = label_node.text or "Button"
        elif name == "Image":
            text = text or "Image"
        node = PreviewNode(name, text, children, modifiers=container_modifiers,
                           source_start=start_token[2],
                           source_end=self.tokens[max(0, self.i - 1)][3] if self.i else start_token[3])
        while self.peek("."):
            dot = self.take(".")
            modifier = self.take()
            if not modifier or modifier[0] != "identifier":
                self.diagnostics.append(PreviewDiagnostic("Malformed modifier chain."))
                break
            mod_name = modifier[1]
            if mod_name not in SUPPORTED_MODIFIERS:
                self.diagnostics.append(PreviewDiagnostic(f"Unsupported modifier: .{mod_name}"))
                if self.peek("("):
                    self.skip_group("(", ")")
                continue
            value = None
            raw = ""
            if self.peek("("):
                group = self.skip_group("(", ")")
                raw = "".join(t[1] for t in group)
                literal = next((t[1] for t in group if t[0] == "string"), None)
                if literal:
                    value = _unquote(literal)
                elif raw:
                    value = raw
                if mod_name == "frame" and raw:
                    alignment = re.search(r"alignment\s*:\s*(\.[A-Za-z]+)", raw)
                    if alignment:
                        node.modifiers["frameAlignment"] = alignment.group(1)
            if mod_name == "overlay":
                alignment = re.search(r"alignment\s*:\s*(\.[A-Za-z]+)", raw)
                if alignment:
                    node.modifiers["overlayAlignment"] = alignment.group(1)
                if self.peek("{"):
                    overlay_tokens = self.skip_group("{", "}")
                    overlay_parser = _Parser(overlay_tokens)
                    overlay_node = overlay_parser.parse_node()
                    self.diagnostics.extend(overlay_parser.diagnostics)
                    if overlay_node:
                        node.modifiers["overlayNode"] = overlay_node
                    else:
                        self.diagnostics.append(PreviewDiagnostic("Overlay closure has no supported static view."))
                else:
                    self.diagnostics.append(PreviewDiagnostic("Overlay requires a supported static closure; no overlay rendered."))
                node.source_end = self.tokens[max(0, self.i - 1)][3] if self.i else node.source_end
                continue
            if mod_name == "clipShape":
                node.modifiers["clipShape"] = raw or True
                shape_name = raw.split("(", 1)[0].strip()
                if shape_name not in {"Circle", "Capsule", "Rectangle", "Ellipse", "RoundedRectangle"}:
                    self.diagnostics.append(PreviewDiagnostic("clipShape supports only static basic shapes; unsupported shape is not applied."))
                else:
                    self.diagnostics.append(PreviewDiagnostic("clipShape is parsed, but Tk widgets cannot be pixel-clipped to non-rectangular shapes; only layout bounds are retained."))
                node.source_end = self.tokens[max(0, self.i - 1)][3] if self.i else node.source_end
                continue
            node.modifiers[mod_name] = value if value is not None else True
            node.source_end = self.tokens[max(0, self.i - 1)][3]
        return node


def parse_swiftui_preview(source: str) -> PreviewParseResult:
    """Parse the first static SwiftUI View expression found in source."""
    parser = _Parser(_lex(source))
    # Locate a body property, then begin parsing at its first recognized view token.
    body_index = next((i for i, token in enumerate(parser.tokens)
                       if token[1] == "body"), None)
    if body_index is None:
        return PreviewParseResult(None, [PreviewDiagnostic("No 'body' property found.")])
    parser.i = body_index + 1
    while parser.i < len(parser.tokens):
        token = parser.peek()
        if token and token[1] in SUPPORTED_CONTAINERS | SUPPORTED_LEAF:
            root = parser.parse_node()
            return PreviewParseResult(root, parser.diagnostics)
        parser.take()
    return PreviewParseResult(None, [PreviewDiagnostic("No supported view expression found.")])
