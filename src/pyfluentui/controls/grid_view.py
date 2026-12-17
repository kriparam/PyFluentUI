"""Fluent GridView multi-column tile collection control."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.controls.list_view import ItemClickEventArgs, ListView, ListViewSelectionMode
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import Rect, Size


class GridView(ListView):
    """Displays selectable items arranged in a responsive Fluent tile grid."""

    def __init__(
        self,
        items: list[Any] | None = None,
        item_width: float = 120.0,
        item_height: float = 84.0,
        spacing: float = 8.0,
        **kwargs: Any,
    ) -> None:
        self.item_width = item_width
        self.item_height = item_height
        self.spacing = spacing
        self._tile_rects: list[tuple[Rect, int]] = []
        super().__init__(items=items, **kwargs)

    def _index_at(self, px: float, py: float) -> int:
        for rect, idx in self._tile_rects:
            if rect.contains(type("_Pt", (), {"x": px, "y": py})()):  # type: ignore[arg-type]
                return idx
        return -1

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        from pyfluentui.core.ui_element import UIElement

        UIElement._handle_pointer_release(self, args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        for rect, idx in self._tile_rects:
            if rect.contains(args.position):
                item = self.items[idx]
                if self.selection_mode != ListViewSelectionMode.NONE:
                    self.selected_index = idx
                if self.is_item_click_enabled:
                    self.item_click(ItemClickEventArgs(clicked_item=item, index=idx))
                break

    def measure_override(self, available_size: Size) -> Size:
        cols = max(1, int((available_size.width - 16.0) // (self.item_width + self.spacing))) if available_size.width < 1e9 else 3
        rows = max(1, (len(self.items) + cols - 1) // cols)
        return Size(
            max(160.0, cols * (self.item_width + self.spacing) + 16.0),
            max(100.0, rows * (self.item_height + self.spacing) + 16.0),
        )

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        self._tile_rects.clear()
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=4.0, fill=palette.layer, outline=palette.border, outline_width=1.0,
        )
        cols = max(1, int((self.actual_width - 16.0 + self.spacing) // (self.item_width + self.spacing)))
        for idx, item in enumerate(self.items):
            r = idx // cols
            c = idx % cols
            tx = 8.0 + c * (self.item_width + self.spacing)
            ty = 8.0 + r * (self.item_height + self.spacing) - self._scroll_offset
            rect = Rect(tx, ty, self.item_width, self.item_height)
            self._tile_rects.append((rect, idx))
            is_sel = idx == self.selected_index
            is_hover = idx == self._hover_index
            fill = palette.surface if not is_hover else palette.control_fill_secondary
            border = palette.accent if is_sel else palette.card_border
            bw = 2.0 if is_sel else 1.0
            renderer.draw_rounded_rect(canvas, rect.x, rect.y, rect.width, rect.height, radius=6.0, fill=fill, outline=border, outline_width=bw)
            label = self.item_template(item) if self.item_template else str(item)
            renderer.draw_text_aligned(
                canvas, label, rect.x + 6.0, rect.y + 6.0, rect.width - 12.0, rect.height - 12.0,
                color=palette.text_primary, font=make_tk_font(self.font_family, self.font_size, "semibold" if is_sel else "normal"),
            )
