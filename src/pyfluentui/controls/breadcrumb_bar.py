"""Fluent BreadcrumbBar navigation path control."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment


@dataclass(slots=True)
class BreadcrumbBarItemClickedEventArgs(EventArgs):
    """Arguments emitted when a BreadcrumbBar segment is clicked."""

    item: Any = None
    index: int = -1


class BreadcrumbBar(Control):
    """Displays clickable hierarchical navigation path segments separated by chevrons."""

    items_source_property = DependencyProperty.register(
        "items_source",
        list,
        object,
        PropertyMetadata(default_factory=list, coerce_value_callback=lambda _o, v: list(v) if v is not None else [], affects_measure=True, affects_render=True),
    )
    items_source: list[Any] = items_source_property  # type: ignore[assignment]

    item_clicked: Event[BreadcrumbBarItemClickedEventArgs] = Event()

    def __init__(self, items_source: list[Any] | None = None, **kwargs: Any) -> None:
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._segment_rects: list[tuple[Rect, int, Any]] = []
        super().__init__(items_source=items_source or [], **kwargs)

    def _compute_segments(self) -> list[tuple[Rect, int, Any]]:
        segments: list[tuple[Rect, int, Any]] = []
        x = 4.0
        count = len(self.items_source)
        h = max(24.0, self.actual_height - 4.0)
        for idx, item in enumerate(self.items_source):
            text = str(item)
            weight = "semibold" if idx == count - 1 else "normal"
            ts = measure_text_with_backend(self, text, self.font_family, self.font_size, weight)
            rect = Rect(x, 2.0, ts.width + 8.0, h)
            segments.append((rect, idx, item))
            x += rect.width + (18.0 if idx < count - 1 else 0.0)
        return segments

    def arrange_override(self, final_size: Size) -> Size:
        self._segment_rects = self._compute_segments()
        return final_size

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self.is_enabled:
            if not self._segment_rects:
                self._segment_rects = self._compute_segments()
            for rect, idx, item in self._segment_rects:
                if rect.contains(args.position):
                    self.item_clicked(BreadcrumbBarItemClickedEventArgs(item=item, index=idx))
                    break

    def measure_override(self, available_size: Size) -> Size:
        w = 8.0
        for idx, item in enumerate(self.items_source):
            ts = measure_text_with_backend(self, str(item), self.font_family, self.font_size, "semibold")
            w += ts.width + 8.0
            if idx < len(self.items_source) - 1:
                w += 18.0
        return Size(max(80.0, w), 32.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        self._segment_rects.clear()
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        x = 4.0
        count = len(self.items_source)
        for idx, item in enumerate(self.items_source):
            text = str(item)
            is_last = idx == count - 1
            weight = "semibold" if is_last else "normal"
            ts = measure_text_with_backend(self, text, self.font_family, self.font_size, weight)
            rect = Rect(x, 2.0, ts.width + 8.0, max(24.0, self.actual_height - 4.0))
            self._segment_rects.append((rect, idx, item))
            renderer.draw_text_aligned(
                canvas, text, rect.x, rect.y, rect.width, rect.height,
                color=palette.text_primary if is_last else palette.text_secondary,
                font=make_tk_font(self.font_family, self.font_size, weight),
                h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
            )
            x += rect.width
            if not is_last:
                renderer.draw_chevron(canvas, x + 9.0, self.actual_height / 2.0, 8.0, palette.text_secondary, direction="right")
                x += 18.0


for _attr_val in BreadcrumbBar.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = BreadcrumbBar
        DependencyProperty._registry[(BreadcrumbBar, _attr_val.name)] = _attr_val
