"""Fluent ProgressBar control supporting determinate and indeterminate states."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Orientation, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_float


class ProgressBar(Control):
    """Fluent horizontal or vertical progress indicator bar."""

    minimum_property = DependencyProperty.register(
        "minimum", float, object, PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )
    maximum_property = DependencyProperty.register(
        "maximum", float, object, PropertyMetadata(default_value=100.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )
    value_property = DependencyProperty.register(
        "value", float, object, PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )
    is_indeterminate_property = DependencyProperty.register(
        "is_indeterminate",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_indeterminate_changed(a.new_value),
            affects_render=True,
        ),
    )
    show_progress_text_property = DependencyProperty.register(
        "show_progress_text",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_measure=True, affects_render=True),
    )
    orientation_property = DependencyProperty.register(
        "orientation",
        Orientation,
        object,
        PropertyMetadata(default_value=Orientation.HORIZONTAL, coerce_value_callback=lambda _o, v: Orientation.coerce(v), affects_measure=True, affects_render=True),
    )
    show_error_property = DependencyProperty.register(
        "show_error",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )
    show_paused_property = DependencyProperty.register(
        "show_paused",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )

    minimum: float = minimum_property  # type: ignore[assignment]
    maximum: float = maximum_property  # type: ignore[assignment]
    value: float = value_property  # type: ignore[assignment]
    is_indeterminate: bool = is_indeterminate_property  # type: ignore[assignment]
    show_progress_text: bool = show_progress_text_property  # type: ignore[assignment]
    orientation: Orientation = orientation_property  # type: ignore[assignment]
    show_error: bool = show_error_property  # type: ignore[assignment]
    show_paused: bool = show_paused_property  # type: ignore[assignment]

    def __init__(self, value: float = 0.0, maximum: float = 100.0, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        self._anim_phase = 0.0
        self._anim_token: Any = None
        super().__init__(maximum=maximum, value=value, **kwargs)

    def _on_indeterminate_changed(self, active: bool) -> None:
        if active:
            self._start_anim()
        else:
            self._stop_anim()

    def on_loaded(self) -> None:
        if self.is_indeterminate:
            self._start_anim()

    def on_unloaded(self) -> None:
        self._stop_anim()

    def _start_anim(self) -> None:
        if self._backend is None or self._anim_token is not None:
            return
        self._tick_anim()

    def _tick_anim(self) -> None:
        if not self.is_indeterminate or self._backend is None or not self.is_loaded:
            self._anim_token = None
            return
        if not self.show_paused and not self.show_error:
            self._anim_phase = (self._anim_phase + 0.04) % 1.4
            self.render()
        self._anim_token = self._backend.invoke_after(33, self._tick_anim)

    def _stop_anim(self) -> None:
        if self._anim_token is not None and self._backend is not None:
            self._backend.cancel_scheduled(self._anim_token)
            self._anim_token = None

    def measure_override(self, available_size: Size) -> Size:
        if self.orientation == Orientation.HORIZONTAL:
            return Size(200.0, 24.0 if self.show_progress_text else 8.0)
        return Size(12.0, 160.0)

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

        if not self.is_enabled:
            fill_color = palette.accent_disabled
        elif self.show_error:
            fill_color = palette.system_error
        elif self.show_paused:
            fill_color = palette.system_warning
        else:
            fill_color = palette.accent
        track_color = palette.control_border

        geom = GeometryResolver.resolve("progress_bar")
        lbl_tok = TypographyTokenResolver.resolve("progress_label", self.font_family)
        bar_h = geom.track_height
        bar_r = bar_h / 2.0
        usable_w = max(1.0, self.actual_width - 1.0)
        if self.orientation == Orientation.HORIZONTAL:
            by = (self.actual_height - bar_h) / 2.0 if not self.show_progress_text else self.actual_height - 5.0
            renderer.draw_rounded_rect(canvas, 0.0, by, usable_w, bar_h, radius=bar_r, fill=track_color, outline="")
            if self.is_indeterminate:
                seg_w = max(24.0, usable_w * 0.35)
                sx = (self._anim_phase * (usable_w + seg_w)) - seg_w
                x1 = max(0.0, sx)
                x2 = min(usable_w, sx + seg_w)
                if x2 > x1:
                    renderer.draw_rounded_rect(canvas, x1, by, x2 - x1, bar_h, radius=bar_r, fill=fill_color, outline="")
            else:
                span = max(1e-9, self.maximum - self.minimum)
                ratio = max(0.0, min(1.0, (self.value - self.minimum) / span))
                fw = usable_w * ratio
                if fw > 0:
                    renderer.draw_rounded_rect(canvas, 0.0, by, fw, bar_h, radius=bar_r, fill=fill_color, outline="")
                if self.show_progress_text:
                    pct = int(round(ratio * 100))
                    renderer.draw_text_aligned(
                        canvas, f"{pct}%", 0.0, 0.0, usable_w, max(12.0, by - 2.0),
                        color=palette.text_secondary, font=make_tk_font(lbl_tok.font_family, lbl_tok.font_size, lbl_tok.font_weight),
                        h_align=HorizontalAlignment.RIGHT, v_align=VerticalAlignment.CENTER,
                    )
        else:
            bar_w = 4.0
            bx = (self.actual_width - bar_w) / 2.0
            renderer.draw_rounded_rect(canvas, bx, 0.0, bar_w, self.actual_height, radius=2.0, fill=track_color, outline="")
            span = max(1e-9, self.maximum - self.minimum)
            ratio = max(0.0, min(1.0, (self.value - self.minimum) / span))
            fh = self.actual_height * ratio
            if fh > 0:
                renderer.draw_rounded_rect(canvas, bx, self.actual_height - fh, bar_w, fh, radius=2.0, fill=fill_color, outline="")


for _attr_val in ProgressBar.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ProgressBar
        DependencyProperty._registry[(ProgressBar, _attr_val.name)] = _attr_val
