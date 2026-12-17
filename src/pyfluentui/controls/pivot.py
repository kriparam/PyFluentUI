"""Fluent Pivot and PivotItem tabbed header controls."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import SelectionChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_int


class PivotItem(DependencyObject):
    """Tab page within a Pivot control."""

    def __init__(self, header: str = "Pivot", content: FrameworkElement | None = None) -> None:
        super().__init__()
        self.header = header
        self.content = content


class Pivot(Control):
    """Headered tab switcher with active Fluent accent underline."""

    selected_index_property = DependencyProperty.register(
        "selected_index",
        int,
        object,
        PropertyMetadata(
            default_value=0,
            coerce_value_callback=lambda _o, v: coerce_int(v),
            property_changed_callback=lambda o, a: o.selection_changed(
                SelectionChangedEventArgs(source=o, original_source=o, old_index=a.old_value, new_index=a.new_value)
            ),
            affects_arrange=True,
            affects_render=True,
        ),
    )

    selected_index: int = selected_index_property  # type: ignore[assignment]
    selection_changed: Event[SelectionChangedEventArgs] = Event()

    HEADER_HEIGHT = 40.0

    def __init__(self, items: list[PivotItem] | None = None, **kwargs: Any) -> None:
        self._items: list[PivotItem] = []
        self._header_rects: list[tuple[Rect, int]] = []
        super().__init__(**kwargs)
        if items:
            for it in items:
                self.add_item(it)

    @property
    def items(self) -> list[PivotItem]:
        return list(self._items)

    def add_item(self, item: PivotItem) -> PivotItem:
        self._items.append(item)
        if isinstance(item.content, FrameworkElement):
            item.content.set_parent(self)
        self.invalidate_measure()
        return item

    def _iter_child_elements(self) -> list[Any]:
        return [it.content for it in self._items if isinstance(it.content, FrameworkElement)]

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self.is_enabled:
            for rect, idx in self._header_rects:
                if rect.contains(args.position):
                    self.selected_index = idx
                    break

    def measure_override(self, available_size: Size) -> Size:
        max_w = 240.0
        max_h = self.HEADER_HEIGHT + 80.0
        for item in self._items:
            if isinstance(item.content, FrameworkElement):
                s = item.content.measure(Size(available_size.width, max(0.0, available_size.height - self.HEADER_HEIGHT)))
                max_w = max(max_w, s.width)
                max_h = max(max_h, self.HEADER_HEIGHT + s.height)
        return Size(max_w, max_h)

    def arrange_override(self, final_size: Size) -> Size:
        content_rect = Rect(0.0, self.HEADER_HEIGHT, final_size.width, max(0.0, final_size.height - self.HEADER_HEIGHT))
        for idx, item in enumerate(self._items):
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
        self._header_rects.clear()
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        x = 8.0
        for idx, item in enumerate(self._items):
            is_sel = idx == self.selected_index
            ts = measure_text_with_backend(self, item.header, self.font_family, 16.0, "semibold")
            rect = Rect(x, 0.0, ts.width + 16.0, self.HEADER_HEIGHT)
            self._header_rects.append((rect, idx))
            renderer.draw_text_aligned(
                canvas, item.header, rect.x, rect.y, rect.width, rect.height - 4.0,
                color=palette.text_primary if is_sel else palette.text_secondary,
                font=make_tk_font(self.font_family, 16.0, "semibold" if is_sel else "normal"),
                h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
            )
            if is_sel:
                renderer.draw_rounded_rect(canvas, rect.x + 8.0, self.HEADER_HEIGHT - 3.0, rect.width - 16.0, 3.0, radius=1.5, fill=palette.accent, outline="")
            x += rect.width + 8.0
        canvas.create_line(0.0, self.HEADER_HEIGHT, self.actual_width, self.HEADER_HEIGHT, fill=palette.divider, tags=("fluent",))


for _attr_val in Pivot.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Pivot
        DependencyProperty._registry[(Pivot, _attr_val.name)] = _attr_val
