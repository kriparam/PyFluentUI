"""WrapPanel layout container flowing children across lines."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.layout.panel import Panel
from pyfluentui.utilities.geometry import Orientation, Rect, Size, Visibility
from pyfluentui.utilities.validation import validate_non_negative


class WrapPanel(Panel):
    """Positions children sequentially and wraps onto new lines when bounds are reached."""

    orientation_property = DependencyProperty.register(
        "orientation",
        Orientation,
        object,
        PropertyMetadata(
            default_value=Orientation.HORIZONTAL,
            coerce_value_callback=lambda _o, v: Orientation.coerce(v),
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    item_spacing_property = DependencyProperty.register(
        "item_spacing",
        float,
        object,
        PropertyMetadata(default_value=0.0, validate_value_callback=validate_non_negative, affects_measure=True, affects_arrange=True),
    )
    line_spacing_property = DependencyProperty.register(
        "line_spacing",
        float,
        object,
        PropertyMetadata(default_value=0.0, validate_value_callback=validate_non_negative, affects_measure=True, affects_arrange=True),
    )

    orientation: Orientation = orientation_property  # type: ignore[assignment]
    item_spacing: float = item_spacing_property  # type: ignore[assignment]
    line_spacing: float = line_spacing_property  # type: ignore[assignment]

    def __init__(
        self,
        orientation: Orientation | str = Orientation.HORIZONTAL,
        item_spacing: float = 0.0,
        line_spacing: float = 0.0,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            orientation=orientation,
            item_spacing=item_spacing,
            line_spacing=line_spacing,
            **kwargs,
        )

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        avail_w = max(0.0, available_size.width - pad.horizontal) if not math.isinf(available_size.width) else math.inf
        avail_h = max(0.0, available_size.height - pad.vertical) if not math.isinf(available_size.height) else math.inf
        limit = avail_w if self.orientation == Orientation.HORIZONTAL else avail_h

        cur_line_u = 0.0
        cur_line_v = 0.0
        total_u = 0.0
        total_v = 0.0
        line_count = 0

        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.measure(Size(0.0, 0.0))
                continue
            desired = child.measure(Size(avail_w, avail_h))
            cu = desired.width if self.orientation == Orientation.HORIZONTAL else desired.height
            cv = desired.height if self.orientation == Orientation.HORIZONTAL else desired.width

            step = cu if cur_line_u == 0.0 else cu + self.item_spacing
            if cur_line_u > 0.0 and cur_line_u + step > limit:
                total_u = max(total_u, cur_line_u)
                total_v += cur_line_v + (self.line_spacing if line_count > 0 else 0.0)
                line_count += 1
                cur_line_u = cu
                cur_line_v = cv
            else:
                cur_line_u += step
                cur_line_v = max(cur_line_v, cv)

        if cur_line_u > 0.0 or cur_line_v > 0.0:
            total_u = max(total_u, cur_line_u)
            total_v += cur_line_v + (self.line_spacing if line_count > 0 else 0.0)

        if self.orientation == Orientation.HORIZONTAL:
            return Size(total_u + pad.horizontal, total_v + pad.vertical)
        return Size(total_v + pad.horizontal, total_u + pad.vertical)

    def arrange_override(self, final_size: Size) -> Size:
        pad = self.padding
        inner_w = max(0.0, final_size.width - pad.horizontal)
        inner_h = max(0.0, final_size.height - pad.vertical)
        limit = inner_w if self.orientation == Orientation.HORIZONTAL else inner_h

        u = 0.0
        v = 0.0
        line_thickness = 0.0

        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.arrange(Rect(0.0, 0.0, 0.0, 0.0))
                continue
            desired = child.desired_size
            cu = desired.width if self.orientation == Orientation.HORIZONTAL else desired.height
            cv = desired.height if self.orientation == Orientation.HORIZONTAL else desired.width

            if u > 0.0 and u + cu > limit:
                v += line_thickness + self.line_spacing
                u = 0.0
                line_thickness = 0.0

            if self.orientation == Orientation.HORIZONTAL:
                child.arrange(Rect(pad.left + u, pad.top + v, desired.width, desired.height))
            else:
                child.arrange(Rect(pad.left + v, pad.top + u, desired.width, desired.height))

            u += cu + self.item_spacing
            line_thickness = max(line_thickness, cv)

        return final_size


for _attr_val in WrapPanel.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = WrapPanel
        DependencyProperty._registry[(WrapPanel, _attr_val.name)] = _attr_val
