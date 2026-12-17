"""Fluent ItemsRepeater data-driven layout panel."""

from __future__ import annotations

from typing import Any, Callable

from pyfluentui.controls.text_block import TextBlock
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.layout.panel import Panel
from pyfluentui.layout.stack_panel import StackPanel
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.utilities.geometry import Orientation, Rect, Size, Thickness
from pyfluentui.utilities.validation import coerce_float, validate_non_negative


class ItemsRepeater(Panel):
    """Data-driven panel that generates child elements from items_source and item_template."""

    items_source_property = DependencyProperty.register(
        "items_source",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, a: o._on_items_source_changed(a.old_value, a.new_value),
            affects_measure=True,
            affects_render=True,
        ),
    )
    item_template_property = DependencyProperty.register(
        "item_template",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, _a: o._rebuild_items(),
            affects_measure=True,
            affects_render=True,
        ),
    )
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
            default_value=8.0,
            coerce_value_callback=lambda _o, v: coerce_float(v),
            validate_value_callback=validate_non_negative,
            affects_measure=True,
            affects_arrange=True,
        ),
    )

    items_source: Any = items_source_property  # type: ignore[assignment]
    item_template: Callable[[Any], Any] | None = item_template_property  # type: ignore[assignment]
    orientation: Orientation = orientation_property  # type: ignore[assignment]
    spacing: float = spacing_property  # type: ignore[assignment]

    element_prepared: Event[EventArgs] = Event()

    def __init__(
        self,
        items_source: Any = None,
        item_template: Callable[[Any], Any] | None = None,
        **kwargs: Any,
    ) -> None:
        self._collection_handler = lambda _s, _a: self._rebuild_items()
        super().__init__(item_template=item_template, items_source=items_source, **kwargs)
        self._rebuild_items()

    def _on_items_source_changed(self, old_src: Any, new_src: Any) -> None:
        if old_src is not None and hasattr(old_src, "collection_changed"):
            old_src.collection_changed -= self._collection_handler
        if new_src is not None and hasattr(new_src, "collection_changed"):
            new_src.collection_changed += self._collection_handler
        self._rebuild_items()

    def _default_item_element(self, item: Any) -> StackPanel:
        palette = ThemeManager.instance().palette
        row = StackPanel(
            padding=Thickness(12.0, 8.0, 12.0, 8.0),
            corner_radius=6.0,
            border_thickness=1.0,
        )
        row.background = palette.card_background
        row.border_brush = palette.card_border
        row.add_child(TextBlock(text=str(item), font_size=13.0))
        return row

    def on_theme_changed(self) -> None:
        if self.item_template is None:
            self._rebuild_items()
        super().on_theme_changed()

    def _rebuild_items(self) -> None:
        self.clear_children()
        items = list(self.items_source) if self.items_source is not None else []
        tpl = self.item_template
        for item in items:
            el = tpl(item) if callable(tpl) else self._default_item_element(item)
            self.add_child(el)
            self.element_prepared(EventArgs())
        self.invalidate_measure()
        self.invalidate_arrange()

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        border = self.border_thickness
        inner_w = max(0.0, available_size.width - pad.horizontal - border.horizontal)
        inner_h = max(0.0, available_size.height - pad.vertical - border.vertical)

        total_w = 0.0
        total_h = 0.0
        count = len(self.children)
        if self.orientation == Orientation.VERTICAL:
            for idx, child in enumerate(self.children):
                csz = child.measure(Size(inner_w, inner_h))
                total_w = max(total_w, csz.width)
                total_h += csz.height + (self.spacing if idx + 1 < count else 0.0)
        else:
            for idx, child in enumerate(self.children):
                csz = child.measure(Size(inner_w, inner_h))
                total_h = max(total_h, csz.height)
                total_w += csz.width + (self.spacing if idx + 1 < count else 0.0)
        return Size(total_w + pad.horizontal + border.horizontal, total_h + pad.vertical + border.vertical)

    def arrange_override(self, final_size: Size) -> Size:
        pad = self.padding
        border = self.border_thickness
        x0 = pad.left + border.left
        y0 = pad.top + border.top
        avail_w = max(0.0, final_size.width - pad.horizontal - border.horizontal)
        avail_h = max(0.0, final_size.height - pad.vertical - border.vertical)

        offset = 0.0
        if self.orientation == Orientation.VERTICAL:
            for child in self.children:
                ch = child.desired_size.height
                child.arrange(Rect(x0, y0 + offset, avail_w, ch))
                offset += ch + self.spacing
        else:
            for child in self.children:
                cw = child.desired_size.width
                child.arrange(Rect(x0 + offset, y0, cw, avail_h))
                offset += cw + self.spacing
        return final_size


for _attr_val in ItemsRepeater.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ItemsRepeater
        DependencyProperty._registry[(ItemsRepeater, _attr_val.name)] = _attr_val
