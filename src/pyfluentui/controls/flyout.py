"""Fluent Flyout popup container."""

from __future__ import annotations

import tkinter as tk
from typing import Any

from pyfluentui.core.dependency_property import DependencyObject
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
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
            geom = GeometryResolver.resolve("flyout")
            body_tok = TypographyTokenResolver.resolve("dialog_body")
            w_ref = host.native
            rx, ry = w_ref.winfo_rootx(), w_ref.winfo_rooty()
            tw, th = int(target.actual_width), int(target.actual_height)

            popup = tk.Toplevel(w_ref)
            popup.wm_overrideredirect(True)
            popup.configure(bg=palette.flyout_border)

            pad = int(geom.padding.left)
            if isinstance(self.content, FrameworkElement):
                desired = self.content.measure(Size(320, 400))
                pw = max(int(geom.min_width), int(desired.width) + pad * 2)
                ph = max(int(geom.default_height), int(desired.height) + pad * 2)
            else:
                text = "" if self.content is None else str(self.content)
                pw = max(int(geom.min_width), min(320, len(text) * 8 + pad * 2))
                ph = 56

            place = (self.placement or "bottom").lower()
            if place == "top":
                px, py = rx, max(0, ry - ph - 4)
            elif place == "left":
                px, py = max(0, rx - pw - 4), ry
            elif place == "right":
                px, py = rx + tw + 4, ry
            else:
                px, py = rx, ry + th + 4
            popup.wm_geometry(f"{pw}x{ph}+{px}+{py}")

            if isinstance(self.content, FrameworkElement):
                container = tk.Canvas(popup, bg=palette.flyout_background, highlightthickness=0, bd=0)
                container.pack(fill="both", expand=True, padx=1, pady=1)
                self.content._attach_tree(backend, getattr(target, "_window", None))
                if self.content._host is not None and hasattr(self.content._host.native, "place"):
                    self.content._detach_tree()
                    self.content._backend = backend
                    self.content._window = getattr(target, "_window", None)
                    self.content._host = backend.create_widget("canvas", self.content, master=container)
                self.content.measure(Size(pw - pad * 2, ph - pad * 2))
                self.content.arrange(Rect(float(pad), float(pad), float(pw - pad * 2), float(ph - pad * 2)))
            else:
                lbl = tk.Label(
                    popup,
                    text=text,
                    bg=palette.flyout_background,
                    fg=palette.text_primary,
                    font=make_tk_font(body_tok.font_family, body_tok.font_size, body_tok.font_weight),
                    padx=pad,
                    pady=pad - 2,
                    wraplength=280,
                    justify="left",
                )
                lbl.pack(fill="both", expand=True, padx=1, pady=1)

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
