"""Pure static-color helpers used by the SwiftUI Mirror renderer."""
_BASIC_COLORS = {
    "red": "#D94B4B", "blue": "#3977D5", "green": "#45A36A",
    "orange": "#D98A34", "purple": "#8A62C2", "pink": "#D46A9A",
    "yellow": "#D6B53C", "black": "#111111", "white": "#FFFFFF",
    "gray": "#808080", "grey": "#808080", "clear": "",
}


def static_color(raw, default):
    if not raw:
        return default
    value = str(raw).strip()
    for name, color in _BASIC_COLORS.items():
        if name in value.lower():
            return color
    if value.startswith("#") and len(value) in (4, 7):
        return value
    return default
