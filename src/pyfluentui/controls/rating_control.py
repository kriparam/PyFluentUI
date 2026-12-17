"""Fluent RatingControl star rating input control."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import ValueChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_float, coerce_int


class RatingControl(Control):
    """Interactive 5-star (configurable MaxRating) Fluent rating control."""

    value_property = DependencyProperty.register(
        "value",
        float,
        object,
        PropertyMetadata(
            default_value=-1.0,
            coerce_value_callback=lambda o, v: o._coerce_rating(v),
            property_changed_callback=lambda o, a: o.value_changed(
                ValueChangedEventArgs(source=o, original_source=o, old_value=a.old_value, new_value=a.new_value)
            ),
            affects_render=True,
        ),
    )
    max_rating_property = DependencyProperty.register(
        "max_rating",
        int,
        object,
        PropertyMetadata(default_value=5, coerce_value_callback=lambda _o, v: max(1, coerce_int(v)), affects_measure=True, affects_render=True),
    )
    is_read_only_property = DependencyProperty.register(
        "is_read_only", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v))
    )
    is_clear_enabled_property = DependencyProperty.register(
        "is_clear_enabled", bool, object, PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v))
    )
    caption_property = DependencyProperty.register(
        "caption", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )

    value: float = value_property  # type: ignore[assignment]
    max_rating: int = max_rating_property  # type: ignore[assignment]
    is_read_only: bool = is_read_only_property  # type: ignore[assignment]
    is_clear_enabled: bool = is_clear_enabled_property  # type: ignore[assignment]
    caption: str = caption_property  # type: ignore[assignment]

    value_changed: Event[ValueChangedEventArgs] = Event()

    STAR_PITCH = 28.0

    def __init__(self, value: float = -1.0, max_rating: int = 5, **kwargs: Any) -> None:
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._hover_star: int = -1
        super().__init__(max_rating=max_rating, value=value, **kwargs)

    def _coerce_rating(self, raw: Any) -> float:
        v = coerce_float(raw)
        if v < 0:
            return -1.0
        return max(0.0, min(float(self.max_rating), v))

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<Motion>", self._on_motion, add="+")
            host.native.bind("<Leave>", lambda _e: self._clear_hover(), add="+")
        return host

    def _on_motion(self, ev: Any) -> None:
        if self.is_read_only or not self.is_enabled:
            return
        idx = int(ev.x // self.STAR_PITCH) + 1
        star = idx if 1 <= idx <= self.max_rating else -1
        if star != self._hover_star:
            self._hover_star = star
            self.render()

    def _clear_hover(self) -> None:
        if self._hover_star != -1:
            self._hover_star = -1
            self.render()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and not self.is_read_only and self.is_enabled:
            star = int(args.position.x // self.STAR_PITCH) + 1
            if 1 <= star <= self.max_rating:
                if self.is_clear_enabled and self.value == float(star):
                    self.value = -1.0
                else:
                    self.value = float(star)

    def measure_override(self, available_size: Size) -> Size:
        w = self.max_rating * self.STAR_PITCH + (80.0 if self.caption else 8.0)
        return Size(w, 32.0)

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

        active_val = float(self._hover_star) if self._hover_star > 0 else self.value
        star_pts = (12, 3, 14.7, 9, 21, 9.6, 16.2, 14, 17.6, 20.5, 12, 17.1, 6.4, 20.5, 7.8, 14, 3, 9.6, 9.3, 9)
        for i in range(1, self.max_rating + 1):
            filled = active_val >= i
            color = (palette.accent if filled else palette.text_secondary) if self.is_enabled else palette.text_disabled
            ox = (i - 1) * self.STAR_PITCH + 3.0
            oy = (self.actual_height - 20.0) / 2.0
            scale = 20.0 / 24.0
            pts = [ox + star_pts[j] * scale if j % 2 == 0 else oy + star_pts[j] * scale for j in range(len(star_pts))]
            canvas.create_polygon(
                *pts,
                fill=color if filled else "",
                outline=color,
                width=1.5,
                tags=("fluent",),
            )
        if self.caption:
            x0 = self.max_rating * self.STAR_PITCH + 6.0
            renderer.draw_text_aligned(
                canvas, self.caption, x0, 0.0, max(0.0, self.actual_width - x0), self.actual_height,
                color=palette.text_secondary, font=make_tk_font(self.font_family, 12, "normal"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )


for _attr_val in RatingControl.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = RatingControl
        DependencyProperty._registry[(RatingControl, _attr_val.name)] = _attr_val
