"""DPI scaling and cross-platform helper facades delegating to pyfluentui.platforms."""

from __future__ import annotations

import sys
from typing import Any

from pyfluentui.platforms import get_platform

_available_tk_fonts: set[str] | None = None


def set_available_font_families(families: set[str]) -> None:
    """Register installed font families discovered from the active Tk runtime."""
    global _available_tk_fonts
    _available_tk_fonts = set(families)


def get_available_font_families() -> set[str] | None:
    return _available_tk_fonts


def is_windows() -> bool:
    return sys.platform == "win32"


def enable_high_dpi_awareness() -> bool:
    return get_platform().dpi_provider.enable_dpi_awareness()


def detect_windows_dark_mode() -> bool | None:
    return get_platform().system_theme.is_dark_mode()


def apply_windows_titlebar_theme(tk_window: Any, dark: bool, backdrop: str = "mica") -> bool:
    return get_platform().window_effects.apply_titlebar_theme(tk_window, dark, backdrop=backdrop)


def get_system_font_family() -> str:
    return get_platform().font_provider.get_ui_font_family(_available_tk_fonts)


def get_mono_font_family() -> str:
    return get_platform().font_provider.get_mono_font_family(_available_tk_fonts)
