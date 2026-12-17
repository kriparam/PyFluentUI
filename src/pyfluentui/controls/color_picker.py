"""Fluent ColorPicker control with HSV spectrum, hue slider, and hex preview."""

from __future__ import annotations

import colorsys
from dataclasses import dataclass
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment
from pyfluentui.utilities.helpers import format_hex_color, parse_hex_color


@dataclass(slots=True)
class ColorChangedEventArgs(EventArgs):
    """Arguments emitted when ColorPicker color changes."""

    old_color: str
    new_color: str


class ColorPicker(Control):
    """Fluent HSV color picker with interactive hue bar, spectrum grid, and hex readout."""

    color_property = DependencyProperty.register(
        "color",
        str,
        object,
        PropertyMetadata(
            default_value="#0067c0",
            property_changed_callback=lambda o, a: o._on_color_changed(a.old_value, a.new_value),
            affects_render=True,
        ),
    )

    color: str = color_property  # type: ignore[assignment]
    color_changed: Event[ColorChangedEventArgs] = Event()

    def __init__(self, color: str = "#0067c0", **kwargs: Any) -> None:
        self._hue: float = 0.58
        self._sat: float = 1.0
        self._val: float = 0.75
        self._spectrum_rect = Rect(12.0, 12.0, 180.0, 140.0)
        self._hue_rect = Rect(204.0, 12.0, 22.0, 140.0)
        super().__init__(color=color, **kwargs)
        self._sync_hsv_from_hex(self.color)

    def _sync_hsv_from_hex(self, hex_color: str) -> None:
        try:
            r, g, b, _ = parse_hex_color(hex_color)
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            self._hue, self._sat, self._val = h, s, v
        except Exception:
            pass

    def _on_color_changed(self, old_c: str, new_c: str) -> None:
        self._sync_hsv_from_hex(new_c)
        self.color_changed(ColorChangedEventArgs(old_color=old_c, new_color=new_c))

    def set_hsv(self, h: float, s: float, v: float) -> None:
        self._hue = max(0.0, min(1.0, h))
        self._sat = max(0.0, min(1.0, s))
        self._val = max(0.0, min(1.0, v))
        r, g, b = colorsys.hsv_to_rgb(self._hue, self._sat, self._val)
        self.color = format_hex_color(int(r * 255), int(g * 255), int(b * 255))

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<B1-Motion>", lambda ev: self._pick_at(float(ev.x), float(ev.y)), add="+")
        return host

    def _handle_pointer_press(self, args: PointerEventArgs | None = None) -> None:
        super()._handle_pointer_press(args)
        if args is not None and self.is_enabled:
            self._pick_at(args.position.x, args.position.y)

    def _pick_at(self, px: float, py: float) -> None:
        sr = self._spectrum_rect
        hr = self._hue_rect
        if sr.left <= px <= sr.right and sr.top <= py <= sr.bottom:
            s = (px - sr.left) / max(1.0, sr.width)
            v = 1.0 - (py - sr.top) / max(1.0, sr.height)
            self.set_hsv(self._hue, s, v)
        elif hr.left <= px <= hr.right and hr.top <= py <= hr.bottom:
            h = (py - hr.top) / max(1.0, hr.height)
            self.set_hsv(h, self._sat, self._val)

    def measure_override(self, available_size: Size) -> Size:
        return Size(260.0, 200.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=6.0, fill=palette.layer_alt, outline=palette.border, outline_width=1.0,
        )

        sr = Rect(12.0, 12.0, max(100.0, self.actual_width - 74.0), max(80.0, self.actual_height - 56.0))
        hr = Rect(sr.right + 12.0, 12.0, 22.0, sr.height)
        self._spectrum_rect = sr
        self._hue_rect = hr

        # Draw quantized 12x10 HSV grid for crisp responsive Canvas rendering
        cols, rows = 14, 10
        cw = sr.width / cols
        rh = sr.height / rows
        for r_i in range(rows):
            v = 1.0 - r_i / (rows - 1)
            for c_i in range(cols):
                s = c_i / (cols - 1)
                rr, gg, bb = colorsys.hsv_to_rgb(self._hue, s, v)
                canvas.create_rectangle(
                    sr.x + c_i * cw, sr.y + r_i * rh,
                    sr.x + (c_i + 1) * cw + 0.5, sr.y + (r_i + 1) * rh + 0.5,
                    fill=format_hex_color(int(rr * 255), int(gg * 255), int(bb * 255)),
                    outline="", tags=("fluent",),
                )

        # Draw hue spectrum strip
        h_steps = 24
        hh = hr.height / h_steps
        for i in range(h_steps):
            rr, gg, bb = colorsys.hsv_to_rgb(i / h_steps, 1.0, 1.0)
            canvas.create_rectangle(
                hr.x, hr.y + i * hh, hr.right, hr.y + (i + 1) * hh + 0.5,
                fill=format_hex_color(int(rr * 255), int(gg * 255), int(bb * 255)),
                outline="", tags=("fluent",),
            )

        # Active indicators
        sx = sr.x + self._sat * sr.width
        sy = sr.y + (1.0 - self._val) * sr.height
        canvas.create_oval(sx - 6, sy - 6, sx + 6, sy + 6, outline="#ffffff", width=2, tags=("fluent",))
        hy = hr.y + self._hue * hr.height
        canvas.create_rectangle(hr.x - 2, hy - 2, hr.right + 2, hy + 2, outline=palette.text_primary, width=2, tags=("fluent",))

        # Swatch & Hex label
        sw_y = sr.bottom + 12.0
        renderer.draw_rounded_rect(canvas, 12.0, sw_y, 32.0, 24.0, radius=4.0, fill=self.color, outline=palette.border, outline_width=1.0)
        renderer.draw_text_aligned(
            canvas, self.color.upper(), 54.0, sw_y, 120.0, 24.0,
            color=palette.text_primary, font=make_tk_font(self.font_family, 13, "semibold"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
        )


for _attr_val in ColorPicker.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ColorPicker
        DependencyProperty._registry[(ColorPicker, _attr_val.name)] = _attr_val
