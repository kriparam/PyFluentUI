"""Thread-safe UI dispatcher and event loop helpers."""

from __future__ import annotations

import queue
import threading
from typing import Any, Callable


class Dispatcher:
    """Marshals callbacks safely onto the UI main thread."""

    def __init__(self, backend: Any = None) -> None:
        self._backend = backend
        self._main_thread_id = threading.get_ident()
        self._queue: queue.SimpleQueue[Callable[[], None]] = queue.SimpleQueue()

    @property
    def has_thread_access(self) -> bool:
        return threading.get_ident() == self._main_thread_id

    def bind_backend(self, backend: Any) -> None:
        self._backend = backend
        self._main_thread_id = threading.get_ident()

    def invoke_later(self, callback: Callable[[], None]) -> None:
        """Schedule a callback to run on the UI thread."""
        if self._backend is not None:
            self._backend.invoke_later(callback)
        else:
            self._queue.put(callback)

    def invoke_after(self, delay_ms: int, callback: Callable[[], None]) -> Any:
        """Schedule a callback after delay_ms milliseconds on the UI thread."""
        if self._backend is not None:
            return self._backend.invoke_after(delay_ms, callback)
        self._queue.put(callback)
        return None

    def flush_pending(self) -> int:
        """Execute queued callbacks synchronously (primarily for headless/mock mode)."""
        count = 0
        while not self._queue.empty():
            cb = self._queue.get_nowait()
            cb()
            count += 1
        return count


class EventLoop:
    """Coordinates backend main loop lifecycle and idle callbacks."""

    def __init__(self, backend: Any) -> None:
        self._backend = backend
        self._running = False

    @property
    def is_running(self) -> bool:
        return self._running

    def run(self) -> None:
        self._running = True
        try:
            self._backend.run_loop()
        finally:
            self._running = False

    def stop(self) -> None:
        self._running = False
        self._backend.stop_loop()
