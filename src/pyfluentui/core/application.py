"""Application lifecycle, theme coordination, window management, and event loop."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any, ClassVar

from pyfluentui.backend.backend import Backend
from pyfluentui.backend.event_loop import Dispatcher, EventLoop
from pyfluentui.backend.tkinter_backend import TkinterBackend
from pyfluentui.core.window import Window
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.styling.resource_dictionary import ResourceDictionary
from pyfluentui.styling.theme import ThemeMode
from pyfluentui.styling.theme_manager import ThemeChangedEventArgs, ThemeManager


@dataclass(slots=True)
class UnhandledExceptionEventArgs(EventArgs):
    """Arguments emitted when an unhandled exception occurs in the UI loop."""

    exception: BaseException
    handled: bool = False


class Application:
    """Entry point managing PyFluentUI windows, resources, themes, and the UI event loop."""

    current: ClassVar[Application | None] = None

    startup: Event[EventArgs] = Event()
    exit: Event[EventArgs] = Event()
    unhandled_exception: Event[UnhandledExceptionEventArgs] = Event()

    def __init__(
        self,
        theme_mode: ThemeMode | str = ThemeMode.LIGHT,
        backend: Backend | None = None,
    ) -> None:
        Application.current = self
        self._backend: Backend = backend if backend is not None else TkinterBackend()
        self._event_loop = EventLoop(self._backend)
        self._dispatcher = Dispatcher(self._backend)
        self._theme_manager = ThemeManager.instance()
        self._theme_manager.set_theme(theme_mode)
        self._theme_manager.theme_changed += self._on_theme_changed
        self._windows: list[Window] = []
        self._main_window: Window | None = None
        self._exit_code: int = 0
        self._is_running: bool = False

    @property
    def backend(self) -> Backend:
        return self._backend

    @property
    def dispatcher(self) -> Dispatcher:
        return self._dispatcher

    @property
    def theme_manager(self) -> ThemeManager:
        return self._theme_manager

    @property
    def requested_theme(self) -> ThemeMode:
        return self._theme_manager.requested_mode

    @requested_theme.setter
    def requested_theme(self, mode: ThemeMode | str) -> None:
        self._theme_manager.set_theme(mode)

    @property
    def resources(self) -> ResourceDictionary:
        return self._theme_manager.resources

    @property
    def main_window(self) -> Window | None:
        return self._main_window

    @property
    def windows(self) -> list[Window]:
        return list(self._windows)

    @property
    def is_running(self) -> bool:
        return self._is_running

    def set_theme(self, mode: ThemeMode | str) -> None:
        """Switch application theme across all open windows."""
        self._theme_manager.set_theme(mode)

    def register_window(self, window: Window, is_primary: bool = False) -> None:
        """Attach a Window to the application backend."""
        if window not in self._windows:
            self._windows.append(window)
        if is_primary or self._main_window is None:
            self._main_window = window
        window._attach_backend(self._backend, app=self, is_primary=(window is self._main_window))

    def show_window(self, window: Window) -> None:
        """Register and activate a secondary or main Window."""
        self.register_window(window, is_primary=(self._main_window is None))
        window.activate()

    def run(self, main_window: Window | None = None) -> int:
        """Start the application with main_window and enter the UI event loop."""
        if main_window is None:
            main_window = Window()
        self.register_window(main_window, is_primary=True)
        self.startup(EventArgs())
        main_window.activate()
        self._is_running = True
        try:
            self._event_loop.run()
        except Exception as exc:
            args = UnhandledExceptionEventArgs(exception=exc)
            self.unhandled_exception(args)
            if not args.handled:
                raise
        finally:
            self._is_running = False
            self.exit(EventArgs())
            self._theme_manager.theme_changed -= self._on_theme_changed
        return self._exit_code

    def shutdown(self, exit_code: int = 0) -> None:
        """Close all windows and stop the UI event loop."""
        self._exit_code = exit_code
        for win in list(self._windows):
            if not win.is_closed:
                win.close()
        self._event_loop.stop()

    def _on_window_closed(self, window: Window) -> None:
        if window in self._windows:
            self._windows.remove(window)
        if window is self._main_window or not self._windows:
            self._event_loop.stop()

    def _on_theme_changed(self, _sender: Any, _args: ThemeChangedEventArgs) -> None:
        for win in list(self._windows):
            win.on_theme_changed()

    @staticmethod
    def report_exception(exc: BaseException) -> None:
        """Forward an exception through Application.unhandled_exception if available."""
        app = Application.current
        if app is not None:
            args = UnhandledExceptionEventArgs(exception=exc)
            app.unhandled_exception(args)
            if args.handled:
                return
        sys.excepthook(type(exc), exc, exc.__traceback__)
