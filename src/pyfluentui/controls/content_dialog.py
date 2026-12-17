"""Fluent ContentDialog modal dialog control."""

from __future__ import annotations

import tkinter as tk
from enum import Enum
from typing import Any

from pyfluentui.core.dependency_property import DependencyObject
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import CancelEventArgs, EventArgs
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import Rect, Size


class ContentDialogResult(str, Enum):
    """Result returned by ContentDialog.show()."""

    NONE = "none"
    PRIMARY = "primary"
    SECONDARY = "secondary"


class ContentDialog(DependencyObject):
    """Modal Fluent dialog with title, content, and Primary/Secondary/Close buttons."""

    primary_button_click: Event[CancelEventArgs] = Event()
    secondary_button_click: Event[CancelEventArgs] = Event()
    close_button_click: Event[CancelEventArgs] = Event()
    opened: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(
        self,
        title: str = "",
        content: Any = "",
        primary_button_text: str = "",
        secondary_button_text: str = "",
        close_button_text: str = "Close",
        default_button: ContentDialogResult = ContentDialogResult.PRIMARY,
    ) -> None:
        super().__init__()
        self.title = title
        self.content = content
        self.primary_button_text = primary_button_text
        self.secondary_button_text = secondary_button_text
        self.close_button_text = close_button_text
        self.default_button = default_button
        self._result = ContentDialogResult.NONE
        self._dialog: tk.Toplevel | None = None

    @property
    def result(self) -> ContentDialogResult:
        return self._result

    def select_primary(self) -> ContentDialogResult:
        args = CancelEventArgs()
        self.primary_button_click(args)
        if not args.cancel:
            self._result = ContentDialogResult.PRIMARY
            self.hide()
        return self._result

    def select_secondary(self) -> ContentDialogResult:
        args = CancelEventArgs()
        self.secondary_button_click(args)
        if not args.cancel:
            self._result = ContentDialogResult.SECONDARY
            self.hide()
        return self._result

    def select_close(self) -> ContentDialogResult:
        args = CancelEventArgs()
        self.close_button_click(args)
        if not args.cancel:
            self._result = ContentDialogResult.NONE
            self.hide()
        return self._result

    def show(self, owner_window: Any = None, modal: bool = True) -> ContentDialogResult:
        """Display the dialog relative to owner_window and return ContentDialogResult."""
        self._result = ContentDialogResult.NONE
        palette = ThemeManager.instance().palette
        parent_native = None
        backend = None
        if owner_window is not None and getattr(owner_window, "_window_handle", None) is not None:
            parent_native = owner_window._window_handle.native
            backend = getattr(owner_window, "_backend", None)

        if parent_native is not None and hasattr(parent_native, "winfo_exists"):
            dlg = tk.Toplevel(parent_native)
            dlg.title(self.title)
            dlg.transient(parent_native)
            dlg.configure(bg=palette.surface)
            dlg.resizable(False, False)

            body = tk.Frame(dlg, bg=palette.surface, padx=24, pady=20)
            body.pack(fill="both", expand=True)

            if self.title:
                tk.Label(
                    body,
                    text=self.title,
                    bg=palette.surface,
                    fg=palette.text_primary,
                    font=make_tk_font("Ubuntu", 16, "bold"),
                    anchor="w",
                ).pack(fill="x", pady=(0, 12))

            if isinstance(self.content, FrameworkElement) and backend is not None:
                desired = self.content.measure(Size(420, 320))
                cw = max(320, int(desired.width))
                ch = max(48, int(desired.height))
                host_canvas = tk.Canvas(body, width=cw, height=ch, bg=palette.surface, highlightthickness=0, bd=0)
                host_canvas.pack(fill="both", expand=True, pady=(0, 16))
                self.content._backend = backend
                self.content._window = owner_window
                self.content._host = backend.create_widget("canvas", self.content, master=host_canvas)
                self.content.measure(Size(cw, ch))
                self.content.arrange(Rect(0, 0, cw, ch))
            else:
                tk.Label(
                    body,
                    text="" if self.content is None else str(self.content),
                    bg=palette.surface,
                    fg=palette.text_secondary,
                    font=make_tk_font("Ubuntu", 12, "normal"),
                    wraplength=380,
                    justify="left",
                    anchor="w",
                ).pack(fill="x", pady=(0, 20))

            footer = tk.Frame(dlg, bg=palette.layer, padx=24, pady=14)
            footer.pack(fill="x")

            buttons: list[tuple[str, Any, bool]] = []
            if self.primary_button_text:
                buttons.append((self.primary_button_text, self.select_primary, self.default_button == ContentDialogResult.PRIMARY))
            if self.secondary_button_text:
                buttons.append((self.secondary_button_text, self.select_secondary, self.default_button == ContentDialogResult.SECONDARY))
            if self.close_button_text:
                buttons.append((self.close_button_text, self.select_close, self.default_button == ContentDialogResult.NONE))

            for text, cmd, is_acc in reversed(buttons):
                tk.Button(
                    footer,
                    text=text,
                    command=cmd,
                    bg=palette.accent if is_acc else palette.control_fill,
                    fg=palette.text_on_accent if is_acc else palette.text_primary,
                    bd=1,
                    padx=16,
                    pady=6,
                ).pack(side="right", padx=(8, 0))

            dlg.protocol("WM_DELETE_WINDOW", self.select_close)
            self._dialog = dlg
            self.opened(EventArgs())
            if modal:
                dlg.grab_set()
                parent_native.wait_window(dlg)
        else:
            self.opened(EventArgs())

        return self._result

    def hide(self) -> None:
        if isinstance(self.content, FrameworkElement) and self.content.is_loaded:
            self.content._detach_tree()
        if self._dialog is not None:
            try:
                self._dialog.destroy()
            except Exception:
                pass
            self._dialog = None
        self.closed(EventArgs())
