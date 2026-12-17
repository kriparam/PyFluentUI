"""Fluent DataGrid tabular data control with sortable columns and row selection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs, SelectionChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment


@dataclass
class DataGridColumn:
    """Column definition for DataGrid."""

    header: str
    binding: str
    width: float = 120.0
    sortable: bool = True


@dataclass(slots=True)
class DataGridSortingEventArgs(EventArgs):
    """Arguments emitted when a DataGrid column header is clicked for sorting."""

    column: DataGridColumn
    ascending: bool


class DataGrid(Control):
    """Fluent tabular grid control supporting column sorting, row selection, and dict/object items."""

    selection_changed: Event[SelectionChangedEventArgs] = Event()
    sorting: Event[DataGridSortingEventArgs] = Event()

    HEADER_HEIGHT = 36.0
    ROW_HEIGHT = 32.0

    def __init__(
        self,
        columns: list[DataGridColumn] | None = None,
        items_source: list[Any] | None = None,
        **kwargs: Any,
    ) -> None:
        self.columns: list[DataGridColumn] = list(columns) if columns else []
        self._items_source: list[Any] = list(items_source) if items_source else []
        self._selected_index: int = -1
        self._sort_col: DataGridColumn | None = None
        self._sort_asc: bool = True
        self._header_rects: list[tuple[Rect, DataGridColumn]] = []
        super().__init__(**kwargs)

    @property
    def items_source(self) -> list[Any]:
        return self._items_source

    @items_source.setter
    def items_source(self, value: list[Any] | None) -> None:
        self._items_source = list(value) if value else []
        self.invalidate_measure()
        self.invalidate_visual()

    @property
    def selected_index(self) -> int:
        return self._selected_index

    @selected_index.setter
    def selected_index(self, idx: int) -> None:
        if idx == self._selected_index:
            return
        old = self._selected_index
        self._selected_index = idx
        item = self._items_source[idx] if 0 <= idx < len(self._items_source) else None
        self.selection_changed(
            SelectionChangedEventArgs(
                source=self, original_source=self,
                added_items=[item] if item is not None else [],
                removed_items=[], old_index=old, new_index=idx,
            )
        )
        self.invalidate_visual()

    @property
    def selected_item(self) -> Any:
        if 0 <= self._selected_index < len(self._items_source):
            return self._items_source[self._selected_index]
        return None

    def _cell_value(self, item: Any, binding: str) -> Any:
        if isinstance(item, dict):
            return item.get(binding, "")
        return getattr(item, binding, "")

    def sort_by(self, column: DataGridColumn) -> None:
        if not column.sortable:
            return
        if self._sort_col is column:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col = column
            self._sort_asc = True
        self._items_source.sort(
            key=lambda row: str(self._cell_value(row, column.binding)),
            reverse=not self._sort_asc,
        )
        self.sorting(DataGridSortingEventArgs(column=column, ascending=self._sort_asc))
        self.invalidate_visual()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        if args.position.y <= self.HEADER_HEIGHT:
            for rect, col in self._header_rects:
                if rect.contains(args.position):
                    self.sort_by(col)
                    break
        else:
            idx = int((args.position.y - self.HEADER_HEIGHT) // self.ROW_HEIGHT)
            if 0 <= idx < len(self._items_source):
                self.selected_index = idx

    def measure_override(self, available_size: Size) -> Size:
        total_w = sum(c.width for c in self.columns) if self.columns else 320.0
        total_h = self.HEADER_HEIGHT + max(3, len(self._items_source)) * self.ROW_HEIGHT
        return Size(max(240.0, total_w), total_h)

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

        usable_w = max(1.0, self.actual_width - 1.0)
        usable_h = max(1.0, self.actual_height - 1.0)
        hdr_tok = TypographyTokenResolver.resolve("data_grid_header", self.font_family)
        cell_tok = TypographyTokenResolver.resolve("data_grid_cell", self.font_family)
        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, usable_w, usable_h,
            radius=4.0, fill=palette.layer_alt, outline=palette.border, outline_width=1.0,
        )
        canvas.create_rectangle(1, 1, max(2, usable_w - 1), self.HEADER_HEIGHT, fill=palette.layer, outline="", tags=("fluent",))
        canvas.create_line(0, self.HEADER_HEIGHT, usable_w, self.HEADER_HEIGHT, fill=palette.divider, tags=("fluent",))

        x = 0.0
        for col in self.columns:
            rect = Rect(x, 0.0, col.width, self.HEADER_HEIGHT)
            self._header_rects.append((rect, col))
            sort_ind = (" ▲" if self._sort_asc else " ▼") if col is self._sort_col else ""
            renderer.draw_text_aligned(
                canvas, col.header + sort_ind, x + 10.0, 0.0, max(0.0, col.width - 16.0), self.HEADER_HEIGHT,
                color=palette.text_primary, font=make_tk_font(hdr_tok.font_family, hdr_tok.font_size, hdr_tok.font_weight),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )
            x += col.width
            canvas.create_line(x, 6.0, x, self.HEADER_HEIGHT - 6.0, fill=palette.divider, tags=("fluent",))

        for r_idx, row in enumerate(self._items_source):
            ry = self.HEADER_HEIGHT + r_idx * self.ROW_HEIGHT
            if ry > usable_h:
                break
            is_sel = r_idx == self._selected_index
            if is_sel:
                canvas.create_rectangle(2, ry + 1, max(3, usable_w - 2), ry + self.ROW_HEIGHT - 1, fill=palette.subtle_fill_hover, outline="", tags=("fluent",))
                canvas.create_rectangle(2, ry + 6, 5, ry + self.ROW_HEIGHT - 6, fill=palette.accent, outline="", tags=("fluent",))
            elif r_idx % 2 == 1:
                canvas.create_rectangle(2, ry, max(3, usable_w - 2), ry + self.ROW_HEIGHT, fill=palette.surface_secondary, outline="", tags=("fluent",))

            cx = 0.0
            for col in self.columns:
                val = str(self._cell_value(row, col.binding))
                renderer.draw_text_aligned(
                    canvas, val, cx + 10.0, ry, max(0.0, col.width - 16.0), self.ROW_HEIGHT,
                    color=palette.text_primary, font=make_tk_font(cell_tok.font_family, cell_tok.font_size, cell_tok.font_weight),
                    h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
                )
                cx += col.width
