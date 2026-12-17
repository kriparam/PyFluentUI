"""Fluent ListView collection control with single/multiple selection and item click."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs, SelectionChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_int


class ListViewSelectionMode(str, Enum):
    """Selection modes for ListView and GridView."""

    NONE = "none"
    SINGLE = "single"
    MULTIPLE = "multiple"
    EXTENDED = "extended"

    @classmethod
    def coerce(cls, value: ListViewSelectionMode | str) -> ListViewSelectionMode:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for m in cls:
                if m.value == norm or m.name.lower() == norm:
                    return m
        raise ValueError(f"Invalid ListViewSelectionMode: {value!r}")


@dataclass(slots=True)
class ItemClickEventArgs(EventArgs):
    """Arguments emitted when an item is clicked in ListView or GridView."""

    clicked_item: Any = None
    index: int = -1


class ListView(Control):
    """Fluent scrollable list control supporting ObservableCollection, selection, and hover states."""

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
    selected_index_property = DependencyProperty.register(
        "selected_index",
        int,
        object,
        PropertyMetadata(
            default_value=-1,
            coerce_value_callback=lambda _o, v: coerce_int(v),
            property_changed_callback=lambda o, a: o._on_selected_index_changed(a.old_value, a.new_value),
            affects_render=True,
        ),
    )
    selected_item_property = DependencyProperty.register(
        "selected_item",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, a: o._on_selected_item_changed(a.new_value),
            affects_render=True,
        ),
    )
    selection_mode_property = DependencyProperty.register(
        "selection_mode",
        ListViewSelectionMode,
        object,
        PropertyMetadata(
            default_value=ListViewSelectionMode.SINGLE,
            coerce_value_callback=lambda _o, v: ListViewSelectionMode.coerce(v),
            affects_render=True,
        ),
    )
    is_item_click_enabled_property = DependencyProperty.register(
        "is_item_click_enabled",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )

    items_source: Any = items_source_property  # type: ignore[assignment]
    selected_index: int = selected_index_property  # type: ignore[assignment]
    selected_item: Any = selected_item_property  # type: ignore[assignment]
    selection_mode: ListViewSelectionMode = selection_mode_property  # type: ignore[assignment]
    is_item_click_enabled: bool = is_item_click_enabled_property  # type: ignore[assignment]

    selection_changed: Event[SelectionChangedEventArgs] = Event()
    item_click: Event[ItemClickEventArgs] = Event()

    ROW_HEIGHT = 36.0

    def __init__(
        self,
        items: list[Any] | None = None,
        items_source: Any = None,
        item_template: Callable[[Any], str] | None = None,
        **kwargs: Any,
    ) -> None:
        self._items: list[Any] = list(items) if items is not None else []
        self._selected_items: list[Any] = []
        self._hover_index: int = -1
        self._scroll_offset: float = 0.0
        self._syncing = False
        self.item_template = item_template
        self._collection_handler = lambda _s, _e: self._on_collection_changed()
        super().__init__(items_source=items_source, **kwargs)

    @property
    def items(self) -> list[Any]:
        if self.items_source is not None:
            return list(self.items_source)
        return self._items

    @property
    def selected_items(self) -> list[Any]:
        return list(self._selected_items)

    def _on_items_source_changed(self, old_src: Any, new_src: Any) -> None:
        if old_src is not None and hasattr(old_src, "collection_changed"):
            old_src.collection_changed -= self._collection_handler
        if new_src is not None and hasattr(new_src, "collection_changed"):
            new_src.collection_changed += self._collection_handler
        self._on_collection_changed()

    def _on_collection_changed(self) -> None:
        if self.selected_index >= len(self.items):
            self.selected_index = -1
        self.invalidate_measure()
        self.invalidate_visual()

    def _on_selected_index_changed(self, old_idx: int, new_idx: int) -> None:
        if self._syncing:
            return
        items = self.items
        new_item = items[new_idx] if 0 <= new_idx < len(items) else None
        old_item = items[old_idx] if 0 <= old_idx < len(items) else None
        self._syncing = True
        try:
            self.selected_item = new_item
            if self.selection_mode == ListViewSelectionMode.SINGLE:
                self._selected_items = [new_item] if new_item is not None else []
        finally:
            self._syncing = False
        self.selection_changed(
            SelectionChangedEventArgs(
                source=self, original_source=self,
                added_items=[new_item] if new_item is not None else [],
                removed_items=[old_item] if old_item is not None else [],
                old_index=old_idx, new_index=new_idx,
            )
        )

    def _on_selected_item_changed(self, new_item: Any) -> None:
        if self._syncing:
            return
        items = self.items
        idx = items.index(new_item) if new_item in items else -1
        self._syncing = True
        try:
            old_idx = self.selected_index
            self.selected_index = idx
            if self.selection_mode == ListViewSelectionMode.SINGLE:
                self._selected_items = [new_item] if new_item is not None else []
        finally:
            self._syncing = False
        if old_idx != idx:
            self.selection_changed(
                SelectionChangedEventArgs(
                    source=self, original_source=self,
                    added_items=[new_item] if new_item is not None else [],
                    removed_items=[], old_index=old_idx, new_index=idx,
                )
            )

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<Motion>", self._on_motion, add="+")
            host.native.bind("<MouseWheel>", lambda ev: self._scroll(-36 if ev.delta > 0 else 36), add="+")
            host.native.bind("<Button-4>", lambda _e: self._scroll(-36), add="+")
            host.native.bind("<Button-5>", lambda _e: self._scroll(36), add="+")
        return host

    def _scroll(self, dy: float) -> None:
        max_s = max(0.0, len(self.items) * self.ROW_HEIGHT - self.actual_height + 8.0)
        self._scroll_offset = max(0.0, min(max_s, self._scroll_offset + dy))
        self.invalidate_visual()

    def _handle_mouse_scroll(self, delta_units: float) -> bool:
        max_s = max(0.0, len(self.items) * self.ROW_HEIGHT - self.actual_height + 8.0)
        if max_s <= 0:
            return False
        self._scroll(delta_units * 36.0)
        return True

    def _index_at(self, px: float, py: float) -> int:
        idx = int((py - 4.0 + self._scroll_offset) // self.ROW_HEIGHT)
        return idx if 0 <= idx < len(self.items) else -1

    def _on_motion(self, ev: Any) -> None:
        idx = self._index_at(float(ev.x), float(ev.y))
        if idx != self._hover_index:
            self._hover_index = idx
            self.render()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        idx = self._index_at(args.position.x, args.position.y)
        if idx < 0:
            return
        item = self.items[idx]
        if self.selection_mode == ListViewSelectionMode.SINGLE:
            self.selected_index = idx
        elif self.selection_mode in {ListViewSelectionMode.MULTIPLE, ListViewSelectionMode.EXTENDED}:
            if item in self._selected_items:
                self._selected_items.remove(item)
            else:
                self._selected_items.append(item)
            self.selected_index = idx
            self.invalidate_visual()
        if self.is_item_click_enabled:
            self.item_click(ItemClickEventArgs(clicked_item=item, index=idx))

    def measure_override(self, available_size: Size) -> Size:
        h = max(120.0, min(320.0, len(self.items) * self.ROW_HEIGHT + 8.0))
        return Size(240.0, h)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=4.0, fill=palette.layer, outline=palette.border, outline_width=1.0,
        )
        items = self.items
        for idx, item in enumerate(items):
            ry = 4.0 + idx * self.ROW_HEIGHT - self._scroll_offset
            if ry + self.ROW_HEIGHT < 0 or ry > self.actual_height:
                continue
            is_sel = (item in self._selected_items) or (self.selection_mode == ListViewSelectionMode.SINGLE and idx == self.selected_index)
            is_hover = idx == self._hover_index
            if is_sel or is_hover:
                renderer.draw_rounded_rect(
                    canvas, 4.0, ry + 1.0, max(1.0, self.actual_width - 8.0), self.ROW_HEIGHT - 2.0,
                    radius=4.0, fill=palette.subtle_fill_hover, outline="",
                )
            if is_sel:
                renderer.draw_rounded_rect(
                    canvas, 6.0, ry + 8.0, 3.0, self.ROW_HEIGHT - 16.0,
                    radius=1.5, fill=palette.accent, outline="",
                )
            label = self.item_template(item) if self.item_template else str(item)
            renderer.draw_text_aligned(
                canvas, label, 16.0, ry, max(0.0, self.actual_width - 28.0), self.ROW_HEIGHT,
                color=palette.text_primary if self.is_enabled else palette.text_disabled,
                font=make_tk_font(self.font_family, self.font_size, "semibold" if is_sel else "normal"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )


for _attr_val in ListView.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ListView
        DependencyProperty._registry[(ListView, _attr_val.name)] = _attr_val
