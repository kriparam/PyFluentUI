"""Fluent Flyout popup container."""

from __future__ import annotations

import tkinter as tk
from typing import Any

from pyfluentui.core.dependency_property import DependencyObject
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.utilities.geometry import Rect, Size


class Flyout(DependencyObject):
    """Light-dismiss Fluent popup anchored to a target FrameworkElement."""

    opened: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(self, content: FrameworkElement | str | None = None, placement: str = "bottom") -> None:
        super().__init__()
        self.content = content
        self.placement = placement
        self._is_open = False
        self._popup: tk.Toplevel | None = None

    @property
    def is_open(self) -> bool:
        return self._is_open

    def show_at(self, target: FrameworkElement) -> None:
        """Open the Flyout anchored near target."""
        self.hide()
        self._is_open = True
        host = getattr(target, "_host", None)
        backend = getattr(target, "_backend", None)

        if host is not None and hasattr(host.native, "winfo_rootx") and backend is not None:
            palette = ThemeManager.instance().palette
            w_ref = host.native
            px = w_ref.winfo_rootx()
            py = w_ref.winfo_rooty() + int(target.actual_height) + 4
            if self.placement == "top":
                py = max(0, w_ref.winfo_rooty() - 120)

            popup = tk.Toplevel(w_ref)
            popup.wm_overrideredirect(True)
            popup.configure(bg=palette.flyout_border)

            if isinstance(self.content, FrameworkElement):
                desired = self.content.measure(Size(320, 400))
                pw = max(160, int(desired.width) + 16)
                ph = max(48, int(desired.height) + 16)
                popup.wm_geometry(f"{pw}x{ph}+{px}+{py}")
                container = tk.Canvas(popup, bg=palette.flyout_background, highlightthickness=0, bd=0)
                container.pack(fill="both", expand=True, padx=1, pady=1)
                self.content._attach_tree(backend, getattr(target, "_window", None))
                if self.content._host is not None and hasattr(self.content._host.native, "place"):
                    # Reparent if needed via master override
                    self.content._detach_tree()
                    self.content._backend = backend
                    self.content._window = getattr(target, "_window", None)
                    self.content._host = backend.create_widget("canvas", self.content, master=container)
                self.content.measure(Size(pw - 16, ph - 16))
                self.content.arrange(Rect(8, 8, pw - 16, ph - 16))
            else:
                text = "" if self.content is None else str(self.content)
                popup.wm_geometry(f"+{px}+{py}")
                lbl = tk.Label(
                    popup,
                    text=text,
                    bg=palette.flyout_background,
                    fg=palette.text_primary,
                    padx=12,
                    pady=10,
                    wraplength=280,
                    justify="left",
                )
                lbl.pack(padx=1, pady=1)

            popup.bind("<FocusOut>", lambda _e: self.hide())
            popup.bind("<Escape>", lambda _e: self.hide())
            popup.focus_set()
            self._popup = popup

        self.opened(EventArgs())

    def hide(self) -> None:
        if not self._is_open and self._popup is None:
            return
        self._is_open = False
        if isinstance(self.content, FrameworkElement) and self.content.is_loaded:
            self.content._detach_tree()
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None
        self.closed(EventArgs())
