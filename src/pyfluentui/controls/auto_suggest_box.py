"""Fluent AutoSuggestBox search & autocomplete input control."""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from typing import Any

from pyfluentui.controls.text_box import TextBox
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.icons.icon_source import Symbol
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import Rect


@dataclass(slots=True)
class AutoSuggestBoxSuggestionChosenEventArgs(EventArgs):
    """Arguments emitted when an AutoSuggestBox suggestion is chosen."""

    selected_item: Any = None


@dataclass(slots=True)
class AutoSuggestBoxQuerySubmittedEventArgs(EventArgs):
    """Arguments emitted when an AutoSuggestBox query is submitted."""

    query_text: str = ""
    chosen_suggestion: Any = None


class AutoSuggestBox(TextBox):
    """Fluent search input box with autocomplete suggestion popup."""

    suggestion_chosen: Event[AutoSuggestBoxSuggestionChosenEventArgs] = Event()
    query_submitted: Event[AutoSuggestBoxQuerySubmittedEventArgs] = Event()

    def __init__(
        self,
        items_source: list[Any] | None = None,
        placeholder_text: str = "Search...",
        **kwargs: Any,
    ) -> None:
        self._items_source: list[Any] = list(items_source) if items_source else []
        self._popup: tk.Toplevel | None = None
        super().__init__(placeholder_text=placeholder_text, **kwargs)

    @property
    def items_source(self) -> list[Any]:
        return self._items_source

    @items_source.setter
    def items_source(self, value: list[Any] | None) -> None:
        self._items_source = list(value) if value else []
        if self.is_focused:
            self._update_suggestions()

    def _on_text_property_changed(self, old_text: str, new_text: str) -> None:
        super()._on_text_property_changed(old_text, new_text)
        if self.is_focused:
            self._update_suggestions()

    def submit_query(self, chosen: Any = None) -> None:
        self._close_suggestions()
        self.query_submitted(AutoSuggestBoxQuerySubmittedEventArgs(query_text=self.text, chosen_suggestion=chosen))

    def choose_suggestion(self, item: Any) -> None:
        self.text = str(item)
        self.suggestion_chosen(AutoSuggestBoxSuggestionChosenEventArgs(selected_item=item))
        self.submit_query(chosen=item)

    def _wire_native_input(self, widget: Any, kind: str) -> None:
        super()._wire_native_input(widget, kind)
        widget.bind("<Return>", lambda _e: self.submit_query(), add="+")
        widget.bind("<Escape>", lambda _e: self._close_suggestions(), add="+")

    def _update_suggestions(self) -> None:
        self._close_suggestions()
        if not self._items_source or self._host is None or not hasattr(self._host.native, "winfo_rootx"):
            return
        matches = self._items_source[:8]
        canvas = self._host.native
        palette = self.theme_palette
        px = canvas.winfo_rootx()
        py = canvas.winfo_rooty() + int(self.actual_height) + 2
        pw = max(160, int(self.actual_width))
        row_h = 30
        ph = len(matches) * row_h + 6

        popup = tk.Toplevel(canvas)
        popup.wm_overrideredirect(True)
        popup.wm_geometry(f"{pw}x{ph}+{px}+{py}")
        popup.configure(bg=palette.flyout_border)

        inner = tk.Canvas(popup, bg=palette.flyout_background, highlightthickness=0, bd=0)
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        for idx, item in enumerate(matches):
            ry = 3 + idx * row_h
            inner.create_text(
                12, ry + row_h / 2, text=str(item), fill=palette.text_primary,
                anchor="w", font=make_tk_font(self.font_family, self.font_size, "normal"),
            )

        def _on_click(ev: tk.Event[Any]) -> None:
            idx = (ev.y - 3) // row_h
            if 0 <= idx < len(matches):
                self.choose_suggestion(matches[idx])

        inner.bind("<Button-1>", _on_click)
        self._popup = popup

    def _close_suggestions(self) -> None:
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None

    def _detach_tree(self) -> None:
        self._close_suggestions()
        super()._detach_tree()

    def _right_reserve(self, show_clear: bool) -> float:
        return 48.0 if show_clear else 28.0

    def render_control(self, backend: Any, host: Any) -> None:
        super().render_control(backend, host)
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        header_h, desc_h = self._layout_metrics()
        box_h = max(24.0, self.actual_height - header_h - desc_h)
        show_clear = self.clear_button_enabled and bool(self.text) and self.is_enabled and not self.is_read_only
        sx = self.actual_width - (42.0 if show_clear else 22.0)
        sy = header_h + box_h / 2.0 - 6.0
        renderer.draw_vector_icon(
            canvas,
            Symbol.SEARCH,
            sx,
            sy,
            12.0,
            palette.text_secondary if self.is_enabled else palette.text_disabled,
        )
        hit = canvas.create_rectangle(
            sx - 4.0, header_h + 2.0, sx + 16.0, header_h + box_h - 2.0,
            fill="", outline="", tags=("fluent", "fluent_search_btn"),
        )
        canvas.tag_bind(hit, "<Button-1>", lambda _e: self.submit_query())
        _ = Rect
