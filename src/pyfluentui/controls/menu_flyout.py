"""Fluent MenuFlyout, MenuFlyoutItem, MenuFlyoutSubItem, ToggleMenuFlyoutItem, and MenuFlyoutSeparator."""

from __future__ import annotations

import tkinter as tk
from typing import Any, Callable

from pyfluentui.backend.canvas_renderer import CanvasRenderer
from pyfluentui.core.dependency_property import DependencyObject
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.commands import ICommand
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs, RoutedEventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font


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


class MenuFlyoutSubItem(MenuFlyoutItemBase):
    """Cascading submenu container item inside a MenuFlyout."""

    def __init__(
        self,
        text: str = "",
        icon: str | None = None,
        items: list[MenuFlyoutItemBase] | None = None,
        is_enabled: bool = True,
    ) -> None:
        super().__init__(is_enabled=is_enabled)
        self.text = text
        self.icon = icon
        self.items: list[MenuFlyoutItemBase] = list(items) if items else []

    def add_item(self, item: MenuFlyoutItemBase) -> None:
        self.items.append(item)


class MenuFlyout(DependencyObject):
    """Fluent floating menu popup."""

    opened: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(self, items: list[MenuFlyoutItemBase] | None = None) -> None:
        super().__init__()
        self.items: list[MenuFlyoutItemBase] = list(items) if items else []
        self._is_open = False
        self._popup: tk.Toplevel | None = None
        self._sub_popup: tk.Toplevel | None = None
        self._active_sub_idx: int = -1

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
            w_ref = host.native
            px = w_ref.winfo_rootx()
            py = w_ref.winfo_rooty() + int(target.actual_height) + 2
            self._popup = self._open_menu_popup(w_ref, self.items, px, py, is_root=True)
        self.opened(EventArgs())

    def _open_menu_popup(
        self,
        parent_widget: tk.Misc,
        menu_items: list[MenuFlyoutItemBase],
        px: int,
        py: int,
        is_root: bool = False,
    ) -> tk.Toplevel:
        palette = ThemeManager.instance().palette
        geom = GeometryResolver.resolve("menu_flyout")
        item_tok = TypographyTokenResolver.resolve("menu_item")
        sc_tok = TypographyTokenResolver.resolve("menu_shortcut")
        renderer = CanvasRenderer()

        row_h_std = int(geom.default_height)
        row_heights = [9 if isinstance(it, MenuFlyoutSeparator) else row_h_std for it in menu_items]
        pw = int(max(geom.min_width, 232))
        ph = sum(row_heights) + 10

        popup = tk.Toplevel(parent_widget)
        popup.wm_overrideredirect(True)
        popup.wm_geometry(f"{pw}x{ph}+{px}+{py}")
        popup.configure(bg=palette.flyout_border)

        canvas = tk.Canvas(popup, bg=palette.flyout_background, highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True, padx=1, pady=1)

        def _row_y(target_idx: int) -> int:
            return 5 + sum(row_heights[:target_idx])

        has_any_prefix = any(
            isinstance(it, ToggleMenuFlyoutItem) or getattr(it, "icon", None) is not None
            for it in menu_items
        )
        text_x = 36.0 if has_any_prefix else 14.0

        def _redraw(hover_idx: int = -1) -> None:
            canvas.delete("all")
            y = 5
            for idx, item in enumerate(menu_items):
                rh = row_heights[idx]
                if isinstance(item, MenuFlyoutSeparator):
                    canvas.create_line(10, y + 4, pw - 12, y + 4, fill=palette.divider)
                else:
                    if idx == hover_idx and item.is_enabled:
                        renderer.draw_rounded_rect(
                            canvas, 4.0, float(y), float(pw - 10), float(rh - 2),
                            radius=4.0, fill=palette.subtle_fill_hover, outline="",
                        )
                    fg = palette.text_primary if item.is_enabled else palette.text_disabled
                    if isinstance(item, ToggleMenuFlyoutItem) and item.is_checked:
                        renderer.draw_checkmark(canvas, 20.0, y + rh / 2.0, 14.0, fg, width=1.8)
                    elif getattr(item, "icon", None) is not None:
                        renderer.draw_vector_icon(canvas, getattr(item, "icon"), 12.0, y + (rh - 15.0) / 2.0, 15.0, fg)

                    canvas.create_text(
                        text_x,
                        y + rh / 2 - 0.5,
                        text=getattr(item, "text", ""),
                        fill=fg,
                        anchor="w",
                        font=make_tk_font(item_tok.font_family, item_tok.font_size, item_tok.font_weight),
                    )
                    if isinstance(item, MenuFlyoutSubItem):
                        renderer.draw_chevron(
                            canvas,
                            cx=pw - 18.0,
                            cy=y + rh / 2.0,
                            size=9.0,
                            color=palette.text_secondary if item.is_enabled else palette.text_disabled,
                            direction="right",
                        )
                    else:
                        shortcut = getattr(item, "shortcut_text", "")
                        if shortcut:
                            canvas.create_text(
                                pw - 14,
                                y + rh / 2 - 0.5,
                                text=shortcut,
                                fill=palette.text_secondary if item.is_enabled else palette.text_disabled,
                                anchor="e",
                                font=make_tk_font(sc_tok.font_family, sc_tok.font_size, sc_tok.font_weight),
                            )
                y += rh

        _redraw()

        def _hit_index(ev: tk.Event[Any]) -> int:
            y = 5
            for idx, rh in enumerate(row_heights):
                if y <= ev.y < y + rh:
                    return idx
                y += rh
            return -1

        def _on_motion(ev: tk.Event[Any]) -> None:
            idx = _hit_index(ev)
            _redraw(idx)
            if is_root and 0 <= idx < len(menu_items):
                item = menu_items[idx]
                if isinstance(item, MenuFlyoutSubItem) and item.is_enabled and item.items:
                    if self._active_sub_idx != idx:
                        self._close_sub_popup()
                        self._active_sub_idx = idx
                        self._sub_popup = self._open_menu_popup(
                            popup, item.items, px + pw - 2, py + _row_y(idx), is_root=False
                        )
                elif self._active_sub_idx != -1 and not isinstance(item, MenuFlyoutSubItem):
                    self._close_sub_popup()

        def _on_click(ev: tk.Event[Any]) -> None:
            idx = _hit_index(ev)
            if 0 <= idx < len(menu_items):
                item = menu_items[idx]
                if isinstance(item, MenuFlyoutSubItem) and item.is_enabled and item.items:
                    if is_root:
                        self._close_sub_popup()
                        self._active_sub_idx = idx
                        self._sub_popup = self._open_menu_popup(
                            popup, item.items, px + pw - 2, py + _row_y(idx), is_root=False
                        )
                elif isinstance(item, MenuFlyoutItem) and item.is_enabled:
                    self.hide()
                    item.invoke()

        canvas.bind("<Motion>", _on_motion)
        canvas.bind("<Button-1>", _on_click)
        if is_root:
            def _on_focus_out(_ev: Any) -> None:
                if self._sub_popup is None:
                    self.hide()

            popup.bind("<FocusOut>", _on_focus_out)
            popup.focus_set()
        popup.bind("<Escape>", lambda _e: self.hide())
        return popup

    def _close_sub_popup(self) -> None:
        self._active_sub_idx = -1
        if self._sub_popup is not None:
            try:
                self._sub_popup.destroy()
            except Exception:
                pass
            self._sub_popup = None

    def hide(self) -> None:
        self._close_sub_popup()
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
