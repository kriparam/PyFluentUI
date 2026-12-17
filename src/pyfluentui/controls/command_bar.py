"""Fluent CommandBar toolbar control with primary commands and overflow menu."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.controls.app_bar_button import AppBarButton, AppBarSeparator
from pyfluentui.controls.menu_flyout import MenuFlyout, MenuFlyoutItem, MenuFlyoutSeparator
from pyfluentui.core.control import Control
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import Rect, Size


class CommandBar(Control):
    """Fluent horizontal command toolbar with primary commands and overflow '...' flyout."""

    def __init__(
        self,
        primary_commands: list[Any] | None = None,
        secondary_commands: list[Any] | None = None,
        **kwargs: Any,
    ) -> None:
        self.primary_commands: list[Any] = list(primary_commands) if primary_commands else []
        self.secondary_commands: list[Any] = list(secondary_commands) if secondary_commands else []
        self._more_rect: Rect | None = None
        super().__init__(**kwargs)
        for cmd in self.primary_commands:
            if isinstance(cmd, FrameworkElement):
                cmd.set_parent(self)

    def add_primary_command(self, cmd: Any) -> None:
        self.primary_commands.append(cmd)
        if isinstance(cmd, FrameworkElement):
            cmd.set_parent(self)
        self.invalidate_measure()

    def _iter_child_elements(self) -> list[Any]:
        return [c for c in self.primary_commands if isinstance(c, FrameworkElement)]

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self._more_rect is not None and self.secondary_commands:
            if self._more_rect.contains(args.position):
                menu = MenuFlyout()
                for sc in self.secondary_commands:
                    if isinstance(sc, AppBarSeparator):
                        menu.add_item(MenuFlyoutSeparator())
                    elif isinstance(sc, AppBarButton):
                        menu.add_item(MenuFlyoutItem(text=sc.label or str(sc.content), on_click=sc.invoke_click))
                    elif isinstance(sc, MenuFlyoutItem):
                        menu.add_item(sc)
                menu.show_at(self)

    def measure_override(self, available_size: Size) -> Size:
        total_w = 8.0
        max_h = 48.0
        for cmd in self.primary_commands:
            if isinstance(cmd, FrameworkElement):
                s = cmd.measure(available_size)
                total_w += s.width + 4.0
                max_h = max(max_h, s.height)
            elif isinstance(cmd, AppBarSeparator):
                total_w += cmd.width
        if self.secondary_commands:
            total_w += 36.0
        return Size(total_w, max_h)

    def arrange_override(self, final_size: Size) -> Size:
        x = 6.0
        for cmd in self.primary_commands:
            if isinstance(cmd, FrameworkElement):
                w = cmd.desired_size.width
                cmd.arrange(Rect(x, 2.0, w, max(0.0, final_size.height - 4.0)))
                x += w + 4.0
            elif isinstance(cmd, AppBarSeparator):
                x += cmd.width
        return final_size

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
        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=4.0, fill=palette.layer, outline=palette.divider, outline_width=1.0,
        )
        x = 6.0
        for cmd in self.primary_commands:
            if isinstance(cmd, FrameworkElement):
                x += cmd.actual_width + 4.0
            elif isinstance(cmd, AppBarSeparator):
                cx = x + cmd.width / 2.0
                canvas.create_line(cx, 10.0, cx, self.actual_height - 10.0, fill=palette.divider, tags=("fluent",))
                x += cmd.width
        if self.secondary_commands:
            self._more_rect = Rect(max(0.0, self.actual_width - 36.0), 6.0, 30.0, max(24.0, self.actual_height - 12.0))
            renderer.draw_text_aligned(
                canvas, "⋯", self._more_rect.x, self._more_rect.y, self._more_rect.width, self._more_rect.height,
                color=palette.text_primary, font=make_tk_font(self.font_family, 14, "normal"),
            )
        else:
            self._more_rect = None
