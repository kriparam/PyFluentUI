"""WinUI-inspired Grid layout panel supporting Auto, Pixel, Star (*), and Spans."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.layout.panel import Panel
from pyfluentui.utilities.geometry import Rect, Size, Visibility
from pyfluentui.utilities.validation import coerce_int, validate_non_negative


class GridUnitType(str, Enum):
    """Sizing unit for RowDefinition and ColumnDefinition."""

    AUTO = "auto"
    PIXEL = "pixel"
    STAR = "star"


@dataclass(frozen=True, slots=True)
class GridLength:
    """Represents Auto, pixel, or star (*) Grid dimension."""

    value: float = 1.0
    unit_type: GridUnitType = GridUnitType.STAR

    @property
    def is_auto(self) -> bool:
        return self.unit_type == GridUnitType.AUTO

    @property
    def is_pixel(self) -> bool:
        return self.unit_type == GridUnitType.PIXEL

    @property
    def is_star(self) -> bool:
        return self.unit_type == GridUnitType.STAR

    @classmethod
    def auto(cls) -> GridLength:
        return cls(1.0, GridUnitType.AUTO)

    @classmethod
    def pixel(cls, px: float) -> GridLength:
        return cls(max(0.0, float(px)), GridUnitType.PIXEL)

    @classmethod
    def star(cls, weight: float = 1.0) -> GridLength:
        return cls(max(0.0, float(weight)), GridUnitType.STAR)

    @classmethod
    def parse(cls, value: GridLength | str | int | float) -> GridLength:
        if isinstance(value, cls):
            return value
        if isinstance(value, (int, float)):
            return cls.pixel(float(value))
        if isinstance(value, str):
            s = value.strip().lower()
            if s == "auto":
                return cls.auto()
            if s.endswith("*"):
                num = s[:-1].strip()
                weight = 1.0 if not num else float(num)
                return cls.star(weight)
            return cls.pixel(float(s))
        raise ValueError(f"Cannot parse GridLength from {value!r}")


@dataclass
class RowDefinition:
    """Defines height constraints for a Grid row."""

    height: GridLength = GridLength(1.0, GridUnitType.STAR)
    min_height: float = 0.0
    max_height: float = math.inf
    actual_height: float = 0.0

    def __init__(
        self,
        height: GridLength | str | int | float = "*",
        min_height: float = 0.0,
        max_height: float = math.inf,
    ) -> None:
        self.height = GridLength.parse(height)
        self.min_height = max(0.0, float(min_height))
        self.max_height = float(max_height)
        self.actual_height = 0.0


@dataclass
class ColumnDefinition:
    """Defines width constraints for a Grid column."""

    width: GridLength = GridLength(1.0, GridUnitType.STAR)
    min_width: float = 0.0
    max_width: float = math.inf
    actual_width: float = 0.0

    def __init__(
        self,
        width: GridLength | str | int | float = "*",
        min_width: float = 0.0,
        max_width: float = math.inf,
    ) -> None:
        self.width = GridLength.parse(width)
        self.min_width = max(0.0, float(min_width))
        self.max_width = float(max_width)
        self.actual_width = 0.0


class Grid(Panel):
    """Flexible rows-and-columns layout panel with Auto, Pixel, Star, and Span support."""

    row_property = DependencyProperty.register_attached(
        "row", int, object, PropertyMetadata(default_value=0, coerce_value_callback=lambda _o, v: max(0, coerce_int(v)))
    )
    column_property = DependencyProperty.register_attached(
        "column", int, object, PropertyMetadata(default_value=0, coerce_value_callback=lambda _o, v: max(0, coerce_int(v)))
    )
    row_span_property = DependencyProperty.register_attached(
        "row_span", int, object, PropertyMetadata(default_value=1, coerce_value_callback=lambda _o, v: max(1, coerce_int(v)))
    )
    column_span_property = DependencyProperty.register_attached(
        "column_span", int, object, PropertyMetadata(default_value=1, coerce_value_callback=lambda _o, v: max(1, coerce_int(v)))
    )

    row_spacing_property = DependencyProperty.register(
        "row_spacing", float, object, PropertyMetadata(default_value=0.0, validate_value_callback=validate_non_negative, affects_measure=True, affects_arrange=True)
    )
    column_spacing_property = DependencyProperty.register(
        "column_spacing", float, object, PropertyMetadata(default_value=0.0, validate_value_callback=validate_non_negative, affects_measure=True, affects_arrange=True)
    )

    row_spacing: float = row_spacing_property  # type: ignore[assignment]
    column_spacing: float = column_spacing_property  # type: ignore[assignment]

    def __init__(
        self,
        row_definitions: list[RowDefinition | str | int | float] | None = None,
        column_definitions: list[ColumnDefinition | str | int | float] | None = None,
        row_spacing: float = 0.0,
        column_spacing: float = 0.0,
        **kwargs: Any,
    ) -> None:
        self.row_definitions: list[RowDefinition] = [
            r if isinstance(r, RowDefinition) else RowDefinition(r)
            for r in (row_definitions or [])
        ]
        self.column_definitions: list[ColumnDefinition] = [
            c if isinstance(c, ColumnDefinition) else ColumnDefinition(c)
            for c in (column_definitions or [])
        ]
        super().__init__(row_spacing=row_spacing, column_spacing=column_spacing, **kwargs)

    @staticmethod
    def set_row(element: FrameworkElement, row: int) -> None:
        element.set_attached_value("Grid.row", max(0, int(row)))

    @staticmethod
    def get_row(element: FrameworkElement) -> int:
        return int(element.get_attached_value("Grid.row", 0))

    @staticmethod
    def set_column(element: FrameworkElement, col: int) -> None:
        element.set_attached_value("Grid.column", max(0, int(col)))

    @staticmethod
    def get_column(element: FrameworkElement) -> int:
        return int(element.get_attached_value("Grid.column", 0))

    @staticmethod
    def set_row_span(element: FrameworkElement, span: int) -> None:
        element.set_attached_value("Grid.row_span", max(1, int(span)))

    @staticmethod
    def get_row_span(element: FrameworkElement) -> int:
        return int(element.get_attached_value("Grid.row_span", 1))

    @staticmethod
    def set_column_span(element: FrameworkElement, span: int) -> None:
        element.set_attached_value("Grid.column_span", max(1, int(span)))

    @staticmethod
    def get_column_span(element: FrameworkElement) -> int:
        return int(element.get_attached_value("Grid.column_span", 1))

    def add_child(
        self,
        child: FrameworkElement,
        row: int | None = None,
        column: int | None = None,
        row_span: int | None = None,
        column_span: int | None = None,
    ) -> FrameworkElement:
        if row is not None:
            self.set_row(child, row)
        if column is not None:
            self.set_column(child, column)
        if row_span is not None:
            self.set_row_span(child, row_span)
        if column_span is not None:
            self.set_column_span(child, column_span)
        return super().add_child(child)

    def _effective_defs(self) -> tuple[list[RowDefinition], list[ColumnDefinition]]:
        rows = self.row_definitions if self.row_definitions else [RowDefinition("*")]
        cols = self.column_definitions if self.column_definitions else [ColumnDefinition("*")]
        return rows, cols

    def _resolve_tracks(
        self,
        defs: list[Any],
        is_row: bool,
        available_span: float,
        spacing: float,
        children: list[FrameworkElement],
    ) -> list[float]:
        n = len(defs)
        sizes = [0.0] * n
        total_spacing = spacing * max(0, n - 1)
        remaining = max(0.0, available_span - total_spacing) if not math.isinf(available_span) else math.inf

        # 1. Fixed pixel tracks
        for i, d in enumerate(defs):
            gl: GridLength = d.height if is_row else d.width
            min_s = d.min_height if is_row else d.min_width
            max_s = d.max_height if is_row else d.max_width
            if gl.is_pixel:
                sizes[i] = max(min_s, min(gl.value, max_s))
                if not math.isinf(remaining):
                    remaining = max(0.0, remaining - sizes[i])

        # 2. Auto tracks (single-span items first, then distribute multi-span shortage)
        for child in children:
            if child.visibility == Visibility.COLLAPSED:
                continue
            idx = min(n - 1, self.get_row(child) if is_row else self.get_column(child))
            span = min(n - idx, self.get_row_span(child) if is_row else self.get_column_span(child))
            if span == 1:
                gl = defs[idx].height if is_row else defs[idx].width
                if gl.is_auto:
                    child_dim = child.desired_size.height if is_row else child.desired_size.width
                    min_s = defs[idx].min_height if is_row else defs[idx].min_width
                    max_s = defs[idx].max_height if is_row else defs[idx].max_width
                    sizes[idx] = max(sizes[idx], max(min_s, min(child_dim, max_s)))

        for i, d in enumerate(defs):
            gl = d.height if is_row else d.width
            if gl.is_auto:
                min_s = d.min_height if is_row else d.min_width
                max_s = d.max_height if is_row else d.max_width
                sizes[i] = max(min_s, min(sizes[i], max_s))
                if not math.isinf(remaining):
                    remaining = max(0.0, remaining - sizes[i])

        # 3. Star tracks
        star_indices = [
            i for i, d in enumerate(defs) if (d.height if is_row else d.width).is_star
        ]
        if star_indices:
            total_stars = sum((defs[i].height if is_row else defs[i].width).value for i in star_indices)
            if math.isinf(remaining):
                # Measure pass with infinite space: size star tracks to fit children
                for child in children:
                    if child.visibility == Visibility.COLLAPSED:
                        continue
                    idx = min(n - 1, self.get_row(child) if is_row else self.get_column(child))
                    span = min(n - idx, self.get_row_span(child) if is_row else self.get_column_span(child))
                    if span == 1 and idx in star_indices:
                        cd = child.desired_size.height if is_row else child.desired_size.width
                        sizes[idx] = max(sizes[idx], cd)
            elif total_stars > 0:
                unit = remaining / total_stars
                for i in star_indices:
                    w = (defs[i].height if is_row else defs[i].width).value
                    min_s = defs[i].min_height if is_row else defs[i].min_width
                    max_s = defs[i].max_height if is_row else defs[i].max_width
                    sizes[i] = max(min_s, min(unit * w, max_s))

        return sizes

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        avail_w = max(0.0, available_size.width - pad.horizontal) if not math.isinf(available_size.width) else math.inf
        avail_h = max(0.0, available_size.height - pad.vertical) if not math.isinf(available_size.height) else math.inf
        rows, cols = self._effective_defs()

        # Initial child measure pass with available constraints
        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.measure(Size(0.0, 0.0))
                continue
            r = min(len(rows) - 1, self.get_row(child))
            c = min(len(cols) - 1, self.get_column(child))
            rs = min(len(rows) - r, self.get_row_span(child))
            cs = min(len(cols) - c, self.get_column_span(child))
            cw = avail_w if cs > 1 or cols[c].width.is_star else (cols[c].width.value if cols[c].width.is_pixel else avail_w)
            ch = avail_h if rs > 1 or rows[r].height.is_star else (rows[r].height.value if rows[r].height.is_pixel else avail_h)
            child.measure(Size(cw, ch))

        col_widths = self._resolve_tracks(cols, False, avail_w, self.column_spacing, self._children)
        row_heights = self._resolve_tracks(rows, True, avail_h, self.row_spacing, self._children)

        # Re-measure star children with resolved cell dimensions
        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                continue
            r = min(len(rows) - 1, self.get_row(child))
            c = min(len(cols) - 1, self.get_column(child))
            rs = min(len(rows) - r, self.get_row_span(child))
            cs = min(len(cols) - c, self.get_column_span(child))
            cell_w = sum(col_widths[c : c + cs]) + self.column_spacing * max(0, cs - 1)
            cell_h = avail_h if (math.isinf(avail_h) or rows[r].height.is_auto or rs > 1) else (sum(row_heights[r : r + rs]) + self.row_spacing * max(0, rs - 1))
            child.measure(Size(cell_w, cell_h))

        row_heights = self._resolve_tracks(rows, True, avail_h, self.row_spacing, self._children)
        total_w = sum(col_widths) + self.column_spacing * max(0, len(cols) - 1) + pad.horizontal
        total_h = sum(row_heights) + self.row_spacing * max(0, len(rows) - 1) + pad.vertical
        return Size(total_w, total_h)

    def arrange_override(self, final_size: Size) -> Size:
        pad = self.padding
        inner_w = max(0.0, final_size.width - pad.horizontal)
        inner_h = max(0.0, final_size.height - pad.vertical)
        rows, cols = self._effective_defs()

        col_widths = self._resolve_tracks(cols, False, inner_w, self.column_spacing, self._children)
        row_heights = self._resolve_tracks(rows, True, inner_h, self.row_spacing, self._children)

        for i, c in enumerate(cols):
            c.actual_width = col_widths[i]
        for i, r in enumerate(rows):
            r.actual_height = row_heights[i]

        col_offsets = [pad.left]
        for i in range(len(col_widths) - 1):
            col_offsets.append(col_offsets[-1] + col_widths[i] + self.column_spacing)

        row_offsets = [pad.top]
        for i in range(len(row_heights) - 1):
            row_offsets.append(row_offsets[-1] + row_heights[i] + self.row_spacing)

        for child in self._children:
            if child.visibility == Visibility.COLLAPSED:
                child.arrange(Rect(0.0, 0.0, 0.0, 0.0))
                continue
            r = min(len(rows) - 1, self.get_row(child))
            c = min(len(cols) - 1, self.get_column(child))
            rs = min(len(rows) - r, self.get_row_span(child))
            cs = min(len(cols) - c, self.get_column_span(child))
            cw = sum(col_widths[c : c + cs]) + self.column_spacing * max(0, cs - 1)
            ch = sum(row_heights[r : r + rs]) + self.row_spacing * max(0, rs - 1)
            child.arrange(Rect(col_offsets[c], row_offsets[r], cw, ch))

        return final_size


for _attr_val in Grid.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Grid
        if _attr_val.is_attached:
            DependencyProperty._attached_registry[f"Grid.{_attr_val.name}"] = _attr_val
        else:
            DependencyProperty._registry[(Grid, _attr_val.name)] = _attr_val
