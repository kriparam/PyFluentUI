"""Fluent ScrollBar control with slim pill thumb and drag interaction."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control, VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import ValueChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.utilities.geometry import Orientation, Size
from pyfluentui.utilities.validation import coerce_float, validate_positive


class ScrollBar(Control):
    """Fluent slim ScrollBar supporting Vertical and Horizontal orientations."""

    orientation_property = DependencyProperty.register(
        "orientation",
        Orientation,
        object,
        PropertyMetadata(
            default_value=Orientation.VERTICAL,
            coerce_value_callback=lambda _o, v: Orientation.coerce(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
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
            coerce_value_callback=lambda o, v: max(o.minimum, min(o.maximum, float(v))),
            property_changed_callback=lambda o, a: o.value_changed(
                ValueChangedEventArgs(source=o, original_source=o, old_value=a.old_value, new_value=a.new_value)
            ),
            affects_render=True,
        ),
    )
    viewport_size_property = DependencyProperty.register(
        "viewport_size", float, object, PropertyMetadata(default_value=20.0, validate_value_callback=validate_positive, affects_render=True)
    )

    orientation: Orientation = orientation_property  # type: ignore[assignment]
    minimum: float = minimum_property  # type: ignore[assignment]
    maximum: float = maximum_property  # type: ignore[assignment]
    value: float = value_property  # type: ignore[assignment]
    viewport_size: float = viewport_size_property  # type: ignore[assignment]

    value_changed: Event[ValueChangedEventArgs] = Event()

    def __init__(self, orientation: Orientation | str = Orientation.VERTICAL, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        super().__init__(orientation=orientation, **kwargs)

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<B1-Motion>", lambda ev: self._update_from_point(float(ev.x), float(ev.y)), add="+")
        return host

    def _handle_pointer_press(self, args: PointerEventArgs | None = None) -> None:
        super()._handle_pointer_press(args)
        if args is not None and self.is_enabled:
            self._update_from_point(args.position.x, args.position.y)

    def _update_from_point(self, px: float, py: float) -> None:
        span = self.maximum - self.minimum
        if span <= 0:
            return
        if self.orientation == Orientation.VERTICAL:
            ratio = max(0.0, min(1.0, py / max(1.0, self.actual_height)))
        else:
            ratio = max(0.0, min(1.0, px / max(1.0, self.actual_width)))
        self.value = self.minimum + ratio * span

    def measure_override(self, available_size: Size) -> Size:
        if self.orientation == Orientation.VERTICAL:
            return Size(12.0, 120.0)
        return Size(120.0, 12.0)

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

        span = max(0.0, self.maximum - self.minimum)
        total = span + self.viewport_size
        thumb_frac = min(1.0, self.viewport_size / max(1.0, total))
        pos_frac = (self.value - self.minimum) / max(1e-9, span) if span > 0 else 0.0
        state = self.current_visual_state
        expanded = state in {VisualState.POINTER_OVER, VisualState.PRESSED}
        thumb_color = palette.text_secondary if expanded else palette.control_elevation_border

        if self.orientation == Orientation.VERTICAL:
            thickness = 6.0 if expanded else 3.0
            tx = (self.actual_width - thickness) / 2.0
            th = max(20.0, self.actual_height * thumb_frac)
            ty = (self.actual_height - th) * pos_frac
            renderer.draw_rounded_rect(canvas, tx, ty, thickness, th, radius=thickness / 2.0, fill=thumb_color, outline="")
        else:
            thickness = 6.0 if expanded else 3.0
            ty = (self.actual_height - thickness) / 2.0
            tw = max(20.0, self.actual_width * thumb_frac)
            tx = (self.actual_width - tw) * pos_frac
            renderer.draw_rounded_rect(canvas, tx, ty, tw, thickness, radius=thickness / 2.0, fill=thumb_color, outline="")


for _attr_val in ScrollBar.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ScrollBar
        DependencyProperty._registry[(ScrollBar, _attr_val.name)] = _attr_val
