"""Fluent IconElement, SymbolIcon, FontIcon, ImageIcon, and PathIcon controls."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.controls.image import Image
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.icons.icon_registry import IconRegistry
from pyfluentui.icons.icon_source import PathIconSource, Symbol
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, VerticalAlignment


class IconElement(Control):
    """Base class for icon controls."""

    def __init__(self, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        if "width" not in kwargs:
            kwargs["width"] = 20.0
        if "height" not in kwargs:
            kwargs["height"] = 20.0
        super().__init__(**kwargs)

    def measure_override(self, available_size: Size) -> Size:
        return Size(20.0, 20.0)


class SymbolIcon(IconElement):
    """Displays a symbol icon resolved via IconRegistry."""

    symbol_property = DependencyProperty.register(
        "symbol", Any, object, PropertyMetadata(default_value=Symbol.HOME, affects_render=True)
    )
    symbol: Symbol | str = symbol_property  # type: ignore[assignment]

    def __init__(self, symbol: Symbol | str = Symbol.HOME, **kwargs: Any) -> None:
        super().__init__(symbol=symbol, **kwargs)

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
        fg = palette.text_disabled if not self.is_enabled else resolve_brush_color(self.foreground, palette.text_primary)
        resolved = IconRegistry.instance().resolve(self.symbol)
        if isinstance(resolved, PathIconSource):
            _draw_path_points(canvas, resolved.points, self.actual_width, self.actual_height, fg, resolved.closed, resolved.stroke_width)
            return
        glyph = IconRegistry.instance().get_glyph(self.symbol)
        renderer.draw_text_aligned(
            canvas, glyph, 0.0, 0.0, self.actual_width, self.actual_height,
            color=fg, font=make_tk_font(self.font_family, self.font_size, "normal"),
            h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
        )


class FontIcon(IconElement):
    """Displays an icon from a font glyph string."""

    glyph_property = DependencyProperty.register(
        "glyph", str, object, PropertyMetadata(default_value="?", affects_render=True)
    )
    glyph: str = glyph_property  # type: ignore[assignment]

    def __init__(self, glyph: str = "?", **kwargs: Any) -> None:
        super().__init__(glyph=glyph, **kwargs)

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
        fg = palette.text_disabled if not self.is_enabled else resolve_brush_color(self.foreground, palette.text_primary)
        renderer.draw_text_aligned(
            canvas, self.glyph, 0.0, 0.0, self.actual_width, self.actual_height,
            color=fg, font=make_tk_font(self.font_family, self.font_size, "normal"),
            h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
        )


class PathIcon(IconElement):
    """Displays a custom vector icon scaled from a 24x24 viewbox."""

    data_property = DependencyProperty.register(
        "data", Any, object, PropertyMetadata(default_factory=tuple, affects_render=True)
    )
    data: tuple[tuple[float, float], ...] = data_property  # type: ignore[assignment]

    def __init__(self, data: tuple[tuple[float, float], ...] = (), closed: bool = True, **kwargs: Any) -> None:
        self.closed = closed
        super().__init__(data=tuple(data), **kwargs)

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
        fg = palette.text_disabled if not self.is_enabled else resolve_brush_color(self.foreground, palette.text_primary)
        _draw_path_points(canvas, self.data, self.actual_width, self.actual_height, fg, self.closed, 1.5)


class ImageIcon(Image):
    """Icon control backed by an image source."""

    def __init__(self, source: Any = None, **kwargs: Any) -> None:
        kwargs.setdefault("width", 20.0)
        kwargs.setdefault("height", 20.0)
        super().__init__(source=source, **kwargs)


def _draw_path_points(
    canvas: Any,
    points: tuple[tuple[float, float], ...],
    width: float,
    height: float,
    color: str,
    closed: bool,
    stroke_width: float,
) -> None:
    if len(points) < 2:
        return
    sx = width / 24.0
    sy = height / 24.0
    flat: list[float] = []
    for px, py in points:
        flat.extend([px * sx, py * sy])
    if closed and len(points) >= 3:
        canvas.create_polygon(*flat, fill=color, outline="", tags=("fluent",))
    else:
        canvas.create_line(*flat, fill=color, width=stroke_width, capstyle="round", joinstyle="round", tags=("fluent",))


for _cls in (SymbolIcon, FontIcon, PathIcon):
    for _attr_val in _cls.__dict__.values():
        if isinstance(_attr_val, DependencyProperty):
            _attr_val.owner_type = _cls
            DependencyProperty._registry[(_cls, _attr_val.name)] = _attr_val
