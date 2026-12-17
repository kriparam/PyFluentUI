"""StackPanel layout container arranging children linearly."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.layout.panel import Panel
from pyfluentui.utilities.geometry import Orientation, Rect, Size, Visibility
from pyfluentui.utilities.validation import validate_non_negative


class StackPanel(Panel):
    """Arranges child elements into a single vertical or horizontal line."""

    orientation_property = DependencyProperty.register(
        "orientation",
        Orientation,
        object,
        PropertyMetadata(
            default_value=Orientation.VERTICAL,
            coerce_value_callback=lambda _o, v: Orientation.coerce(v),
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    spacing_property = DependencyProperty.register(
        "spacing",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            validate_value_callback=validate_non_negative,
            affects_measure=True,
            affects_arrange=True,
        ),
    )

    orientation: Orientation = orientation_property  # type: ignore[assignment]
    spacing: float = spacing_property  # type: ignore[assignment]

    def __init__(
        self,
        orientation: Orientation | str = Orientation.VERTICAL,
        spacing: float = 0.0,
        **kwargs: Any,
    ) -> None:
        super().__init__(orientation=orientation, spacing=spacing, **kwargs)

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        inner_avail_w = max(0.0, available_size.width - pad.horizontal) if not math.isinf(available_size.width) else math.inf
        inner_avail_h = max(0.0, available_size.height - pad.vertical) if not math.isinf(available_size.height) else math.inf

        visible_children = [c for c in self._children if c.visibility != Visibility.COLLAPSED]
        total_w = 0.0
        total_h = 0.0

        if self.orientation == Orientation.VERTICAL:
            child_constraint = Size(inner_avail_w, math.inf)
            for idx, child in enumerate(visible_children):
                desired = child.measure(child_constraint)
                total_w = max(total_w, desired.width)
                total_h += desired.height
                if idx > 0:
                    total_h += self.spacing
        else:
            child_constraint = Size(math.inf, inner_avail_h)
            for idx, child in enumerate(visible_children):
                desired = child.measure(child_constraint)
                total_h = max(total_h, desired.height)
                total_w += desired.width
                if idx > 0:
                    total_w += self.spacing

        return Size(total_w + pad.horizontal, total_h + pad.vertical)

    def arrange_override(self, final_size: Size) -> Size:
        pad = self.padding
        inner_w = max(0.0, final_size.width - pad.horizontal)
        inner_h = max(0.0, final_size.height - pad.vertical)
        offset = 0.0
        visible_idx = 0

        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.arrange(Rect(0.0, 0.0, 0.0, 0.0))
                continue
            if visible_idx > 0:
                offset += self.spacing
            desired = child.desired_size
            if self.orientation == Orientation.VERTICAL:
                child_rect = Rect(pad.left, pad.top + offset, inner_w, desired.height)
                offset += desired.height
            else:
                child_rect = Rect(pad.left + offset, pad.top, desired.width, inner_h)
                offset += desired.width
            child.arrange(child_rect)
            visible_idx += 1

        return final_size


for _attr_val in StackPanel.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = StackPanel
        DependencyProperty._registry[(StackPanel, _attr_val.name)] = _attr_val
