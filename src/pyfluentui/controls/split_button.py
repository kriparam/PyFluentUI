"""Fluent SplitButton control with primary action region and secondary flyout chevron."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import ButtonBase, resolve_interactive_colors, resolve_parent_background
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import Size


class SplitButton(ButtonBase):
    """Dual-part button with independent primary action and flyout chevron."""

    CHEVRON_WIDTH = 30.0

    def __init__(self, content: Any = "", flyout: Any = None, **kwargs: Any) -> None:
        self.flyout = flyout
        super().__init__(content=content, **kwargs)

    def open_flyout(self) -> None:
        if self.flyout is not None and hasattr(self.flyout, "show_at"):
            self.flyout.show_at(self)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        from pyfluentui.core.ui_element import UIElement

        UIElement._handle_pointer_release(self, args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            if args is not None and args.position.x >= self.actual_width - self.CHEVRON_WIDTH:
                self.open_flyout()
            else:
                self.invoke_click()

    def measure_override(self, available_size: Size) -> Size:
        base = super().measure_override(available_size)
        return Size(base.width + self.CHEVRON_WIDTH, base.height)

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
        div_x = max(10.0, self.actual_width - self.CHEVRON_WIDTH)
        canvas.create_line(div_x, 4.0, div_x, max(6.0, self.actual_height - 4.0), fill=border, tags=("fluent",))
        renderer.draw_text_aligned(
            canvas,
            text="" if self.content is None else str(self.content),
            x=self.padding.left,
            y=self.padding.top,
            width=max(0.0, div_x - self.padding.left - 4.0),
            height=max(0.0, self.actual_height - self.padding.vertical),
            color=fg,
            font=make_tk_font(self.font_family, self.font_size, self.font_weight),
            h_align=self.horizontal_content_alignment,
            v_align=self.vertical_content_alignment,
        )
        renderer.draw_chevron(canvas, div_x + self.CHEVRON_WIDTH / 2.0, self.actual_height / 2.0, 10.0, fg, direction="down")
