"""Fluent WebView control with optional pywebview/WebView2 integration and graceful fallback."""

from __future__ import annotations

import webbrowser
from dataclasses import dataclass
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment

try:
    import webview as _pywebview  # type: ignore[import-not-found]

    HAS_WEBVIEW = True
except ImportError:
    _pywebview = None
    HAS_WEBVIEW = False


@dataclass(slots=True)
class CoreWebView2NavigationEventArgs(EventArgs):
    """Arguments emitted on WebView navigation events."""

    uri: str
    is_success: bool = True


class WebView(Control):
    """Web content host with optional pywebview/WebView2 support and Fluent fallback view."""

    source_property = DependencyProperty.register(
        "source",
        str,
        object,
        PropertyMetadata(
            default_value="",
            property_changed_callback=lambda o, a: o._on_source_changed(a.new_value),
            affects_render=True,
        ),
    )
    source: str = source_property  # type: ignore[assignment]

    navigation_starting: Event[CoreWebView2NavigationEventArgs] = Event()
    navigation_completed: Event[CoreWebView2NavigationEventArgs] = Event()

    def __init__(self, source: str = "", **kwargs: Any) -> None:
        self._history: list[str] = []
        self._history_index: int = -1
        self._navigating_history: bool = False
        self._open_btn_rect: Rect | None = None
        super().__init__(source=source, **kwargs)

    @property
    def can_go_back(self) -> bool:
        return self._history_index > 0

    @property
    def can_go_forward(self) -> bool:
        return 0 <= self._history_index < len(self._history) - 1

    @property
    def is_native_webview_available(self) -> bool:
        return HAS_WEBVIEW

    def _on_source_changed(self, uri: str) -> None:
        if not uri:
            return
        self.navigation_starting(CoreWebView2NavigationEventArgs(uri=uri))
        if not self._navigating_history:
            if self._history_index < len(self._history) - 1:
                self._history = self._history[: self._history_index + 1]
            if not self._history or self._history[-1] != uri:
                self._history.append(uri)
                self._history_index = len(self._history) - 1
        self.navigation_completed(CoreWebView2NavigationEventArgs(uri=uri, is_success=True))

    def navigate(self, uri: str) -> None:
        self.source = uri

    def go_back(self) -> None:
        if self.can_go_back:
            self._history_index -= 1
            self._navigating_history = True
            try:
                self.source = self._history[self._history_index]
            finally:
                self._navigating_history = False

    def go_forward(self) -> None:
        if self.can_go_forward:
            self._history_index += 1
            self._navigating_history = True
            try:
                self.source = self._history[self._history_index]
            finally:
                self._navigating_history = False

    def open_externally(self) -> None:
        if self.source:
            try:
                if HAS_WEBVIEW and _pywebview is not None:
                    _pywebview.create_window(self.source, self.source)
                else:
                    webbrowser.open(self.source)
            except Exception:
                pass

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self._open_btn_rect and self._open_btn_rect.contains(args.position):
            self.open_externally()

    def measure_override(self, available_size: Size) -> Size:
        return Size(400.0, 260.0)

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
            radius=6.0, fill=palette.layer_alt, outline=palette.border, outline_width=1.0,
        )
        cy = self.actual_height / 2.0
        renderer.draw_text_aligned(
            canvas, "🌐 WebView Surface", 16.0, cy - 48.0, max(0.0, self.actual_width - 32.0), 28.0,
            color=palette.text_primary, font=make_tk_font(self.font_family, 15, "semibold"),
        )
        subtitle = self.source or "No URL loaded (optional pywebview/WebView2 not embedded in Tk Canvas)"
        renderer.draw_text_aligned(
            canvas, subtitle, 16.0, cy - 16.0, max(0.0, self.actual_width - 32.0), 24.0,
            color=palette.text_secondary, font=make_tk_font(self.font_family, 12, "normal"),
        )
        btn_w = 180.0
        bx = (self.actual_width - btn_w) / 2.0
        by = cy + 16.0
        self._open_btn_rect = Rect(bx, by, btn_w, 32.0)
        renderer.draw_rounded_rect(canvas, bx, by, btn_w, 32.0, radius=4.0, fill=palette.accent, outline="")
        renderer.draw_text_aligned(
            canvas, "Open in Browser", bx, by, btn_w, 32.0,
            color=palette.text_on_accent, font=make_tk_font(self.font_family, 12, "semibold"),
            h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
        )


for _attr_val in WebView.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = WebView
        DependencyProperty._registry[(WebView, _attr_val.name)] = _attr_val
