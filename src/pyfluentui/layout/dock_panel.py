"""DockPanel layout container docking children to Left, Top, Right, or Bottom edges."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.layout.panel import Panel
from pyfluentui.utilities.geometry import Dock, Rect, Size, Visibility
from pyfluentui.utilities.validation import coerce_bool


class DockPanel(Panel):
    """Docks children to outer edges and optionally fills remaining space with the last child."""

    dock_property = DependencyProperty.register_attached(
        "dock",
        Dock,
        object,
        PropertyMetadata(default_value=Dock.LEFT, coerce_value_callback=lambda _o, v: Dock.coerce(v)),
    )
    last_child_fill_property = DependencyProperty.register(
        "last_child_fill",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_arrange=True),
    )

    last_child_fill: bool = last_child_fill_property  # type: ignore[assignment]

    def __init__(self, last_child_fill: bool = True, **kwargs: Any) -> None:
        super().__init__(last_child_fill=last_child_fill, **kwargs)

    @staticmethod
    def set_dock(element: FrameworkElement, dock: Dock | str) -> None:
        element.set_attached_value("DockPanel.dock", Dock.coerce(dock))

    @staticmethod
    def get_dock(element: FrameworkElement) -> Dock:
        return Dock.coerce(element.get_attached_value("DockPanel.dock", Dock.LEFT))

    def add_child(self, child: FrameworkElement, dock: Dock | str | None = None) -> FrameworkElement:
        if dock is not None:
            self.set_dock(child, dock)
        return super().add_child(child)

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        avail_w = max(0.0, available_size.width - pad.horizontal) if not math.isinf(available_size.width) else math.inf
        avail_h = max(0.0, available_size.height - pad.vertical) if not math.isinf(available_size.height) else math.inf

        used_w = 0.0
        used_h = 0.0
        max_w = 0.0
        max_h = 0.0

        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.measure(Size(0.0, 0.0))
                continue
            rem_w = max(0.0, avail_w - used_w) if not math.isinf(avail_w) else math.inf
            rem_h = max(0.0, avail_h - used_h) if not math.isinf(avail_h) else math.inf
            desired = child.measure(Size(rem_w, rem_h))
            dock = self.get_dock(child)
            if dock in {Dock.LEFT, Dock.RIGHT}:
                max_h = max(max_h, used_h + desired.height)
                used_w += desired.width
            else:
                max_w = max(max_w, used_w + desired.width)
                used_h += desired.height

        return Size(max(max_w, used_w) + pad.horizontal, max(max_h, used_h) + pad.vertical)

    def arrange_override(self, final_size: Size) -> Size:
        pad = self.padding
        left = pad.left
        top = pad.top
        right = max(left, final_size.width - pad.right)
        bottom = max(top, final_size.height - pad.bottom)

        visible = [c for c in self._children if c.visibility != Visibility.COLLAPSED]
        for c in self._children:
            if c.visibility == Visibility.COLLAPSED:
                c.arrange(Rect(0.0, 0.0, 0.0, 0.0))

        count = len(visible)
        for idx, child in enumerate(visible):
            rem_w = max(0.0, right - left)
            rem_h = max(0.0, bottom - top)
            if self.last_child_fill and idx == count - 1:
                child.arrange(Rect(left, top, rem_w, rem_h))
                break

            desired = child.desired_size
            dock = self.get_dock(child)
            if dock == Dock.LEFT:
                w = min(rem_w, desired.width)
                child.arrange(Rect(left, top, w, rem_h))
                left += w
            elif dock == Dock.RIGHT:
                w = min(rem_w, desired.width)
                child.arrange(Rect(right - w, top, w, rem_h))
                right -= w
            elif dock == Dock.TOP:
                h = min(rem_h, desired.height)
                child.arrange(Rect(left, top, rem_w, h))
                top += h
            else:  # Dock.BOTTOM
                h = min(rem_h, desired.height)
                child.arrange(Rect(left, bottom - h, rem_w, h))
                bottom -= h

        return final_size


for _attr_val in DockPanel.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = DockPanel
        if _attr_val.is_attached:
            DependencyProperty._attached_registry[f"DockPanel.{_attr_val.name}"] = _attr_val
        else:
            DependencyProperty._registry[(DockPanel, _attr_val.name)] = _attr_val
