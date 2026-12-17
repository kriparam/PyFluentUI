"""Centralized ThemeManager for Light, Dark, HighContrast, and System theme switching."""

from __future__ import annotations

from typing import ClassVar

from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.platforms import get_platform
from pyfluentui.styling.resource_dictionary import ResourceDictionary
from pyfluentui.styling.theme import DARK_THEME, HIGH_CONTRAST_THEME, LIGHT_THEME, Theme, ThemeMode


class ThemeChangedEventArgs(EventArgs):
    """Arguments emitted when the active theme changes."""

    def __init__(self, old_theme: Theme, new_theme: Theme) -> None:
        self.old_theme = old_theme
        self.new_theme = new_theme


class ThemeManager:
    """Coordinates active theme state, custom theme overrides, and theme change notifications."""

    _instance: ClassVar[ThemeManager | None] = None
    theme_changed: Event[ThemeChangedEventArgs] = Event()

    def __init__(self) -> None:
        self._requested_mode: ThemeMode = ThemeMode.LIGHT
        self._current_theme: Theme = LIGHT_THEME
        self._resources = ResourceDictionary()

    @classmethod
    def instance(cls) -> ThemeManager:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_for_tests(cls) -> None:
        cls._instance = cls()

    @property
    def requested_mode(self) -> ThemeMode:
        return self._requested_mode

    @property
    def current_theme(self) -> Theme:
        return self._current_theme

    @property
    def palette(self):
        return self._current_theme.palette

    @property
    def tokens(self):
        return self._current_theme.tokens

    @property
    def resources(self) -> ResourceDictionary:
        return self._resources

    def set_theme(self, mode: ThemeMode | str) -> Theme:
        """Switch the active theme mode (light, dark, high_contrast, or system)."""
        coerced = ThemeMode.coerce(mode)
        self._requested_mode = coerced
        resolved = self._resolve_theme(coerced)
        if resolved is not self._current_theme:
            old = self._current_theme
            self._current_theme = resolved
            self.theme_changed(ThemeChangedEventArgs(old, resolved))
        return self._current_theme

    def apply_custom_theme(self, theme: Theme) -> Theme:
        """Apply a custom Theme instance directly."""
        old = self._current_theme
        self._current_theme = theme
        self._requested_mode = theme.mode
        self.theme_changed(ThemeChangedEventArgs(old, theme))
        return theme

    def _resolve_theme(self, mode: ThemeMode) -> Theme:
        if mode == ThemeMode.DARK:
            return DARK_THEME
        if mode == ThemeMode.LIGHT:
            return LIGHT_THEME
        if mode == ThemeMode.HIGH_CONTRAST:
            return HIGH_CONTRAST_THEME
        is_dark = get_platform().system_theme.is_dark_mode()
        return DARK_THEME if is_dark else LIGHT_PALETTE_OR_THEME()


def LIGHT_PALETTE_OR_THEME() -> Theme:
    return LIGHT_THEME
