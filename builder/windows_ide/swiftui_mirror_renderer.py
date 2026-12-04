"""Tk renderer for SwiftUI Mirror's safe, static preview subset."""
import tkinter as tk
from tkinter import ttk

try:
    from .swiftui_mirror_parser import PreviewNode, PreviewParseResult, parse_swiftui_preview
except ImportError:
    from swiftui_mirror_parser import PreviewNode, PreviewParseResult, parse_swiftui_preview


try:
    from .swiftui_mirror_helpers import static_color as _static_color, font_spec, frame_dimensions, numeric_modifier, alignment_anchor as _alignment_anchor, padding_insets, frame_flex, opacity_value, blend_color, truncate_lines, symbol_glyph as _symbol_glyph, resolve_image_asset as _resolve_image_asset, device_preview_geometry as _device_preview_geometry, DEVICE_PRESETS as _DEVICE_PRESETS, capsule_polygon_points as _capsule_polygon_points, adaptive_text_wrap_width as _adaptive_text_wrap_width
except ImportError:
    from swiftui_mirror_helpers import static_color as _static_color, font_spec, frame_dimensions, numeric_modifier, alignment_anchor as _alignment_anchor, padding_insets, frame_flex, opacity_value, blend_color, truncate_lines, symbol_glyph as _symbol_glyph, resolve_image_asset as _resolve_image_asset, device_preview_geometry as _device_preview_geometry, DEVICE_PRESETS as _DEVICE_PRESETS, capsule_polygon_points as _capsule_polygon_points




class SwiftUIMirrorPreview:
    """Window displaying a safe parse-and-render approximation; no Swift execution."""

    def __init__(self, root, get_source, get_project_directory=None):
        self.root = root
        self.get_source = get_source
        self.get_project_directory = get_project_directory or (lambda: None)
        self._image_refs = {}
        self.window = tk.Toplevel(root)
        self.window.title("SwiftUI Mirror — Approximate Preview")
        self.window.geometry("520x720")
        self.window.minsize(360, 500)
        self.dark = False
        self.pending_job = None

        header = ttk.Frame(self.window, padding=(8, 6))
        header.pack(fill="x")
        ttk.Label(header, text="SwiftUI Mirror", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.always_on_top = tk.BooleanVar(value=False)
        self.always_on_top_toggle = ttk.Checkbutton(
            header, text="Always on top", variable=self.always_on_top,
            command=self._toggle_always_on_top,
        )
        self.always_on_top_toggle.pack(side="right", padx=(8, 10))
        ttk.Button(header, text="Toggle Light / Dark", command=self.toggle_theme).pack(side="right")
        device_controls = ttk.Frame(self.window, padding=(8, 2))
        device_controls.pack(fill="x")
        ttk.Label(device_controls, text="Device").pack(side="left")
        self.device_name = tk.StringVar(value="iPhone 16 (393 × 852)")
        self.device_selector = ttk.Combobox(device_controls, textvariable=self.device_name,
                                           values=tuple(_DEVICE_PRESETS), state="readonly", width=25)
        self.device_selector.pack(side="left", padx=(6, 12))
        self.device_selector.bind("<<ComboboxSelected>>", self._device_changed)
        self.safe_area_enabled = tk.BooleanVar(value=True)
        self.safe_area_toggle = ttk.Checkbutton(device_controls, text="Safe Area", variable=self.safe_area_enabled,
                                                command=self._resize)
        self.safe_area_toggle.pack(side="left")
        self.status = tk.StringVar(value="Local approximation · Swift is not executed")
        ttk.Label(self.window, textvariable=self.status, foreground="#777777").pack(fill="x", padx=10)

        center = ttk.Frame(self.window, padding=8)
        center.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(center, background="#D9DDE2", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.phone = self.canvas.create_rectangle(0, 0, 0, 0, fill="#FFFFFF", outline="#555555", width=2)
        self.safe_area_outline = self.canvas.create_rectangle(0, 0, 0, 0, outline="#E49B45", dash=(3, 3), width=1, state="hidden")
        self.content_window = self.canvas.create_window(0, 0, anchor="nw")
        self.dynamic_island = self.canvas.create_polygon(0, 0, 0, 0, smooth=True, splinesteps=24, fill="#080808", outline="#1A1A1A", width=1, state="hidden")
        self.island_sensor_ring = self.canvas.create_oval(0, 0, 0, 0, fill="#111111", outline="#242424", width=1, state="hidden")
        self.island_sensor = self.canvas.create_oval(0, 0, 0, 0, fill="#26394D", outline="", state="hidden")
        self.status_left = self.canvas.create_text(0, 0, text="9:41", anchor="nw", fill="#202020", font=("Segoe UI", 7, "bold"), state="hidden")
        self.status_right = self.canvas.create_text(0, 0, text="●  Wi-Fi  ▰", anchor="ne", fill="#202020", font=("Segoe UI", 7), state="hidden")
        self.home_indicator = self.canvas.create_rectangle(0, 0, 0, 0, fill="#202020", outline="", state="hidden")
        self.diagnostics = tk.StringVar(value="")
        ttk.Label(self.window, textvariable=self.diagnostics, wraplength=480, justify="left").pack(fill="x", padx=10, pady=(0, 8))
        self.canvas.bind("<Configure>", self._resize)
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh()

    def _toggle_always_on_top(self):
        """Apply the checkbox state to the native Tk window topmost attribute."""
        try:
            self.window.attributes("-topmost", bool(self.always_on_top.get()))
        except tk.TclError:
            # If the platform rejects the window attribute, keep the UI state truthful.
            self.always_on_top.set(False)
            try:
                self.window.attributes("-topmost", False)
            except tk.TclError:
                pass

    def _device_changed(self, event=None):
        self._resize()

    def _resize(self, event=None):
        geometry = _device_preview_geometry(self.canvas.winfo_width(), self.canvas.winfo_height(), self.device_name.get())
        x, y, width, height, scale = geometry["x"], geometry["y"], geometry["width"], geometry["height"], geometry["scale"]
        self.canvas.coords(self.phone, x, y, x + width, y + height)
        margin_x = round(8 * scale)
        top_inset = geometry["safe_top"] if self.safe_area_enabled.get() else 0
        bottom_inset = geometry["safe_bottom"] if self.safe_area_enabled.get() else 0
        content_x, content_y = x + margin_x, y + top_inset + round(8 * scale)
        content_width = max(1, width - 2 * margin_x)
        content_height = max(1, height - top_inset - bottom_inset - round(16 * scale))
        self.canvas.coords(self.content_window, content_x, content_y)
        self.canvas.itemconfigure(self.content_window, width=content_width, height=content_height)
        self.canvas.coords(self.safe_area_outline, x + margin_x, y + top_inset, x + width - margin_x, y + height - bottom_inset)
        self.canvas.itemconfigure(self.safe_area_outline, state="normal" if self.safe_area_enabled.get() else "hidden")
        if geometry["dynamic_island"]:
            iw, ih = geometry["island_width"], geometry["island_height"]
            ix, iy = x + (width - iw) // 2, y + geometry["island_top"]
            self.canvas.coords(self.dynamic_island, *_capsule_polygon_points(ix, iy, iw, ih))
            self.canvas.itemconfigure(self.dynamic_island, state="normal")
            sensor_size = geometry["island_sensor_size"]
            sensor_inner = geometry["island_sensor_inner_size"]
            sensor_x = ix + round(17 * scale)
            sensor_y = iy + (ih - sensor_size) // 2
            self.canvas.coords(self.island_sensor_ring, sensor_x - sensor_size // 2, sensor_y - sensor_size // 2, sensor_x + sensor_size // 2, sensor_y + sensor_size // 2)
            self.canvas.coords(self.island_sensor, sensor_x - sensor_inner // 2, sensor_y - sensor_inner // 2, sensor_x + sensor_inner // 2, sensor_y + sensor_inner // 2)
            self.canvas.itemconfigure(self.island_sensor_ring, state="normal")
            self.canvas.itemconfigure(self.island_sensor, state="normal")
            self.canvas.coords(self.status_left, x + round(22 * scale), y + round(15 * scale))
            self.canvas.coords(self.status_right, x + width - round(22 * scale), y + round(15 * scale))
            self.canvas.itemconfigure(self.status_left, state="normal")
            self.canvas.itemconfigure(self.status_right, state="normal")
        else:
            for item in (self.dynamic_island, self.island_sensor_ring, self.island_sensor, self.status_left, self.status_right):
                self.canvas.itemconfigure(item, state="hidden")
        indicator_width, indicator_height = round(108 * scale), max(2, round(4 * scale))
        indicator_x, indicator_y = x + (width - indicator_width) // 2, y + height - round(12 * scale)
        self.canvas.coords(self.home_indicator, indicator_x, indicator_y, indicator_x + indicator_width, indicator_y + indicator_height)
        self.canvas.itemconfigure(self.home_indicator, state="normal")

    def _adaptive_text_wrap(self, widget, parent):
        def update_wrap(event=None):
            width = parent.winfo_width()
            if width > 1:
                widget.configure(wraplength=_adaptive_text_wrap_width(width))
        update_wrap()
        parent.bind("<Configure>", update_wrap, add="+")

    def toggle_theme(self):
        self.dark = not self.dark
        self.refresh()

    def schedule_refresh(self, delay_ms=600):
        if self.pending_job:
            try:
                self.window.after_cancel(self.pending_job)
            except tk.TclError:
                pass
        self.pending_job = self.window.after(delay_ms, self.refresh)

    def refresh(self):
        if not self.window.winfo_exists():
            return
        self.pending_job = None
        try:
            if not self.window.winfo_exists():
                return
            self.pending_job = None
            source = self.get_source() or ""
            self._image_refs.clear()
            parsed = parse_swiftui_preview(source)
            bg = "#1D1D1F" if self.dark else "#FFFFFF"
            fg = "#F5F5F7" if self.dark else "#111111"
            self.canvas.itemconfigure(self.phone, fill=bg)
            self.canvas.itemconfigure(self.status_left, fill="#F5F5F7" if self.dark else "#202020")
            self.canvas.itemconfigure(self.status_right, fill="#F5F5F7" if self.dark else "#202020")
            self.canvas.itemconfigure(self.home_indicator, fill="#F5F5F7" if self.dark else "#202020")
            self.canvas.itemconfigure(self.dynamic_island, fill="#101010")
            self._resize()
            if hasattr(self, "content_frame") and self.content_frame.winfo_exists():
                self.content_frame.destroy()
            self.content_frame = tk.Frame(self.canvas, background=bg)
            self.canvas.itemconfigure(self.content_window, window=self.content_frame)
            self.content_frame.pack_propagate(False)
            if parsed.root:
                root_widget = self._render_node(self.content_frame, parsed.root, bg, fg, pack_widget=False)
                root_widget.pack(fill="both", expand=True)
                self.status.set("Mirror approximation · auto-refresh · no Swift execution")
            else:
                tk.Label(self.content_frame, text="No supported view found", background=bg, foreground=fg).pack(pady=20)
                self.status.set("Preview unavailable for current source")
            messages = [d.message for d in parsed.diagnostics]
            self.diagnostics.set("Warnings: " + "; ".join(messages[:4]) if messages else "No parser warnings for supported syntax.")
        except Exception as exc:
            # Keep the preview window usable and expose the failure instead of leaving a blank canvas.
            try:
                bg = "#1D1D1F" if self.dark else "#FFFFFF"
                fg = "#F5F5F7" if self.dark else "#111111"
                if hasattr(self, "content_frame") and self.content_frame.winfo_exists():
                    self.content_frame.destroy()
                self.content_frame = tk.Frame(self.canvas, background=bg)
                self.canvas.itemconfigure(self.content_window, window=self.content_frame)
                self.content_frame.pack_propagate(False)
                tk.Label(
                    self.content_frame,
                    text="Preview rendering failed\n\n" + str(exc)[:500],
                    background=bg, foreground=fg, justify="center", wraplength=280,
                ).pack(expand=True, padx=12, pady=12)
                self.status.set("Preview rendering error — source remains editable")
                self.diagnostics.set("Render error: " + str(exc)[:500])
            except tk.TclError:
                pass

    def _apply_overlay(self, target, node, bg, fg, inherited_font_size=12, inherited_font_style="normal"):
        overlay_node = node.modifiers.get("overlayNode")
        if not isinstance(overlay_node, PreviewNode):
            return
        overlay = self._render_node(
            target, overlay_node, bg, fg, pack_widget=False,
            inherited_font_size=inherited_font_size,
            inherited_font_style=inherited_font_style,
        )
        target.update_idletasks()
        overlay.update_idletasks()
        alignment = node.modifiers.get("overlayAlignment", ".center")
        anchor = _alignment_anchor(alignment, "center")
        relx = 0.0 if anchor in ("nw", "w", "sw") else 1.0 if anchor in ("ne", "e", "se") else 0.5
        rely = 0.0 if anchor in ("nw", "n", "ne") else 1.0 if anchor in ("sw", "s", "se") else 0.5
        overlay.place(in_=target, relx=relx, rely=rely, anchor=anchor)

    def _render_node(self, parent, node: PreviewNode, bg, fg, pack_widget=True, inherited_font_size=12, inherited_font_style="normal"):
        if node.kind == "ScrollView":
            return self._render_scroll_view(parent, node, bg, fg, inherited_font_size, inherited_font_style, pack_widget)
        if node.kind in ("VStack", "HStack", "ZStack", "LazyVStack", "LazyHStack", "Form", "Group"):
            if node.kind in ("HStack", "LazyHStack"):
                orientation = "horizontal"
            else:
                orientation = "vertical"
            opacity = opacity_value(node.modifiers.get("opacity"))
            frame_background = blend_color(_static_color(node.modifiers.get("background"), bg), bg, opacity)
            frame_foreground = blend_color(_static_color(node.modifiers.get("foregroundStyle") or node.modifiers.get("foregroundColor"), fg), fg, opacity)
            child_font_size, child_font_style = inherited_font_size, inherited_font_style
            if node.modifiers.get("font"):
                child_font_size, font_bold = font_spec(node.modifiers.get("font"), default_size=inherited_font_size)
                child_font_style = "bold" if font_bold else "normal"
            if node.modifiers.get("fontWeight"):
                weight = str(node.modifiers.get("fontWeight")).lower()
                child_font_style = "bold" if any(item in weight for item in ("bold", "semibold", "heavy", "black")) else "normal"
            frame = tk.Frame(parent, background=frame_background)
            frame._mirror_orientation = orientation
            frame._mirror_spacing = numeric_modifier(node.modifiers.get("spacing"), default=6, maximum=32)
            dimensions = frame_dimensions(node.modifiers.get("frame"))
            flex = frame_flex(node.modifiers.get("frame"))
            pad_left, pad_top, pad_right, pad_bottom = padding_insets(node.modifiers.get("padding"), default=0, maximum=24)
            if node.kind == "ZStack":
                layer_widgets = [self._render_node(frame, child, frame_background, frame_foreground, pack_widget=False, inherited_font_size=child_font_size, inherited_font_style=child_font_style) for child in node.children]
                frame.update_idletasks()
                sizes = [(max(1, widget.winfo_reqwidth()), max(1, widget.winfo_reqheight())) for widget in layer_widgets]
                width = dimensions.get("width", max((size[0] for size in sizes), default=1))
                height = dimensions.get("height", max((size[1] for size in sizes), default=1))
                frame.configure(width=width, height=height)
                frame.pack_propagate(False)
                anchor = _alignment_anchor(node.modifiers.get("alignment"), "center")
                pack_anchor = anchor
                for widget, (child_width, child_height) in zip(layer_widgets, sizes):
                    if anchor in ("nw", "n", "ne"):
                        y = 0
                    elif anchor in ("sw", "s", "se"):
                        y = height-child_height
                    else:
                        y = (height-child_height)//2
                    if anchor in ("nw", "w", "sw"):
                        x = 0
                    elif anchor in ("ne", "e", "se"):
                        x = width-child_width
                    else:
                        x = (width-child_width)//2
                    widget.place(x=x, y=y)
            else:
                alignment = node.modifiers.get("alignment")
                if orientation == "vertical":
                    pack_anchor = _alignment_anchor(alignment, "center")
                    pack_anchor = pack_anchor if pack_anchor in ("w", "center", "e") else "center"
                else:
                    pack_anchor = _alignment_anchor(alignment, "center")
                    pack_anchor = pack_anchor if pack_anchor in ("n", "center", "s") else "center"
                frame._mirror_anchor = pack_anchor
                for child in node.children:
                    self._render_node(frame, child, frame_background, frame_foreground, inherited_font_size=child_font_size, inherited_font_style=child_font_style)
                frame.update_idletasks()
                req_width, req_height = frame.winfo_reqwidth(), frame.winfo_reqheight()
                frame.configure(width=dimensions.get("width", req_width), height=dimensions.get("height", req_height))
                if dimensions:
                    frame.pack_propagate(False)
            if pack_widget:
                parent_side = "left" if getattr(parent, "_mirror_orientation", "vertical") == "horizontal" else "top"
                fill = "both" if flex["maxWidth"] and flex["maxHeight"] else "x" if flex["maxWidth"] else "y" if flex["maxHeight"] else None
                frame.pack(side=parent_side, fill=fill, expand=bool(flex["maxHeight"]), anchor=_alignment_anchor(node.modifiers.get("frameAlignment"), pack_anchor), padx=(2+pad_left, 2+pad_right), pady=(2+pad_top, 2+pad_bottom))
            self._apply_overlay(frame, node, frame_background, frame_foreground, child_font_size, child_font_style)
            return frame

        dimensions = frame_dimensions(node.modifiers.get("frame"))
        label_text = node.text or ("Button" if node.kind == "Button" else "Image placeholder" if node.kind == "Image" else "")
        if node.kind == "Image" and node.text:
            label_text = f"Image · {node.text}"
        opacity = opacity_value(node.modifiers.get("opacity"))
        foreground = blend_color(_static_color(node.modifiers.get("foregroundStyle") or node.modifiers.get("foregroundColor"), fg), bg, opacity)
        background = blend_color(_static_color(node.modifiers.get("background"), bg), bg, opacity)
        font_size, font_style = inherited_font_size, inherited_font_style
        if node.modifiers.get("font"):
            font_size, bold = font_spec(node.modifiers.get("font"), default_size=inherited_font_size)
            font_style = "bold" if bold else "normal"
        if node.kind == "Text" and node.modifiers.get("lineLimit"):
            line_count = numeric_modifier(node.modifiers.get("lineLimit"), default=1, maximum=12)
            max_chars = max(8, round(300 / max(1, font_size * 0.55)))
            label_text = truncate_lines(label_text, line_count, max_chars)
        frame_alignment = _alignment_anchor(node.modifiers.get("frameAlignment"), "center")
        if node.modifiers.get("fontWeight"):
            weight = str(node.modifiers.get("fontWeight")).lower()
            font_style = "bold" if any(item in weight for item in ("bold", "semibold", "heavy", "black")) else "normal"
        pad_left, pad_top, pad_right, pad_bottom = padding_insets(node.modifiers.get("padding"), default=10, maximum=24)
        flex = frame_flex(node.modifiers.get("frame"))
        if node.kind == "Color":
            color_fill = blend_color(_static_color(node.modifiers.get("color"), bg), bg, opacity)
            widget = tk.Frame(parent, background=color_fill, width=24, height=24)
            widget.pack_propagate(False)
        elif node.kind == "Image":
            source_type = node.modifiers.get("imageSource", "asset")
            image_name = node.modifiers.get("imageName", node.text or "Image")
            if source_type == "systemSymbol":
                label_text = f"Image · {image_name} {_symbol_glyph(image_name)}"
                widget = tk.Label(parent, text=label_text, background=background, foreground=foreground,
                                 font=("Segoe UI Symbol", max(20, font_size + 8), font_style), wraplength=300)
                self._adaptive_text_wrap(widget, parent)
                widget._mirror_symbol_name = image_name
                widget._mirror_symbol_glyph = _symbol_glyph(image_name)
            else:
                project_dir = self.get_project_directory()
                resolved_asset = _resolve_image_asset(project_dir, image_name) if project_dir else None
                photo = None
                if resolved_asset:
                    try:
                        photo = tk.PhotoImage(master=parent, file=resolved_asset)
                        max_width = dimensions.get("width", 280)
                        max_height = dimensions.get("height", 280)
                        scale = max(1, (photo.width() + max_width - 1) // max_width,
                                   (photo.height() + max_height - 1) // max_height)
                        if scale > 1:
                            photo = photo.subsample(scale, scale)
                    except (tk.TclError, OSError):
                        photo = None
                if photo is not None:
                    widget = tk.Label(parent, image=photo, background=background, borderwidth=0)
                    widget._mirror_asset_placeholder = image_name
                    widget._mirror_asset_path = resolved_asset
                    widget._mirror_image = photo
                    self._image_refs[id(widget)] = photo
                else:
                    label_text = f"Asset image\n{image_name}"
                    widget = tk.Label(parent, text=label_text, background=background, foreground=foreground,
                                     font=("Segoe UI", font_size, font_style), anchor="center", justify="center",
                                     wraplength=300)
                    self._adaptive_text_wrap(widget, parent)
                    widget._mirror_asset_placeholder = image_name
        elif node.kind == "Button":
            widget = tk.Button(parent, text=label_text, relief="groove", background=background, foreground=foreground, font=("Segoe UI", font_size, font_style), state="disabled", anchor=frame_alignment if "frameAlignment" in node.modifiers else getattr(parent, "_mirror_anchor", "center"))
        elif node.kind in ("Rectangle", "RoundedRectangle", "Circle", "Capsule", "Ellipse"):
            shape_width = dimensions.get("width", 100)
            shape_height = dimensions.get("height", 100)
            shape_background = blend_color(_static_color(node.modifiers.get("background"), bg), bg, opacity_value(node.modifiers.get("opacity")))
            widget = tk.Canvas(parent, width=shape_width, height=shape_height, background=shape_background, highlightthickness=0)
            fill_color = _static_color(node.modifiers.get("fill"), "")
            stroke_raw = node.modifiers.get("stroke") or node.modifiers.get("strokeBorder")
            stroke_color = _static_color(stroke_raw, "")
            stroke_width = numeric_modifier(stroke_raw, default=1, maximum=12)
            inset = max(1, stroke_width // 2)
            coords = (inset, inset, max(inset + 1, shape_width - inset), max(inset + 1, shape_height - inset))
            if node.kind in ("Circle", "Ellipse"):
                widget.create_oval(*coords, fill=fill_color, outline=stroke_color, width=stroke_width if stroke_color else 0)
            elif node.kind in ("RoundedRectangle", "Capsule"):
                radius = numeric_modifier(node.modifiers.get("cornerRadius"), default=12, maximum=64) if node.kind == "RoundedRectangle" else min(shape_width, shape_height) // 2
                radius = min(radius, max(1, min(shape_width, shape_height) // 2))
                left, top, right, bottom = coords
                points = (left + radius, top, right - radius, top, right, top + radius,
                          right, bottom - radius, right - radius, bottom, left + radius, bottom,
                          left, bottom - radius, left, top + radius)
                widget.create_polygon(*points, smooth=True, fill=fill_color, outline=stroke_color, width=stroke_width if stroke_color else 0)
            else:
                widget.create_rectangle(*coords, fill=fill_color, outline=stroke_color, width=stroke_width if stroke_color else 0)
        elif node.kind == "Divider":
            widget = tk.Frame(parent, background="#8A8A8A", height=1, width=100)
        elif node.kind == "Spacer":
            orientation = getattr(parent, "_mirror_orientation", "vertical")
            widget = tk.Frame(parent, background=bg, width=18 if orientation == "horizontal" else 2, height=2 if orientation == "horizontal" else 8)
        else:
            alignment = str(node.modifiers.get("multilineTextAlignment", ".leading"))
            justify = "center" if ".center" in alignment else "right" if ".trailing" in alignment else "left"
            widget = tk.Label(parent, text=label_text, background=background, foreground=foreground, font=("Segoe UI", font_size, font_style), anchor=frame_alignment if "frameAlignment" in node.modifiers else getattr(parent, "_mirror_anchor", "w"), justify=justify, wraplength=300)
            self._adaptive_text_wrap(widget, parent)
        pack_side = "left" if getattr(parent, "_mirror_orientation", "vertical") == "horizontal" else "top"
        pack_anchor = getattr(parent, "_mirror_anchor", "center")
        spacing = numeric_modifier(getattr(parent, "_mirror_spacing", 6), default=6, maximum=32)
        dimensions = frame_dimensions(node.modifiers.get("frame"))
        if "width" in dimensions:
            width_value = dimensions["width"] if node.kind in ("Spacer", "Color", "Rectangle", "RoundedRectangle", "Circle", "Capsule", "Ellipse") else max(1, round(dimensions["width"] / 7))
            widget.configure(width=width_value)
        if "height" in dimensions:
            height_value = dimensions["height"] if node.kind in ("Spacer", "Color", "Rectangle", "RoundedRectangle", "Circle", "Capsule", "Ellipse") else max(1, round(dimensions["height"] / 18))
            widget.configure(height=height_value)
        fill = "y" if pack_side == "left" else "x"
        spacer_expand = node.kind == "Spacer"
        spacer_fill = "x" if pack_side == "left" else "y"
        if pack_widget:
            widget.pack(side=pack_side, fill=(spacer_fill if spacer_expand else "both" if flex["maxWidth"] and flex["maxHeight"] else "x" if flex["maxWidth"] else "y" if flex["maxHeight"] else fill), expand=(spacer_expand or bool(flex["maxHeight"])), anchor=pack_anchor, padx=(spacing // 2 + pad_left, spacing // 2 + pad_right), pady=(spacing // 2 + pad_top, spacing // 2 + pad_bottom))
        self._apply_overlay(widget, node, background, foreground, font_size, font_style)
        return widget

    def _render_scroll_view(self, parent, node, bg, fg, inherited_font_size=12, inherited_font_style="normal", pack_widget=True):
        orientation = node.modifiers.get("orientation", "vertical")
        opacity = opacity_value(node.modifiers.get("opacity"))
        scroll_bg = blend_color(_static_color(node.modifiers.get("background"), bg), bg, opacity)
        scroll_fg = blend_color(_static_color(node.modifiers.get("foregroundStyle") or node.modifiers.get("foregroundColor"), fg), fg, opacity)
        child_font_size, child_font_style = inherited_font_size, inherited_font_style
        if node.modifiers.get("font"):
            child_font_size, font_bold = font_spec(node.modifiers.get("font"), default_size=inherited_font_size)
            child_font_style = "bold" if font_bold else "normal"
        if node.modifiers.get("fontWeight"):
            weight = str(node.modifiers.get("fontWeight")).lower()
            child_font_style = "bold" if any(item in weight for item in ("bold", "semibold", "heavy", "black")) else "normal"
        frame = tk.Frame(parent, background=scroll_bg)
        canvas = tk.Canvas(frame, background=scroll_bg, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient=orientation, command=canvas.xview if orientation == "horizontal" else canvas.yview)
        if orientation == "horizontal":
            canvas.configure(xscrollcommand=scrollbar.set)
            scrollbar.pack(side="bottom", fill="x")
            canvas.pack(side="top", fill="both", expand=True)
        else:
            canvas.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")
            canvas.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(canvas, background=scroll_bg)
        inner._mirror_orientation = orientation
        inner._mirror_spacing = numeric_modifier(node.modifiers.get("spacing"), default=6, maximum=32)
        window_id = canvas.create_window(0, 0, window=inner, anchor="nw")
        inner.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(
            window_id, **({"width": event.width} if orientation == "vertical" else {"height": event.height})))
        for child in node.children:
            self._render_node(inner, child, scroll_bg, scroll_fg, inherited_font_size=child_font_size, inherited_font_style=child_font_style)
        frame._mirror_scroll_canvas = canvas
        frame._mirror_scrollbar = scrollbar
        frame._mirror_scroll_orientation = orientation
        if pack_widget:
            frame.pack(fill="both", expand=True, padx=2, pady=2)
        self._apply_overlay(frame, node, scroll_bg, scroll_fg, child_font_size, child_font_style)
        return frame

    def close(self):
        if self.pending_job:
            try:
                self.window.after_cancel(self.pending_job)
            except tk.TclError:
                pass
        self.window.destroy()
