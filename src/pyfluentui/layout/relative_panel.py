"""RelativePanel layout container positioning elements relative to panel edges or siblings."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.layout.panel import Panel
from pyfluentui.utilities.geometry import Rect, Size, Visibility


class RelativePanel(Panel):
    """Positions child elements relative to the panel or named/referenced sibling elements."""

    align_left_with_panel_property = DependencyProperty.register_attached("align_left_with_panel", bool, object, PropertyMetadata(default_value=False))
    align_right_with_panel_property = DependencyProperty.register_attached("align_right_with_panel", bool, object, PropertyMetadata(default_value=False))
    align_top_with_panel_property = DependencyProperty.register_attached("align_top_with_panel", bool, object, PropertyMetadata(default_value=False))
    align_bottom_with_panel_property = DependencyProperty.register_attached("align_bottom_with_panel", bool, object, PropertyMetadata(default_value=False))
    center_horizontally_property = DependencyProperty.register_attached("center_horizontally", bool, object, PropertyMetadata(default_value=False))
    center_vertically_property = DependencyProperty.register_attached("center_vertically", bool, object, PropertyMetadata(default_value=False))
    right_of_property = DependencyProperty.register_attached("right_of", Any, object, PropertyMetadata(default_value=None))
    left_of_property = DependencyProperty.register_attached("left_of", Any, object, PropertyMetadata(default_value=None))
    below_property = DependencyProperty.register_attached("below", Any, object, PropertyMetadata(default_value=None))
    above_property = DependencyProperty.register_attached("above", Any, object, PropertyMetadata(default_value=None))

    @staticmethod
    def set_align_left_with_panel(el: FrameworkElement, val: bool = True) -> None:
        el.set_attached_value("RelativePanel.align_left_with_panel", bool(val))

    @staticmethod
    def set_align_right_with_panel(el: FrameworkElement, val: bool = True) -> None:
        el.set_attached_value("RelativePanel.align_right_with_panel", bool(val))

    @staticmethod
    def set_align_top_with_panel(el: FrameworkElement, val: bool = True) -> None:
        el.set_attached_value("RelativePanel.align_top_with_panel", bool(val))

    @staticmethod
    def set_align_bottom_with_panel(el: FrameworkElement, val: bool = True) -> None:
        el.set_attached_value("RelativePanel.align_bottom_with_panel", bool(val))

    @staticmethod
    def set_center_horizontally(el: FrameworkElement, val: bool = True) -> None:
        el.set_attached_value("RelativePanel.center_horizontally", bool(val))

    @staticmethod
    def set_center_vertically(el: FrameworkElement, val: bool = True) -> None:
        el.set_attached_value("RelativePanel.center_vertically", bool(val))

    @staticmethod
    def set_right_of(el: FrameworkElement, target: FrameworkElement | str) -> None:
        el.set_attached_value("RelativePanel.right_of", target)

    @staticmethod
    def set_left_of(el: FrameworkElement, target: FrameworkElement | str) -> None:
        el.set_attached_value("RelativePanel.left_of", target)

    @staticmethod
    def set_below(el: FrameworkElement, target: FrameworkElement | str) -> None:
        el.set_attached_value("RelativePanel.below", target)

    @staticmethod
    def set_above(el: FrameworkElement, target: FrameworkElement | str) -> None:
        el.set_attached_value("RelativePanel.above", target)

    def _resolve_target(self, ref: Any) -> FrameworkElement | None:
        if isinstance(ref, FrameworkElement):
            return ref
        if isinstance(ref, str):
            for child in self._children:
                if child.name == ref:
                    return child
        return None

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        avail = Size(
            max(0.0, available_size.width - pad.horizontal) if not math.isinf(available_size.width) else math.inf,
            max(0.0, available_size.height - pad.vertical) if not math.isinf(available_size.height) else math.inf,
        )
        max_w = 0.0
        max_h = 0.0
        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.measure(Size(0.0, 0.0))
                continue
            d = child.measure(avail)
            max_w = max(max_w, d.width)
            max_h = max(max_h, d.height)
        return Size(max_w + pad.horizontal, max_h + pad.vertical)

    def arrange_override(self, final_size: Size) -> Size:
        pad = self.padding
        inner = Rect(
            pad.left,
            pad.top,
            max(0.0, final_size.width - pad.horizontal),
            max(0.0, final_size.height - pad.vertical),
        )
        rects: dict[int, Rect] = {}

        # Resolve iteratively (up to len(children) passes to handle forward references)
        visible = [c for c in self._children if c.visibility != Visibility.COLLAPSED]
        for c in self._children:
            if c.visibility == Visibility.COLLAPSED:
                c.arrange(Rect(0.0, 0.0, 0.0, 0.0))

        for _ in range(max(1, len(visible))):
            for child in visible:
                d = child.desired_size
                w = d.width
                h = d.height
                x: float | None = None
                y: float | None = None
                right_edge: float | None = None
                bottom_edge: float | None = None

                if child.get_attached_value("RelativePanel.align_left_with_panel", False):
                    x = inner.left
                if child.get_attached_value("RelativePanel.align_right_with_panel", False):
                    right_edge = inner.right
                if child.get_attached_value("RelativePanel.align_top_with_panel", False):
                    y = inner.top
                if child.get_attached_value("RelativePanel.align_bottom_with_panel", False):
                    bottom_edge = inner.bottom

                ro = self._resolve_target(child.get_attached_value("RelativePanel.right_of"))
                if ro is not None and id(ro) in rects:
                    x = rects[id(ro)].right
                lo = self._resolve_target(child.get_attached_value("RelativePanel.left_of"))
                if lo is not None and id(lo) in rects:
                    right_edge = rects[id(lo)].left
                bl = self._resolve_target(child.get_attached_value("RelativePanel.below"))
                if bl is not None and id(bl) in rects:
                    y = rects[id(bl)].bottom
                ab = self._resolve_target(child.get_attached_value("RelativePanel.above"))
                if ab is not None and id(ab) in rects:
                    bottom_edge = rects[id(ab)].top

                if x is not None and right_edge is not None:
                    w = max(0.0, right_edge - x)
                elif right_edge is not None:
                    x = right_edge - w
                elif child.get_attached_value("RelativePanel.center_horizontally", False):
                    x = inner.left + (inner.width - w) / 2.0
                elif x is None:
                    x = inner.left

                if y is not None and bottom_edge is not None:
                    h = max(0.0, bottom_edge - y)
                elif bottom_edge is not None:
                    y = bottom_edge - h
                elif child.get_attached_value("RelativePanel.center_vertically", False):
                    y = inner.top + (inner.height - h) / 2.0
                elif y is None:
                    y = inner.top

                rects[id(child)] = Rect(x, y, max(0.0, w), max(0.0, h))

        for child in visible:
            child.arrange(rects[id(child)])

        return final_size


for _attr_val in RelativePanel.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = RelativePanel
        if _attr_val.is_attached:
            DependencyProperty._attached_registry[f"RelativePanel.{_attr_val.name}"] = _attr_val
