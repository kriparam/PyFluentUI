"""Fluent SelectorBar and SelectorBarItem segmented pill controls."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import SelectionChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import Rect, Size
from pyfluentui.utilities.validation import coerce_int


class SelectorBarItem(DependencyObject):
    """Selectable segment item inside SelectorBar."""

    def __init__(self, text: str = "", icon: str = "", tag: Any = None) -> None:
        super().__init__()
        self.text = text
        self.icon = icon
        self.tag = tag


class SelectorBar(Control):
    """WinUI 3 SelectorBar displaying horizontal segmented items with accent indicator."""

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
            affects_render=True,
        ),
    )

    selected_index: int = selected_index_property  # type: ignore[assignment]
    selection_changed: Event[SelectionChangedEventArgs] = Event()

    def __init__(self, items: list[SelectorBarItem] | None = None, **kwargs: Any) -> None:
        self.items: list[SelectorBarItem] = list(items) if items else []
        self._item_rects: list[tuple[Rect, int]] = []
        super().__init__(**kwargs)

    @property
    def selected_item(self) -> SelectorBarItem | None:
        if 0 <= self.selected_index < len(self.items):
            return self.items[self.selected_index]
        return None

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self.is_enabled:
            for rect, idx in self._item_rects:
                if rect.contains(args.position):
                    self.selected_index = idx
                    break

    def measure_override(self, available_size: Size) -> Size:
        w = 8.0
        for item in self.items:
            ts = measure_text_with_backend(self, item.text, self.font_family, self.font_size, "semibold")
            w += max(64.0, ts.width + 24.0) + 4.0
        return Size(max(120.0, w), 38.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        self._item_rects.clear()
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        x = 4.0
        for idx, item in enumerate(self.items):
            is_sel = idx == self.selected_index
            ts = measure_text_with_backend(self, item.text, self.font_family, self.font_size, "semibold")
            iw = max(64.0, ts.width + 24.0)
            rect = Rect(x, 2.0, iw, max(28.0, self.actual_height - 4.0))
            self._item_rects.append((rect, idx))
            if is_sel:
                renderer.draw_rounded_rect(canvas, rect.x, rect.y, rect.width, rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
                renderer.draw_rounded_rect(canvas, rect.x + 12.0, rect.bottom - 3.0, rect.width - 24.0, 3.0, radius=1.5, fill=palette.accent, outline="")
            renderer.draw_text_aligned(
                canvas, item.text, rect.x, rect.y, rect.width, rect.height,
                color=palette.text_primary if is_sel else palette.text_secondary,
                font=make_tk_font(self.font_family, self.font_size, "semibold" if is_sel else "normal"),
            )
            x += iw + 4.0


for _attr_val in SelectorBar.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = SelectorBar
        DependencyProperty._registry[(SelectorBar, _attr_val.name)] = _attr_val
