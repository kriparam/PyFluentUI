"""Backend abstraction and deterministic MockBackend for headless testing."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable

from pyfluentui.utilities.geometry import Rect, Size


@dataclass
class WindowHandle:
    """Opaque handle representing a native window."""

    native: Any
    owner: Any
    is_primary: bool = True
    closed: bool = False
    title: str = ""
    bounds: Rect = field(default_factory=lambda: Rect(0, 0, 800, 600))


@dataclass
class WidgetHandle:
    """Opaque handle representing a native widget surface."""

    kind: str
    native: Any
    owner: Any
    bounds: Rect = field(default_factory=lambda: Rect(0, 0, 0, 0))
    visible: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


class Backend(ABC):
    """Abstract UI backend separating PyFluentUI controls from Tkinter."""

    @property
    def renderer(self) -> Any:
        return None

    @abstractmethod
    def create_window(
        self,
        owner: Any,
        title: str,
        width: float,
        height: float,
        is_primary: bool = True,
    ) -> WindowHandle:
        """Create a native top-level window."""

    @abstractmethod
    def show_window(self, window_handle: WindowHandle) -> None:
        """Display the window."""

    @abstractmethod
    def close_window(self, window_handle: WindowHandle) -> None:
        """Close and destroy the window."""

    @abstractmethod
    def configure_window(self, window_handle: WindowHandle, **options: Any) -> None:
        """Update window properties (title, size, min/max, background, topmost, etc.)."""

    @abstractmethod
    def create_widget(self, kind: str, owner: Any, **options: Any) -> WidgetHandle:
        """Create a widget surface under owner's parent container."""

    @abstractmethod
    def destroy_widget(self, handle: WidgetHandle) -> None:
        """Destroy a widget surface and release resources."""

    @abstractmethod
    def set_bounds(self, handle: WidgetHandle, rect: Rect) -> None:
        """Position and size a widget within its parent container."""

    @abstractmethod
    def set_visible(self, handle: WidgetHandle, visible: bool) -> None:
        """Show or hide a widget surface."""

    @abstractmethod
    def focus_widget(self, handle: WidgetHandle) -> None:
        """Transfer native keyboard focus to widget."""

    def set_cursor(self, handle: WidgetHandle, cursor: str | None) -> None:
        """Set pointer cursor on widget."""
        return None

    @abstractmethod
    def measure_text(
        self,
        text: str,
        font_family: str,
        font_size: float,
        font_weight: str = "normal",
        max_width: float | None = None,
    ) -> Size:
        """Measure pixel dimensions of text with optional wrapping width."""

    @abstractmethod
    def invoke_later(self, callback: Callable[[], None]) -> Any:
        """Schedule callback on the UI thread."""

    @abstractmethod
    def invoke_after(self, delay_ms: int, callback: Callable[[], None]) -> Any:
        """Schedule callback after delay_ms on the UI thread."""

    @abstractmethod
    def cancel_scheduled(self, token: Any) -> None:
        """Cancel a previously scheduled callback."""

    @abstractmethod
    def run_loop(self) -> None:
        """Start the UI event loop."""

    @abstractmethod
    def stop_loop(self) -> None:
        """Exit the UI event loop."""


class MockBackend(Backend):
    """In-memory headless backend for fast, deterministic unit and integration testing."""

    def __init__(self) -> None:
        self.windows: list[WindowHandle] = []
        self.widgets: list[WidgetHandle] = []
        self.scheduled: list[tuple[int, Callable[[], None]]] = []
        self.running = False
        self._next_id = 1

    def create_window(
        self,
        owner: Any,
        title: str,
        width: float,
        height: float,
        is_primary: bool = True,
    ) -> WindowHandle:
        handle = WindowHandle(
            native=f"mock-window-{self._next_id}",
            owner=owner,
            is_primary=is_primary,
            title=title,
            bounds=Rect(0, 0, width, height),
        )
        self._next_id += 1
        self.windows.append(handle)
        return handle

    def show_window(self, window_handle: WindowHandle) -> None:
        window_handle.closed = False

    def close_window(self, window_handle: WindowHandle) -> None:
        window_handle.closed = True

    def configure_window(self, window_handle: WindowHandle, **options: Any) -> None:
        if "title" in options:
            window_handle.title = options["title"]
        w = options.get("width", window_handle.bounds.width)
        h = options.get("height", window_handle.bounds.height)
        window_handle.bounds = Rect(window_handle.bounds.x, window_handle.bounds.y, w, h)

    def create_widget(self, kind: str, owner: Any, **options: Any) -> WidgetHandle:
        handle = WidgetHandle(
            kind=kind,
            native=f"mock-{kind}-{self._next_id}",
            owner=owner,
            metadata=dict(options),
        )
        self._next_id += 1
        self.widgets.append(handle)
        return handle

    def destroy_widget(self, handle: WidgetHandle) -> None:
        if handle in self.widgets:
            self.widgets.remove(handle)

    def set_bounds(self, handle: WidgetHandle, rect: Rect) -> None:
        handle.bounds = rect

    def set_visible(self, handle: WidgetHandle, visible: bool) -> None:
        handle.visible = visible

    def focus_widget(self, handle: WidgetHandle) -> None:
        handle.metadata["focused"] = True

    def measure_text(
        self,
        text: str,
        font_family: str,
        font_size: float,
        font_weight: str = "normal",
        max_width: float | None = None,
    ) -> Size:
        if not text:
            return Size(0.0, round(font_size * 1.4, 2))
        char_w = font_size * (0.58 if font_weight in {"bold", "semibold"} else 0.54)
        line_h = font_size * 1.4
        lines = text.splitlines() or [text]
        if max_width is not None and not math.isinf(max_width) and max_width > 0:
            wrapped_lines = 0
            max_line_w = 0.0
            for line in lines:
                lw = len(line) * char_w
                if lw <= max_width:
                    wrapped_lines += 1
                    max_line_w = max(max_line_w, lw)
                else:
                    cols = max(1, int(max_width // char_w))
                    wrapped_lines += max(1, math.ceil(len(line) / cols))
                    max_line_w = max(max_line_w, min(max_width, lw))
            return Size(round(max_line_w, 2), round(wrapped_lines * line_h, 2))
        longest = max(len(line) for line in lines)
        return Size(round(longest * char_w, 2), round(len(lines) * line_h, 2))

    def invoke_later(self, callback: Callable[[], None]) -> Any:
        token = len(self.scheduled)
        self.scheduled.append((0, callback))
        return token

    def invoke_after(self, delay_ms: int, callback: Callable[[], None]) -> Any:
        token = len(self.scheduled)
        self.scheduled.append((delay_ms, callback))
        return token

    def cancel_scheduled(self, token: Any) -> None:
        return None

    def flush_scheduled(self, max_rounds: int = 1) -> int:
        count = 0
        rounds = 0
        while self.scheduled and rounds < max_rounds:
            pending = list(self.scheduled)
            self.scheduled.clear()
            for _, cb in pending:
                cb()
                count += 1
            rounds += 1
        return count

    def run_loop(self) -> None:
        self.running = True
        self.flush_scheduled()
        self.running = False

    def stop_loop(self) -> None:
        self.running = False
