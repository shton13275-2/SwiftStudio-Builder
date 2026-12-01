"""Pure color/layout helpers used by the SwiftUI Mirror renderer."""
import re
import math
import textwrap
_BASIC_COLORS = {
    "red": "#D94B4B", "blue": "#3977D5", "green": "#45A36A",
    "orange": "#D98A34", "purple": "#8A62C2", "pink": "#D46A9A",
    "yellow": "#D6B53C", "black": "#111111", "white": "#FFFFFF",
    "gray": "#808080", "grey": "#808080", "clear": "",
}


DEVICE_PRESETS = {
    "Generic iPhone (390 × 844)": {"width": 390, "height": 844, "safe_top": 0, "safe_bottom": 0, "dynamic_island": False},
    "iPhone 16 (393 × 852)": {"width": 393, "height": 852, "safe_top": 59, "safe_bottom": 34, "dynamic_island": True},
    "iPhone 16 Plus (430 × 932)": {"width": 430, "height": 932, "safe_top": 59, "safe_bottom": 34, "dynamic_island": True},
}


def device_preview_geometry(canvas_width, canvas_height, preset_name):
    """Fit logical device dimensions in a Tk canvas; return scaled display and safe-area geometry."""
    preset = DEVICE_PRESETS.get(preset_name, DEVICE_PRESETS["Generic iPhone (390 × 844)"])
    logical_width, logical_height = preset["width"], preset["height"]
    available_width = max(120, int(canvas_width) - 30)
    available_height = max(160, int(canvas_height) - 30)
    scale = min(340 / logical_width, available_width / logical_width, available_height / logical_height)
    width, height = max(1, round(logical_width * scale)), max(1, round(logical_height * scale))
    x, y = (int(canvas_width) - width) // 2, (int(canvas_height) - height) // 2
    return {
        "x": x, "y": y, "width": width, "height": height, "scale": scale,
        "logical_width": logical_width, "logical_height": logical_height,
        "safe_top": round(preset["safe_top"] * scale), "safe_bottom": round(preset["safe_bottom"] * scale),
        "island_width": round(125 * scale) if preset["dynamic_island"] else 0,
        "island_height": round(37 * scale) if preset["dynamic_island"] else 0,
        "island_sensor_size": round(10 * scale) if preset["dynamic_island"] else 0,
        "island_sensor_inner_size": max(2, round(4 * scale)) if preset["dynamic_island"] else 0,
        "island_top": round(11.3 * scale) if preset["dynamic_island"] else 0,
        "dynamic_island": preset["dynamic_island"],
    }


def static_color(raw, default):
    if not raw:
        return default
    value = str(raw).strip()
    rgb = re.search(r"Color\s*\(\s*red\s*:\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*,\s*green\s*:\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*,\s*blue\s*:\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))", value)
    if rgb:
        channels = [max(0, min(255, round(float(channel) * 255))) for channel in rgb.groups()]
        return "#" + "".join(f"{channel:02X}" for channel in channels)
    for name, color in _BASIC_COLORS.items():
        if name in value.lower():
            return default if name == "clear" else color
    if value.startswith("#") and len(value) in (4, 7):
        return value
    return default

_FONT_SIZES = {
    "largeTitle": 25, "title": 22, "title2": 20, "title3": 18,
    "headline": 15, "body": 13, "callout": 13, "subheadline": 12,
    "footnote": 11, "caption": 10, "caption2": 9,
}


def font_spec(raw, default_size=12):
    """Map common static SwiftUI font presets into approximate Tk font values."""
    value = str(raw or "")
    size = default_size
    bold = False
    for name in sorted(_FONT_SIZES, key=len, reverse=True):
        preset_size = _FONT_SIZES[name]
        if f".{name}" in value:
            size = preset_size
            bold = name in ("title", "title2", "title3", "headline", "largeTitle")
            break
    match = re.search(r"size\s*:\s*(\d+(?:\.\d+)?)", value)
    if match:
        size = max(8, min(48, round(float(match.group(1)))))
    if ".bold" in value or ".semibold" in value or ".heavy" in value:
        bold = True
    return size, bold


def frame_dimensions(raw):
    """Extract explicit numeric width/height from a static .frame modifier."""
    value = str(raw or "")
    result = {}
    for key in ("width", "height"):
        match = re.search(rf"\b{key}\s*:\s*(\d+(?:\.\d+)?)", value)
        if match:
            result[key] = max(1, min(500, round(float(match.group(1)))))
    return result


def numeric_modifier(raw, default=0, minimum=0, maximum=48):
    match = re.search(r"(-?\d+(?:\.\d+)?)", str(raw or ""))
    if not match:
        return default
    return max(minimum, min(maximum, round(float(match.group(1)))))


def alignment_anchor(alignment, default="center"):
    """Translate static SwiftUI alignment names into Tk anchor values."""
    value = str(alignment or "").lower()
    horizontal = "w" if "leading" in value else "e" if "trailing" in value else ""
    vertical = "n" if "top" in value else "s" if "bottom" in value else ""
    if value in (".leading", ".trailing", ".center"):
        return {".leading": "w", ".trailing": "e", ".center": "center"}.get(value, default)
    if horizontal and vertical:
        return vertical + horizontal
    if horizontal:
        return horizontal
    if vertical:
        return vertical
    return default


def padding_insets(raw, default=10, maximum=24):
    """Return approximate Tk padding (left, top, right, bottom) for static SwiftUI padding."""
    value = str(raw or "").strip()
    if value in ("True", "", "None"):
        amount = max(0, min(maximum, default))
        return amount, amount, amount, amount
    amount_match = re.search(r"(-?\d+(?:\.\d+)?)", value)
    amount = max(0, min(maximum, round(float(amount_match.group(1))))) if amount_match else default
    # Recognize edge-only .padding(.horizontal/.vertical/.leading/.trailing/.top/.bottom)
    edge = re.search(r"\.([A-Za-z]+)", value)
    if edge:
        name = edge.group(1).lower()
        if name == "horizontal":
            return amount, 0, amount, 0
        if name == "vertical":
            return 0, amount, 0, amount
        if name == "leading":
            return amount, 0, 0, 0
        if name == "trailing":
            return 0, 0, amount, 0
        if name == "top":
            return 0, amount, 0, 0
        if name == "bottom":
            return 0, 0, 0, amount
    return amount, amount, amount, amount


def frame_flex(raw):
    """Detect static maxWidth/maxHeight infinity requests, without evaluating Swift."""
    value = str(raw or "")
    return {
        "maxWidth": bool(re.search(r"maxWidth\s*:\s*\.infinity", value)),
        "maxHeight": bool(re.search(r"maxHeight\s*:\s*\.infinity", value))
    }

def opacity_value(raw, default=1.0):
    """Parse a static SwiftUI opacity scalar and clamp it to [0, 1]."""
    if raw in (None, True, "", "None"):
        return float(default)
    match = re.search(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)", str(raw))
    if not match:
        return float(default)
    return max(0.0, min(1.0, float(match.group(0))))


def blend_color(color, background, opacity=1.0):
    """Approximate alpha by blending two hex colors into an opaque Tk color."""
    opacity = max(0.0, min(1.0, float(opacity)))
    if opacity >= 1.0:
        return color or background
    if opacity <= 0.0 or not color:
        return background
    def parse(value):
        value = str(value or "").strip()
        if value.startswith("#") and len(value) == 4:
            value = "#" + "".join(ch * 2 for ch in value[1:])
        if value.startswith("#") and len(value) == 7:
            return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))
        return None
    src, dest = parse(color), parse(background)
    if src is None or dest is None:
        return color
    channels = [round(s * opacity + d * (1.0 - opacity)) for s, d in zip(src, dest)]
    return "#" + "".join(f"{channel:02X}" for channel in channels)


def capsule_polygon_points(x, y, width, height, segments=12):
    """Return polygon points for a smooth capsule with rounded ends."""
    width, height = max(1.0, float(width)), max(1.0, float(height))
    radius = min(height / 2.0, width / 2.0)
    left_center, right_center = x + radius, x + width - radius
    points = []
    for step in range(segments + 1):
        angle = math.radians(-90 + 180 * step / segments)
        points.extend((right_center + radius * math.cos(angle),
                       y + height / 2 + radius * math.sin(angle)))
    for step in range(segments + 1):
        angle = math.radians(90 + 180 * step / segments)
        points.extend((left_center + radius * math.cos(angle),
                       y + height / 2 + radius * math.sin(angle)))
    return points


def adaptive_text_wrap_width(container_width, horizontal_padding=16, minimum=80, maximum=300):
    """Calculate a Tk text wrap width from the available container width."""
    try:
        width = int(container_width)
    except (TypeError, ValueError):
        width = 0
    if width <= 1:
        return maximum
    return max(minimum, min(maximum, width - max(0, int(horizontal_padding))))


def truncate_lines(text, line_limit, max_chars):
    """Approximate static SwiftUI lineLimit by wrapping and adding an ellipsis."""
    limit = max(1, min(12, int(line_limit)))
    width = max(1, int(max_chars))
    wrapped = textwrap.wrap(str(text or ""), width=width, break_long_words=True, break_on_hyphens=False)
    if len(wrapped) <= limit:
        return str(text or "")
    kept = wrapped[:limit]
    last = kept[-1]
    if len(last) >= width:
        last = last[:max(1, width - 1)]
    kept[-1] = last.rstrip() + "…"
    return "\n".join(kept)


_SYMBOL_GLYPHS = {
    "star": "★", "star.fill": "★", "heart": "♡", "heart.fill": "♥",
    "plus": "+", "minus": "−", "xmark": "×", "checkmark": "✓",
    "chevron.left": "‹", "chevron.right": "›", "chevron.up": "⌃", "chevron.down": "⌄",
    "magnifyingglass": "⌕", "person": "♙", "person.fill": "♟",
    "house": "⌂", "house.fill": "⌂", "bell": "♧", "bell.fill": "♧",
    "gear": "⚙", "gearshape": "⚙", "gearshape.fill": "⚙",
    "trash": "⌫", "trash.fill": "⌫", "pencil": "✎", "square.and.arrow.up": "↑",
    "play.fill": "▶", "pause.fill": "Ⅱ", "stop.fill": "■",
    "circle": "○", "circle.fill": "●", "square": "□", "square.fill": "■",
    "sun.max": "☼", "moon": "☾", "moon.fill": "☾", "cloud": "☁",
    "wifi": "⌁", "battery.100": "▱", "lock": "▣", "lock.fill": "▣",
    "globe": "◎", "paperplane": "➤", "paperplane.fill": "➤",
}


def symbol_glyph(name):
    """Return a Unicode stand-in, not an Apple SF Symbols glyph."""
    return _SYMBOL_GLYPHS.get(name, "◇")

def resolve_image_asset(project_directory, asset_name):
    """Resolve a static asset name to a local PNG/GIF/PPM/PGM file safely."""
    import json
    from pathlib import Path

    name = str(asset_name or "").strip()
    if not name or name in (".", "..") or "/" in name or "\\" in name:
        return None
    root = Path(project_directory).expanduser().resolve()
    if not root.is_dir():
        return None
    supported = {".png", ".gif", ".ppm", ".pgm"}
    candidates = []
    for directory in (root, root / "Assets", root / "Resources", root / "Images", root / "Resources" / "Images"):
        for ext in supported:
            candidates.append(directory / (name + ext))
    try:
        catalogs = [p for p in root.rglob("*.xcassets") if p.is_dir()][:30]
    except OSError:
        catalogs = []
    for catalog in catalogs:
        try:
            sets = list(catalog.rglob(name + ".imageset"))[:20]
        except OSError:
            sets = []
        for image_set in sets:
            try:
                metadata = json.loads((image_set / "Contents.json").read_text(encoding="utf-8"))
                for item in metadata.get("images", []):
                    filename = item.get("filename")
                    if not isinstance(filename, str) or not filename:
                        continue
                    candidate = (image_set / filename).resolve()
                    if candidate.is_relative_to(image_set.resolve()) and candidate.suffix.lower() in supported:
                        candidates.append(candidate)
            except (OSError, ValueError, TypeError):
                continue
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
            if resolved.is_relative_to(root) and resolved.is_file() and resolved.suffix.lower() in supported:
                return str(resolved)
        except (OSError, ValueError):
            continue
    return None
