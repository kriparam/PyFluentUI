"""Fluent MenuFlyout, MenuFlyoutItem, ToggleMenuFlyoutItem, and MenuFlyoutSeparator."""

from __future__ import annotations

import tkinter as tk
from typing import Any, Callable

from pyfluentui.core.dependency_property import DependencyObject
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.commands import ICommand
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs, RoutedEventArgs
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import make_tk_font


class MenuFlyoutItemBase(DependencyObject):
    """Base class for MenuFlyout entries."""

    def __init__(self, is_enabled: bool = True) -> None:
        super().__init__()
        self.is_enabled = is_enabled


class MenuFlyoutSeparator(MenuFlyoutItemBase):
    """Horizontal divider inside a MenuFlyout."""

    def __init__(self) -> None:
        super().__init__(is_enabled=False)


class MenuFlyoutItem(MenuFlyoutItemBase):
    """Clickable menu item inside a MenuFlyout."""

    click: Event[RoutedEventArgs] = Event()

    def __init__(
        self,
        text: str = "",
        icon: str | None = None,
        command: ICommand | None = None,
        command_parameter: Any = None,
        shortcut_text: str = "",
        is_enabled: bool = True,
        on_click: Callable[..., Any] | None = None,
    ) -> None:
        super().__init__(is_enabled=is_enabled)
        self.text = text
        self.icon = icon
        self.command = command
        self.command_parameter = command_parameter
        self.shortcut_text = shortcut_text
        if on_click is not None:
            self.click += on_click

    def invoke(self) -> None:
        if not self.is_enabled:
            return
        self.click(RoutedEventArgs(source=self, original_source=self))
        if self.command is not None and self.command.can_execute(self.command_parameter):
            self.command.execute(self.command_parameter)


class ToggleMenuFlyoutItem(MenuFlyoutItem):
    """Checkable menu item inside a MenuFlyout."""

    def __init__(self, text: str = "", is_checked: bool = False, **kwargs: Any) -> None:
        super().__init__(text=text, **kwargs)
        self.is_checked = is_checked

    def invoke(self) -> None:
        if not self.is_enabled:
            return
        self.is_checked = not self.is_checked
        super().invoke()


class MenuFlyout(DependencyObject):
    """Fluent floating menu popup."""

    opened: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(self, items: list[MenuFlyoutItemBase] | None = None) -> None:
        super().__init__()
        self.items: list[MenuFlyoutItemBase] = list(items) if items else []
        self._is_open = False
        self._popup: tk.Toplevel | None = None

    @property
    def is_open(self) -> bool:
        return self._is_open

    def add_item(self, item: MenuFlyoutItemBase) -> None:
        self.items.append(item)

    def show_at(self, target: FrameworkElement) -> None:
        self.hide()
        self._is_open = True
        host = getattr(target, "_host", None)
        if host is not None and hasattr(host.native, "winfo_rootx") and self.items:
            palette = ThemeManager.instance().palette
            w_ref = host.native
            px = w_ref.winfo_rootx()
            py = w_ref.winfo_rooty() + int(target.actual_height) + 2

            row_heights = [9 if isinstance(it, MenuFlyoutSeparator) else 32 for it in self.items]
            pw = 210
            ph = sum(row_heights) + 10

            popup = tk.Toplevel(w_ref)
            popup.wm_overrideredirect(True)
            popup.wm_geometry(f"{pw}x{ph}+{px}+{py}")
            popup.configure(bg=palette.flyout_border)

            canvas = tk.Canvas(popup, bg=palette.flyout_background, highlightthickness=0, bd=0)
            canvas.pack(fill="both", expand=True, padx=1, pady=1)

            def _redraw(hover_idx: int = -1) -> None:
                canvas.delete("all")
                y = 5
                for idx, item in enumerate(self.items):
                    rh = row_heights[idx]
                    if isinstance(item, MenuFlyoutSeparator):
                        canvas.create_line(8, y + 4, pw - 10, y + 4, fill=palette.divider)
                    else:
                        if idx == hover_idx and item.is_enabled:
                            canvas.create_rectangle(4, y, pw - 6, y + rh - 2, fill=palette.subtle_fill_hover, outline="")
                        fg = palette.text_primary if item.is_enabled else palette.text_disabled
                        prefix = "✓ " if isinstance(item, ToggleMenuFlyoutItem) and item.is_checked else (
                            f"{item.icon} " if isinstance(item, MenuFlyoutItem) and item.icon else ""
                        )
                        text = f"{prefix}{getattr(item, 'text', '')}"
                        canvas.create_text(14, y + rh / 2 - 1, text=text, fill=fg, anchor="w", font=make_tk_font("Ubuntu", 12, "normal"))
                        shortcut = getattr(item, "shortcut_text", "")
                        if shortcut:
                            canvas.create_text(pw - 14, y + rh / 2 - 1, text=shortcut, fill=palette.text_secondary, anchor="e", font=make_tk_font("Ubuntu", 10, "normal"))
                    y += rh

            _redraw()

            def _hit_index(ev: tk.Event[Any]) -> int:
                y = 5
                for idx, rh in enumerate(row_heights):
                    if y <= ev.y < y + rh:
                        return idx
                    y += rh
                return -1

            canvas.bind("<Motion>", lambda ev: _redraw(_hit_index(ev)))

            def _on_click(ev: tk.Event[Any]) -> None:
                idx = _hit_index(ev)
                if 0 <= idx < len(self.items):
                    item = self.items[idx]
                    if isinstance(item, MenuFlyoutItem) and item.is_enabled:
                        self.hide()
                        item.invoke()

            canvas.bind("<Button-1>", _on_click)
            popup.bind("<FocusOut>", lambda _e: self.hide())
            popup.bind("<Escape>", lambda _e: self.hide())
            popup.focus_set()
            self._popup = popup

        self.opened(EventArgs())

    def hide(self) -> None:
        if not self._is_open and self._popup is None:
            return
        self._is_open = False
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None
        self.closed(EventArgs())
