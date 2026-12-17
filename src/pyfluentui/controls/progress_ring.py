"""Fluent ProgressRing circular loading indicator control."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.utilities.geometry import Size
from pyfluentui.utilities.validation import coerce_bool, coerce_float


class ProgressRing(Control):
    """Fluent circular progress ring supporting active indeterminate and determinate modes."""

    is_active_property = DependencyProperty.register(
        "is_active",
        bool,
        object,
        PropertyMetadata(
            default_value=True,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_active_changed(a.new_value),
            affects_render=True,
        ),
    )
    is_indeterminate_property = DependencyProperty.register(
        "is_indeterminate",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )
    minimum_property = DependencyProperty.register(
        "minimum", float, object, PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )
    maximum_property = DependencyProperty.register(
        "maximum", float, object, PropertyMetadata(default_value=100.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )
    value_property = DependencyProperty.register(
        "value", float, object, PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True)
    )

    is_active: bool = is_active_property  # type: ignore[assignment]
    is_indeterminate: bool = is_indeterminate_property  # type: ignore[assignment]
    minimum: float = minimum_property  # type: ignore[assignment]
    maximum: float = maximum_property  # type: ignore[assignment]
    value: float = value_property  # type: ignore[assignment]

    def __init__(self, is_active: bool = True, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        if "width" not in kwargs:
            kwargs["width"] = 32.0
        if "height" not in kwargs:
            kwargs["height"] = 32.0
        self._angle = 0.0
        self._anim_token: Any = None
        super().__init__(is_active=is_active, **kwargs)

    def _on_active_changed(self, active: bool) -> None:
        if active and self.is_indeterminate:
            self._start_anim()
        else:
            self._stop_anim()

    def on_loaded(self) -> None:
        if self.is_active and self.is_indeterminate:
            self._start_anim()

    def on_unloaded(self) -> None:
        self._stop_anim()

    def _start_anim(self) -> None:
        if self._backend is None or self._anim_token is not None:
            return
        self._tick()

    def _tick(self) -> None:
        if not (self.is_active and self.is_indeterminate and self._backend is not None and self.is_loaded):
            self._anim_token = None
            return
        self._angle = (self._angle - 14.0) % 360.0
        self.render()
        self._anim_token = self._backend.invoke_after(33, self._tick)

    def _stop_anim(self) -> None:
        if self._anim_token is not None and self._backend is not None:
            self._backend.cancel_scheduled(self._anim_token)
            self._anim_token = None

    def measure_override(self, available_size: Size) -> Size:
        return Size(32.0, 32.0)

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

        if not self.is_active:
            return

        geom = GeometryResolver.resolve("progress_ring")
        size = min(self.actual_width, self.actual_height)
        if size <= 4:
            return
        stroke_w = max(2.5, min(4.5, geom.border_thickness.left * (size / geom.default_height)))
        pad = stroke_w / 2.0 + 1.5
        cx = self.actual_width / 2.0
        cy = self.actual_height / 2.0
        r = size / 2.0 - pad

        # Background ring track
        canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            outline=palette.control_border, width=stroke_w, tags=("fluent",),
        )
        accent = palette.accent if self.is_enabled else palette.accent_disabled
        if self.is_indeterminate:
            canvas.create_arc(
                cx - r, cy - r, cx + r, cy + r,
                start=self._angle, extent=110, style="arc",
                outline=accent, width=stroke_w, tags=("fluent",),
            )
        else:
            span = max(1e-9, self.maximum - self.minimum)
            ratio = max(0.0, min(1.0, (self.value - self.minimum) / span))
            extent = -359.9 * ratio
            if abs(extent) > 0.5:
                canvas.create_arc(
                    cx - r, cy - r, cx + r, cy + r,
                    start=90, extent=extent, style="arc",
                    outline=accent, width=stroke_w, tags=("fluent",),
                )


for _attr_val in ProgressRing.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ProgressRing
        DependencyProperty._registry[(ProgressRing, _attr_val.name)] = _attr_val
