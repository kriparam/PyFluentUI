"""Fluent Separator divider line control."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.utilities.geometry import Orientation, Size
from pyfluentui.utilities.validation import validate_positive


class Separator(Control):
    """Fluent horizontal or vertical divider hairline."""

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
    thickness_property = DependencyProperty.register(
        "thickness",
        float,
        object,
        PropertyMetadata(default_value=1.0, validate_value_callback=validate_positive, affects_measure=True, affects_render=True),
    )

    orientation: Orientation = orientation_property  # type: ignore[assignment]
    thickness: float = thickness_property  # type: ignore[assignment]

    def __init__(self, orientation: Orientation | str = Orientation.HORIZONTAL, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        super().__init__(orientation=orientation, **kwargs)

    def measure_override(self, available_size: Size) -> Size:
        if self.orientation == Orientation.HORIZONTAL:
            return Size(1.0, max(1.0, self.thickness))
        return Size(max(1.0, self.thickness), 1.0)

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
        color = resolve_brush_color(self.foreground, palette.divider)
        if self.orientation == Orientation.HORIZONTAL:
            y = self.actual_height / 2.0
            canvas.create_line(0.0, y, self.actual_width, y, fill=color, width=self.thickness, tags=("fluent",))
        else:
            x = self.actual_width / 2.0
            canvas.create_line(x, 0.0, x, self.actual_height, fill=color, width=self.thickness, tags=("fluent",))


for _attr_val in Separator.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Separator
        DependencyProperty._registry[(Separator, _attr_val.name)] = _attr_val
