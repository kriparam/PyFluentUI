"""Panel base class for all PyFluentUI layout containers."""

from __future__ import annotations

from typing import Any, Iterable

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.core.ui_element import UIElement
from pyfluentui.styling.brushes import Brush, coerce_brush, resolve_brush_color
from pyfluentui.utilities.geometry import CornerRadius, Thickness


class Panel(UIElement):
    """Base container managing an ordered collection of child FrameworkElements."""

    background_property = DependencyProperty.register(
        "background",
        Brush,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_brush(v),
            affects_render=True,
        ),
    )
    border_brush_property = DependencyProperty.register(
        "border_brush",
        Brush,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_brush(v),
            affects_render=True,
        ),
    )
    border_thickness_property = DependencyProperty.register(
        "border_thickness",
        Thickness,
        object,
        PropertyMetadata(
            default_factory=lambda: Thickness(0.0),
            coerce_value_callback=lambda _o, v: Thickness.coerce(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
    padding_property = DependencyProperty.register(
        "padding",
        Thickness,
        object,
        PropertyMetadata(
            default_factory=lambda: Thickness(0.0),
            coerce_value_callback=lambda _o, v: Thickness.coerce(v),
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    corner_radius_property = DependencyProperty.register(
        "corner_radius",
        CornerRadius,
        object,
        PropertyMetadata(
            default_factory=lambda: CornerRadius(0.0),
            coerce_value_callback=lambda _o, v: CornerRadius.coerce(v),
            affects_render=True,
        ),
    )
    elevation_property = DependencyProperty.register(
        "elevation",
        int,
        object,
        PropertyMetadata(default_value=0, affects_render=True),
    )

    background: Brush | None = background_property  # type: ignore[assignment]
    border_brush: Brush | None = border_brush_property  # type: ignore[assignment]
    border_thickness: Thickness = border_thickness_property  # type: ignore[assignment]
    padding: Thickness = padding_property  # type: ignore[assignment]
    corner_radius: CornerRadius = corner_radius_property  # type: ignore[assignment]
    elevation: int = elevation_property  # type: ignore[assignment]

    def __init__(self, children: Iterable[FrameworkElement] | None = None, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        self._children: list[FrameworkElement] = []
        super().__init__(**kwargs)
        if children is not None:
            for ch in children:
                self.add_child(ch)

    @property
    def children(self) -> list[FrameworkElement]:
        return list(self._children)

    def add_child(self, child: FrameworkElement) -> FrameworkElement:
        """Append a child element to this panel."""
        if child in self._children:
            return child
        self._children.append(child)
        child.set_parent(self)
        self.invalidate_measure()
        return child

    def insert_child(self, index: int, child: FrameworkElement) -> FrameworkElement:
        """Insert a child element at index."""
        if child in self._children:
            self._children.remove(child)
        self._children.insert(index, child)
        child.set_parent(self)
        self.invalidate_measure()
        return child

    def remove_child(self, child: FrameworkElement) -> None:
        """Remove a child element from this panel."""
        if child in self._children:
            self._children.remove(child)
            child.set_parent(None)
            self.invalidate_measure()

    def clear_children(self) -> None:
        """Remove all child elements."""
        for child in list(self._children):
            child.set_parent(None)
        self._children.clear()
        self.invalidate_measure()

    def _iter_child_elements(self) -> list[Any]:
        return list(self._children)

    def render(self) -> None:
        if self._backend is None or self._host is None:
            self._visual_dirty = False
            return
        renderer = self._backend.renderer
        canvas = self._host.native
        if renderer is not None and hasattr(canvas, "delete"):
            parent_bg = resolve_parent_background(self)
            bg = resolve_brush_color(self.background, parent_bg)
            renderer.clear(canvas)
            try:
                canvas.configure(bg=parent_bg if (self.corner_radius.top_left > 0 and self.background is not None) else bg)
            except Exception:
                pass
            if self.background is not None or self.border_thickness.left > 0:
                from pyfluentui.styling.theme_manager import ThemeManager

                palette = ThemeManager.instance().palette
                border = resolve_brush_color(self.border_brush, palette.card_border)
                if self.elevation > 0 and hasattr(renderer, "draw_elevation_shadow"):
                    renderer.draw_elevation_shadow(
                        canvas, 0.0, 0.0, max(1.0, self.actual_width - 1.0), max(1.0, self.actual_height - 1.0),
                        radius=self.corner_radius, shadow_color=palette.shadow_subtle, layers=min(3, self.elevation),
                    )
                pad_s = 1.0 if self.elevation > 0 else 0.0
                renderer.draw_rounded_rect(
                    canvas,
                    0.0,
                    0.0,
                    max(1.0, self.actual_width - pad_s),
                    max(1.0, self.actual_height - pad_s),
                    radius=self.corner_radius,
                    fill=bg,
                    outline=border if self.border_thickness.left > 0 else "",
                    outline_width=self.border_thickness.left,
                )
        self._visual_dirty = False


for _attr_val in Panel.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Panel
        DependencyProperty._registry[(Panel, _attr_val.name)] = _attr_val
