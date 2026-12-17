"""Fluent Slider range control with horizontal/vertical orientation, ticks, and snapping."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control, VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import ValueChangedEventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Orientation, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_float, validate_non_negative


class Slider(Control):
    """Fluent range slider supporting Minimum, Maximum, Value, ticks, and snapping."""

    minimum_property = DependencyProperty.register(
        "minimum", float, object, PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )
    maximum_property = DependencyProperty.register(
        "maximum", float, object, PropertyMetadata(default_value=100.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )
    value_property = DependencyProperty.register(
        "value",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            coerce_value_callback=lambda o, v: o._coerce_value(v),
            property_changed_callback=lambda o, a: o._on_value_changed(a.old_value, a.new_value),
            affects_render=True,
        ),
    )
    step_frequency_property = DependencyProperty.register(
        "step_frequency",
        float,
        object,
        PropertyMetadata(default_value=1.0, validate_value_callback=validate_non_negative),
    )
    tick_frequency_property = DependencyProperty.register(
        "tick_frequency",
        float,
        object,
        PropertyMetadata(default_value=0.0, validate_value_callback=validate_non_negative, affects_render=True),
    )
    tick_placement_property = DependencyProperty.register(
        "tick_placement",
        str,
        object,
        PropertyMetadata(
            default_value="bottom_right",
            coerce_value_callback=lambda _o, v: str(v or "bottom_right").lower(),
            affects_render=True,
        ),
    )
    is_snap_to_tick_enabled_property = DependencyProperty.register(
        "is_snap_to_tick_enabled",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    orientation_property = DependencyProperty.register(
        "orientation",
        Orientation,
        object,
        PropertyMetadata(
            default_value=Orientation.HORIZONTAL,
            coerce_value_callback=lambda _o, v: Orientation.coerce(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
    header_property = DependencyProperty.register(
        "header", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )

    minimum: float = minimum_property  # type: ignore[assignment]
    maximum: float = maximum_property  # type: ignore[assignment]
    value: float = value_property  # type: ignore[assignment]
    step_frequency: float = step_frequency_property  # type: ignore[assignment]
    tick_frequency: float = tick_frequency_property  # type: ignore[assignment]
    tick_placement: str = tick_placement_property  # type: ignore[assignment]
    is_snap_to_tick_enabled: bool = is_snap_to_tick_enabled_property  # type: ignore[assignment]
    orientation: Orientation = orientation_property  # type: ignore[assignment]
    header: str = header_property  # type: ignore[assignment]

    value_changed: Event[ValueChangedEventArgs] = Event()

    def __init__(
        self,
        minimum: float = 0.0,
        maximum: float = 100.0,
        value: float = 0.0,
        **kwargs: Any,
    ) -> None:
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        super().__init__(minimum=minimum, maximum=maximum, value=value, **kwargs)

    def _coerce_value(self, raw: Any) -> float:
        v = float(raw)
        lo, hi = self.minimum, self.maximum
        if hi < lo:
            hi = lo
        v = max(lo, min(hi, v))
        if self.is_snap_to_tick_enabled and self.tick_frequency > 0:
            steps = round((v - lo) / self.tick_frequency)
            v = max(lo, min(hi, lo + steps * self.tick_frequency))
        elif self.step_frequency > 0 and not math.isclose(self.step_frequency, 0.0):
            # Snap softly only if step_frequency > 0 when dragging/stepping; preserve explicit exact floats if needed
            pass
        return v

    def _on_value_changed(self, old_val: float, new_val: float) -> None:
        self.value_changed(
            ValueChangedEventArgs(source=self, original_source=self, old_value=old_val, new_value=new_val)
        )

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<B1-Motion>", self._on_drag_motion, add="+")
        return host

    def _on_drag_motion(self, event: Any) -> None:
        if self.is_enabled:
            self._update_value_from_pointer(float(event.x), float(event.y))

    def _handle_pointer_press(self, args: PointerEventArgs | None = None) -> None:
        super()._handle_pointer_press(args)
        if self.is_enabled and args is not None:
            self._update_value_from_pointer(args.position.x, args.position.y)

    def _update_value_from_pointer(self, px: float, py: float) -> None:
        header_h = 22.0 if self.header else 0.0
        pad = 12.0
        span_min = self.minimum
        span_max = max(span_min, self.maximum)
        if span_max == span_min:
            return
        if self.orientation == Orientation.HORIZONTAL:
            track_len = max(1.0, self.actual_width - pad * 2)
            ratio = max(0.0, min(1.0, (px - pad) / track_len))
        else:
            track_len = max(1.0, self.actual_height - header_h - pad * 2)
            ratio = max(0.0, min(1.0, 1.0 - (py - header_h - pad) / track_len))
        raw = span_min + ratio * (span_max - span_min)
        if self.step_frequency > 0 and not self.is_snap_to_tick_enabled:
            raw = span_min + round((raw - span_min) / self.step_frequency) * self.step_frequency
        self.value = raw

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not self.is_enabled:
            return
        step = self.step_frequency if self.step_frequency > 0 else 1.0
        if args.key in {"Right", "Up"}:
            self.value = self.value + step
            args.handled = True
        elif args.key in {"Left", "Down"}:
            self.value = self.value - step
            args.handled = True

    def measure_override(self, available_size: Size) -> Size:
        header_h = 22.0 if self.header else 0.0
        if self.orientation == Orientation.HORIZONTAL:
            return Size(200.0, header_h + 32.0)
        return Size(44.0, header_h + 180.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        parent_bg = resolve_parent_background(self)
        renderer.clear(canvas)
        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        geom = GeometryResolver.resolve("slider")
        header_h = 22.0 if self.header else 0.0
        if self.header:
            hdr_tok = TypographyTokenResolver.resolve("slider_header", self.font_family)
            renderer.draw_text_aligned(
                canvas,
                text=self.header,
                x=0,
                y=0,
                width=self.actual_width,
                height=header_h - 2,
                color=palette.text_primary if self.is_enabled else palette.text_disabled,
                font=make_tk_font(hdr_tok.font_family, hdr_tok.font_size, hdr_tok.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

        pad = 12.0
        span = max(1e-9, self.maximum - self.minimum)
        ratio = max(0.0, min(1.0, (self.value - self.minimum) / span))
        state = self.current_visual_state

        track_bg = palette.control_fill_disabled if not self.is_enabled else palette.control_border
        active_color = palette.accent_disabled if not self.is_enabled else (
            palette.accent_pressed if state == VisualState.PRESSED else (
                palette.accent_hover if state == VisualState.POINTER_OVER else palette.accent
            )
        )
        outer_thumb_r = geom.indicator_size / 2.0
        inner_thumb_r = 6.0 if state == VisualState.POINTER_OVER else (4.0 if state == VisualState.PRESSED else 5.0)
        track_h = geom.track_height
        track_r = track_h / 2.0

        if self.orientation == Orientation.HORIZONTAL:
            cy = header_h + (self.actual_height - header_h) / 2.0
            x1 = pad
            x2 = max(x1 + 4.0, self.actual_width - pad)
            tx = x1 + (x2 - x1) * ratio
            renderer.draw_rounded_rect(canvas, x1, cy - track_r, x2 - x1, track_h, radius=track_r, fill=track_bg, outline="")
            if tx > x1:
                renderer.draw_rounded_rect(canvas, x1, cy - track_r, tx - x1, track_h, radius=track_r, fill=active_color, outline="")
            if self.tick_frequency > 0 and self.maximum > self.minimum and self.tick_placement != "none":
                placement = self.tick_placement
                t = self.minimum
                while t <= self.maximum + 1e-6:
                    tr = (t - self.minimum) / span
                    tick_x = x1 + (x2 - x1) * tr
                    if placement in {"top_left", "outside"}:
                        canvas.create_line(tick_x, cy - 12.0, tick_x, cy - 8.0, fill=palette.text_secondary, tags=("fluent",))
                    if placement in {"bottom_right", "outside"}:
                        canvas.create_line(tick_x, cy + 8.0, tick_x, cy + 12.0, fill=palette.text_secondary, tags=("fluent",))
                    if placement == "inline":
                        canvas.create_line(tick_x, cy - 4.0, tick_x, cy + 4.0, fill=palette.text_secondary, tags=("fluent",))
                    t += self.tick_frequency
            cx, cy_t = tx, cy
        else:
            cx = self.actual_width / 2.0
            y1 = header_h + pad
            y2 = max(y1 + 4.0, self.actual_height - pad)
            ty = y2 - (y2 - y1) * ratio
            renderer.draw_rounded_rect(canvas, cx - 2.0, y1, 4.0, y2 - y1, radius=2.0, fill=track_bg, outline="")
            if y2 > ty:
                renderer.draw_rounded_rect(canvas, cx - 2.0, ty, 4.0, y2 - ty, radius=2.0, fill=active_color, outline="")
            if self.tick_frequency > 0 and self.maximum > self.minimum and self.tick_placement != "none":
                placement = self.tick_placement
                t = self.minimum
                while t <= self.maximum + 1e-6:
                    tr = (t - self.minimum) / span
                    tick_y = y2 - (y2 - y1) * tr
                    if placement in {"top_left", "outside"}:
                        canvas.create_line(cx - 12.0, tick_y, cx - 8.0, tick_y, fill=palette.text_secondary, tags=("fluent",))
                    if placement in {"bottom_right", "outside"}:
                        canvas.create_line(cx + 8.0, tick_y, cx + 12.0, tick_y, fill=palette.text_secondary, tags=("fluent",))
                    if placement == "inline":
                        canvas.create_line(cx - 4.0, tick_y, cx + 4.0, tick_y, fill=palette.text_secondary, tags=("fluent",))
                    t += self.tick_frequency
            cy_t = ty

        canvas.create_oval(
            cx - outer_thumb_r, cy_t - outer_thumb_r, cx + outer_thumb_r, cy_t + outer_thumb_r,
            fill=palette.surface, outline=palette.control_border, width=1.0, tags=("fluent",),
        )
        canvas.create_oval(
            cx - inner_thumb_r, cy_t - inner_thumb_r, cx + inner_thumb_r, cy_t + inner_thumb_r,
            fill=active_color, outline="", tags=("fluent",),
        )


for _attr_val in Slider.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Slider
        DependencyProperty._registry[(Slider, _attr_val.name)] = _attr_val
