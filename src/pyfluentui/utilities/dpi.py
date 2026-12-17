"""DPI scaling and optional Windows 10/11 platform integrations."""

from __future__ import annotations

import platform
import sys
from typing import Any


def is_windows() -> bool:
    """Return True when running on Microsoft Windows."""
    return sys.platform == "win32"


def enable_high_dpi_awareness() -> bool:
    """Enable per-monitor DPI awareness on Windows if available."""
    if not is_windows():
        return False
    try:
        import ctypes

        shcore = getattr(ctypes.windll, "shcore", None)
        if shcore is not None:
            # PROCESS_PER_MONITOR_DPI_AWARE = 2
            res = shcore.SetProcessDpiAwareness(2)
            if res == 0:
                return True
        user32 = getattr(ctypes.windll, "user32", None)
        if user32 is not None and hasattr(user32, "SetProcessDPIAware"):
            user32.SetProcessDPIAware()
            return True
    except Exception:
        return False
    return False


def detect_windows_dark_mode() -> bool | None:
    """Detect Windows AppsUseLightTheme registry preference, or return None if unavailable."""
    if not is_windows():
        return None
    try:
        import winreg  # type: ignore[import-not-found]

        key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return value == 0
    except Exception:
        return None


def apply_windows_titlebar_theme(tk_window: Any, dark: bool, backdrop: str = "mica") -> bool:
    """Apply optional Windows 11 DWM dark mode and Mica/Acrylic backdrop attributes."""
    if not is_windows():
        return False
    try:
        import ctypes

        hwnd = ctypes.windll.user32.GetParent(tk_window.winfo_id())
        if not hwnd:
            hwnd = tk_window.winfo_id()
        dwmapi = ctypes.windll.dwmapi

        # DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        dark_val = ctypes.c_int(1 if dark else 0)
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark_val), ctypes.sizeof(dark_val))

        # Windows 11 build >= 22621 supports DWMWA_SYSTEMBACKDROP_TYPE (38)
        build_parts = platform.version().split(".")
        build = int(build_parts[-1]) if build_parts and build_parts[-1].isdigit() else 0
        if build >= 22621:
            backdrop_map = {
                "none": 1,
                "mica": 2,
                "acrylic": 3,
                "mica_alt": 4,
            }
            val = ctypes.c_int(backdrop_map.get(backdrop.lower(), 2))
            dwmapi.DwmSetWindowAttribute(hwnd, 38, ctypes.byref(val), ctypes.sizeof(val))
        return True
    except Exception:
        return False


def get_system_font_family() -> str:
    """Return Fluent primary font family on Windows, or clean cross-platform fallback."""
    if is_windows():
        return "Segoe UI Variable"
    if sys.platform == "darwin":
        return "SF Pro Text"
    return "Ubuntu"
