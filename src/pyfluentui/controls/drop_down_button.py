"""Fluent DropDownButton control opening a Flyout or MenuFlyout on click."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import ButtonBase, resolve_interactive_colors, resolve_parent_background
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import Size


class DropDownButton(ButtonBase):
    """Fluent button with trailing chevron that opens a Flyout on click."""

    def __init__(self, content: Any = "", flyout: Any = None, **kwargs: Any) -> None:
        self.flyout = flyout
        super().__init__(content=content, **kwargs)

    def on_click(self) -> None:
        if self.flyout is not None and hasattr(self.flyout, "show_at"):
            self.flyout.show_at(self)

    def measure_override(self, available_size: Size) -> Size:
        base = super().measure_override(available_size)
        return Size(base.width + 22.0, base.height)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        fill, border, fg, elev = resolve_interactive_colors(self, accent_style=self.accent)
        renderer.draw_fluent_surface(
            canvas,
            width=self.actual_width,
            height=self.actual_height,
            fill=fill,
            border_color=border,
            corner_radius=self.corner_radius,
            border_thickness=self.border_thickness,
            elevation_bottom_color=elev,
            focus_stroke_color=palette.focus_stroke,
            is_focused=self.is_focused,
            bg_color=resolve_parent_background(self),
        )
        renderer.draw_text_aligned(
            canvas,
            text="" if self.content is None else str(self.content),
            x=self.padding.left,
            y=self.padding.top,
            width=max(0.0, self.actual_width - self.padding.horizontal - 18.0),
            height=max(0.0, self.actual_height - self.padding.vertical),
            color=fg,
            font=make_tk_font(self.font_family, self.font_size, self.font_weight),
            h_align=self.horizontal_content_alignment,
            v_align=self.vertical_content_alignment,
        )
        renderer.draw_chevron(canvas, self.actual_width - 14.0, self.actual_height / 2.0, 10.0, fg, direction="down")
