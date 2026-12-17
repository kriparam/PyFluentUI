"""Fluent TabView and TabViewItem controls with closable tabs and add-tab button."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs, SelectionChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import CornerRadius, HorizontalAlignment, Rect, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_int


@dataclass(slots=True)
class TabViewTabCloseRequestedEventArgs(EventArgs):
    """Arguments emitted when a TabViewItem's close button is clicked."""

    item: Any = None
    tab: TabViewItem | None = None


class TabViewItem(DependencyObject):
    """Represents a tab header and content page inside a TabView."""

    def __init__(
        self,
        header: str = "Tab",
        content: FrameworkElement | None = None,
        icon: str = "",
        is_closable: bool = True,
    ) -> None:
        super().__init__()
        self.header = header
        self.content = content
        self.icon = icon
        self.is_closable = is_closable


class TabView(Control):
    """WinUI 3-inspired multi-tab container with closable tabs and '+' button."""

    selected_index_property = DependencyProperty.register(
        "selected_index",
        int,
        object,
        PropertyMetadata(
            default_value=0,
            coerce_value_callback=lambda _o, v: coerce_int(v),
            property_changed_callback=lambda o, a: o._on_selected_index_changed(a.old_value, a.new_value),
            affects_arrange=True,
            affects_render=True,
        ),
    )
    is_add_tab_button_visible_property = DependencyProperty.register(
        "is_add_tab_button_visible",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )

    selected_index: int = selected_index_property  # type: ignore[assignment]
    is_add_tab_button_visible: bool = is_add_tab_button_visible_property  # type: ignore[assignment]

    selection_changed: Event[SelectionChangedEventArgs] = Event()
    tab_close_requested: Event[TabViewTabCloseRequestedEventArgs] = Event()
    add_tab_button_click: Event[EventArgs] = Event()

    TAB_STRIP_HEIGHT = 38.0

    def __init__(self, tab_items: list[TabViewItem] | None = None, **kwargs: Any) -> None:
        self._tab_items: list[TabViewItem] = []
        self._hit_targets: list[tuple[Rect, str, int]] = []
        super().__init__(**kwargs)
        if tab_items:
            for item in tab_items:
                self.add_tab(item)

    @property
    def tab_items(self) -> list[TabViewItem]:
        return list(self._tab_items)

    @property
    def selected_item(self) -> TabViewItem | None:
        if 0 <= self.selected_index < len(self._tab_items):
            return self._tab_items[self.selected_index]
        return None

    def add_tab(self, item: TabViewItem) -> TabViewItem:
        self._tab_items.append(item)
        if isinstance(item.content, FrameworkElement):
            item.content.set_parent(self)
        self.invalidate_measure()
        return item

    def remove_tab(self, item: TabViewItem) -> None:
        if item in self._tab_items:
            idx = self._tab_items.index(item)
            self._tab_items.remove(item)
            if isinstance(item.content, FrameworkElement):
                item.content.set_parent(None)
            if self.selected_index >= len(self._tab_items):
                self.selected_index = max(-1, len(self._tab_items) - 1)
            elif idx < self.selected_index:
                self.selected_index -= 1
            self.invalidate_measure()

    def _iter_child_elements(self) -> list[Any]:
        return [it.content for it in self._tab_items if isinstance(it.content, FrameworkElement)]

    def _on_selected_index_changed(self, old_idx: int, new_idx: int) -> None:
        added = [self._tab_items[new_idx]] if 0 <= new_idx < len(self._tab_items) else []
        removed = [self._tab_items[old_idx]] if 0 <= old_idx < len(self._tab_items) else []
        self.selection_changed(
            SelectionChangedEventArgs(
                source=self, original_source=self, added_items=added, removed_items=removed, old_index=old_idx, new_index=new_idx
            )
        )

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        px, py = args.position.x, args.position.y
        for rect, kind, idx in self._hit_targets:
            if rect.left <= px <= rect.right and rect.top <= py <= rect.bottom:
                if kind == "close":
                    tab = self._tab_items[idx]
                    self.tab_close_requested(TabViewTabCloseRequestedEventArgs(item=tab, tab=tab))
                elif kind == "select":
                    self.selected_index = idx
                elif kind == "add":
                    self.add_tab_button_click(EventArgs())
                break

    def measure_override(self, available_size: Size) -> Size:
        max_w = 320.0
        max_h = self.TAB_STRIP_HEIGHT + 120.0
        for item in self._tab_items:
            if isinstance(item.content, FrameworkElement):
                s = item.content.measure(Size(available_size.width, max(0.0, available_size.height - self.TAB_STRIP_HEIGHT)))
                max_w = max(max_w, s.width)
                max_h = max(max_h, self.TAB_STRIP_HEIGHT + s.height)
        return Size(max_w, max_h)

    def arrange_override(self, final_size: Size) -> Size:
        content_rect = Rect(0.0, self.TAB_STRIP_HEIGHT, final_size.width, max(0.0, final_size.height - self.TAB_STRIP_HEIGHT))
        for idx, item in enumerate(self._tab_items):
            if isinstance(item.content, FrameworkElement):
                if idx == self.selected_index:
                    item.content.arrange(content_rect)
                else:
                    item.content.arrange(Rect(0.0, 0.0, 0.0, 0.0))
                    if self._backend is not None and item.content._host is not None:
                        self._backend.set_visible(item.content._host, False)
        return final_size

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        self._hit_targets.clear()
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        geom = GeometryResolver.resolve("tab_item")
        tab_tok = TypographyTokenResolver.resolve("tab_header", self.font_family)
        strip_h = geom.default_height
        usable_w = max(1.0, self.actual_width - 1.0)
        canvas.create_rectangle(0, 0, usable_w, strip_h, fill=palette.layer, outline="", tags=("fluent",))
        canvas.create_line(0, strip_h, usable_w, strip_h, fill=palette.divider, tags=("fluent",))

        x = 6.0
        tab_w = 160.0
        for idx, item in enumerate(self._tab_items):
            is_sel = idx == self.selected_index
            rect = Rect(x, 4.0, tab_w, strip_h - 4.0)
            fill = palette.layer_alt if is_sel else palette.layer
            border = palette.divider if is_sel else ""
            renderer.draw_rounded_rect(canvas, rect.x, rect.y, rect.width, rect.height + 2.0, radius=geom.corner_radius, fill=fill, outline=border, outline_width=1.0)
            if is_sel:
                canvas.create_line(rect.x + 1, strip_h, rect.right - 1, strip_h, fill=palette.layer_alt, width=2, tags=("fluent",))
                renderer.draw_rounded_rect(canvas, rect.x + 10.0, rect.y + 1.0, rect.width - 20.0, 2.0, radius=1.0, fill=palette.accent, outline="")

            renderer.draw_text_aligned(
                canvas, item.header, rect.x + 12.0, rect.y, rect.width - 36.0, rect.height,
                color=palette.text_primary if is_sel else palette.text_secondary,
                font=make_tk_font(tab_tok.font_family, tab_tok.font_size, "semibold" if is_sel else tab_tok.font_weight),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )
            if item.is_closable:
                close_rect = Rect(rect.right - 24.0, rect.y + (rect.height - 20.0) / 2.0, 20.0, 20.0)
                self._hit_targets.append((close_rect, "close", idx))
                renderer.draw_vector_icon(canvas, "cancel", close_rect.x + 4.5, close_rect.y + 4.5, 11.0, palette.text_secondary)
            else:
                _ = CornerRadius
            self._hit_targets.append((rect, "select", idx))
            x += tab_w + 2.0

        if self.is_add_tab_button_visible:
            add_rect = Rect(x + 4.0, 6.0, 28.0, 28.0)
            self._hit_targets.append((add_rect, "add", -1))
            renderer.draw_rounded_rect(canvas, add_rect.x, add_rect.y, add_rect.width, add_rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
            renderer.draw_vector_icon(canvas, "add", add_rect.x + 7.0, add_rect.y + 7.0, 14.0, palette.text_primary)


for _attr_val in TabView.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = TabView
        DependencyProperty._registry[(TabView, _attr_val.name)] = _attr_val
