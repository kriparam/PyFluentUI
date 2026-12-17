"""WinUI-inspired Canvas panel supporting absolute Left/Top/Right/Bottom positioning."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.layout.panel import Panel
from pyfluentui.utilities.geometry import Rect, Size, Visibility


class Canvas(Panel):
    """Absolute-positioning container using Canvas.Left, Top, Right, Bottom attached properties."""

    left_property = DependencyProperty.register_attached(
        "left", float, object, PropertyMetadata(default_value=None)
    )
    top_property = DependencyProperty.register_attached(
        "top", float, object, PropertyMetadata(default_value=None)
    )
    right_property = DependencyProperty.register_attached(
        "right", float, object, PropertyMetadata(default_value=None)
    )
    bottom_property = DependencyProperty.register_attached(
        "bottom", float, object, PropertyMetadata(default_value=None)
    )

    @staticmethod
    def set_left(element: FrameworkElement, value: float | None) -> None:
        element.set_attached_value("Canvas.left", None if value is None else float(value))

    @staticmethod
    def get_left(element: FrameworkElement) -> float | None:
        return element.get_attached_value("Canvas.left", None)

    @staticmethod
    def set_top(element: FrameworkElement, value: float | None) -> None:
        element.set_attached_value("Canvas.top", None if value is None else float(value))

    @staticmethod
    def get_top(element: FrameworkElement) -> float | None:
        return element.get_attached_value("Canvas.top", None)

    @staticmethod
    def set_right(element: FrameworkElement, value: float | None) -> None:
        element.set_attached_value("Canvas.right", None if value is None else float(value))

    @staticmethod
    def get_right(element: FrameworkElement) -> float | None:
        return element.get_attached_value("Canvas.right", None)

    @staticmethod
    def set_bottom(element: FrameworkElement, value: float | None) -> None:
        element.set_attached_value("Canvas.bottom", None if value is None else float(value))

    @staticmethod
    def get_bottom(element: FrameworkElement) -> float | None:
        return element.get_attached_value("Canvas.bottom", None)

    def add_child(
        self,
        child: FrameworkElement,
        left: float | None = None,
        top: float | None = None,
        right: float | None = None,
        bottom: float | None = None,
    ) -> FrameworkElement:
        if left is not None:
            self.set_left(child, left)
        if top is not None:
            self.set_top(child, top)
        if right is not None:
            self.set_right(child, right)
        if bottom is not None:
            self.set_bottom(child, bottom)
        return super().add_child(child)

    def measure_override(self, available_size: Size) -> Size:
        unconstrained = Size(math.inf, math.inf)
        for child in self._children:
            child.measure(unconstrained)
        return Size(0.0, 0.0)

    def arrange_override(self, final_size: Size) -> Size:
        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.arrange(Rect(0.0, 0.0, 0.0, 0.0))
                continue
            desired = child.desired_size
            left = self.get_left(child)
            top = self.get_top(child)
            right = self.get_right(child)
            bottom = self.get_bottom(child)

            if left is not None:
                x = left
            elif right is not None:
                x = max(0.0, final_size.width - right - desired.width)
            else:
                x = 0.0

            if top is not None:
                y = top
            elif bottom is not None:
                y = max(0.0, final_size.height - bottom - desired.height)
            else:
                y = 0.0

            child.arrange(Rect(x, y, desired.width, desired.height))
        return final_size


for _attr_val in Canvas.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Canvas
        if _attr_val.is_attached:
            DependencyProperty._attached_registry[f"Canvas.{_attr_val.name}"] = _attr_val
