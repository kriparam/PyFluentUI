"""Viewbox container scaling a single child element according to Stretch and StretchDirection."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.core.control import ContentControl
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.utilities.geometry import Rect, Size, Stretch, StretchDirection


class Viewbox(ContentControl):
    """Scales its child element to fit available bounds."""

    stretch_property = DependencyProperty.register(
        "stretch",
        Stretch,
        object,
        PropertyMetadata(
            default_value=Stretch.UNIFORM,
            coerce_value_callback=lambda _o, v: Stretch.coerce(v),
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    stretch_direction_property = DependencyProperty.register(
        "stretch_direction",
        StretchDirection,
        object,
        PropertyMetadata(
            default_value=StretchDirection.BOTH,
            coerce_value_callback=lambda _o, v: StretchDirection.coerce(v),
            affects_measure=True,
            affects_arrange=True,
        ),
    )

    stretch: Stretch = stretch_property  # type: ignore[assignment]
    stretch_direction: StretchDirection = stretch_direction_property  # type: ignore[assignment]

    def __init__(self, child: FrameworkElement | None = None, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        super().__init__(content=child, **kwargs)

    def _compute_scale(self, avail: Size, child_size: Size) -> tuple[float, float]:
        if child_size.width <= 0 or child_size.height <= 0 or self.stretch == Stretch.NONE:
            return 1.0, 1.0
        sx = avail.width / child_size.width if not math.isinf(avail.width) else 1.0
        sy = avail.height / child_size.height if not math.isinf(avail.height) else 1.0
        if self.stretch == Stretch.UNIFORM:
            s = min(sx, sy)
            sx = sy = s
        elif self.stretch == Stretch.UNIFORM_TO_FILL:
            s = max(sx, sy)
            sx = sy = s

        if self.stretch_direction == StretchDirection.UP_ONLY:
            sx = max(1.0, sx)
            sy = max(1.0, sy)
        elif self.stretch_direction == StretchDirection.DOWN_ONLY:
            sx = min(1.0, sx)
            sy = min(1.0, sy)
        return sx, sy

    def measure_override(self, available_size: Size) -> Size:
        if not isinstance(self.content, FrameworkElement):
            return Size(0.0, 0.0)
        desired = self.content.measure(Size(math.inf, math.inf))
        sx, sy = self._compute_scale(available_size, desired)
        return Size(desired.width * sx, desired.height * sy)

    def arrange_override(self, final_size: Size) -> Size:
        if isinstance(self.content, FrameworkElement):
            desired = self.content.desired_size
            sx, sy = self._compute_scale(final_size, desired)
            w = desired.width * sx
            h = desired.height * sy
            x = (final_size.width - w) / 2.0
            y = (final_size.height - h) / 2.0
            self.content.arrange(Rect(max(0.0, x), max(0.0, y), w, h), ignore_explicit_size=True)
        return final_size


for _attr_val in Viewbox.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Viewbox
        DependencyProperty._registry[(Viewbox, _attr_val.name)] = _attr_val
