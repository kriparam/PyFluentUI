"""Fluent TeachingTip contextual callout control."""

from __future__ import annotations

import tkinter as tk
from typing import Any

from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.validation import coerce_bool


class TeachingTip(DependencyObject):
    """Fluent contextual tip callout with title, subtitle, and action/close buttons."""

    is_open_property = DependencyProperty.register(
        "is_open",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_is_open_changed(a.new_value),
        ),
    )

    is_open: bool = is_open_property  # type: ignore[assignment]

    action_button_click: Event[EventArgs] = Event()
    close_button_click: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(
        self,
        title: str = "",
        subtitle: str = "",
        target: FrameworkElement | None = None,
        action_button_content: str = "",
        close_button_content: str = "Got it",
        is_open: bool = False,
    ) -> None:
        super().__init__()
        self.title = title
        self.subtitle = subtitle
        self.target = target
        self.action_button_content = action_button_content
        self.close_button_content = close_button_content
        self._popup: tk.Toplevel | None = None
        self.is_open = is_open

    def _on_is_open_changed(self, is_open: bool) -> None:
        if is_open:
            self._show_popup()
        else:
            self._close_popup()
            self.closed(EventArgs())

    def _show_popup(self) -> None:
        self._close_popup()
        if self.target is None:
            return
        host = getattr(self.target, "_host", None)
        if host is None or not hasattr(host.native, "winfo_rootx"):
            return
        palette = ThemeManager.instance().palette
        w_ref = host.native
        px = w_ref.winfo_rootx()
        py = w_ref.winfo_rooty() + int(self.target.actual_height) + 8

        popup = tk.Toplevel(w_ref)
        popup.wm_overrideredirect(True)
        popup.wm_geometry(f"+{px}+{py}")
        popup.configure(bg=palette.flyout_border)

        frame = tk.Frame(popup, bg=palette.flyout_background, padx=16, pady=12)
        frame.pack(padx=1, pady=1)
        if self.title:
            tk.Label(
                frame,
                text=self.title,
                bg=palette.flyout_background,
                fg=palette.text_primary,
                font=make_tk_font("Ubuntu", 13, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(0, 4))
        if self.subtitle:
            tk.Label(
                frame,
                text=self.subtitle,
                bg=palette.flyout_background,
                fg=palette.text_secondary,
                font=make_tk_font("Ubuntu", 11, "normal"),
                wraplength=260,
                justify="left",
                anchor="w",
            ).pack(fill="x", pady=(0, 10))

        btn_row = tk.Frame(frame, bg=palette.flyout_background)
        btn_row.pack(fill="x")
        if self.action_button_content:
            tk.Button(
                btn_row,
                text=self.action_button_content,
                bg=palette.accent,
                fg=palette.text_on_accent,
                bd=0,
                padx=12,
                pady=4,
                command=lambda: self.action_button_click(EventArgs()),
            ).pack(side="left", padx=(0, 8))
        if self.close_button_content:
            tk.Button(
                btn_row,
                text=self.close_button_content,
                bg=palette.control_fill,
                fg=palette.text_primary,
                bd=1,
                padx=12,
                pady=4,
                command=self._handle_close_btn,
            ).pack(side="left")

        self._popup = popup

    def _handle_close_btn(self) -> None:
        self.close_button_click(EventArgs())
        self.is_open = False

    def _close_popup(self) -> None:
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None


for _attr_val in TeachingTip.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = TeachingTip
        DependencyProperty._registry[(TeachingTip, _attr_val.name)] = _attr_val
