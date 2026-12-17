"""Windows 10/11 optional platform integrations (DPI, DWM, registry theme)."""

from __future__ import annotations

import platform
from typing import Any

from pyfluentui.platforms.common.interfaces import (
    PlatformCapabilities,
    PlatformDpiProvider,
    PlatformFontProvider,
    PlatformProvider,
    PlatformSystemTheme,
    PlatformWindowEffects,
    pick_installed_font,
)


class WindowsSystemTheme(PlatformSystemTheme):
    """Detects Windows Personalize AppsUseLightTheme preference."""

    def is_dark_mode(self) -> bool | None:
        try:
            import winreg  # type: ignore[import-not-found]

            key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                return value == 0
        except Exception:
            return None

    def is_reduced_motion(self) -> bool:
        try:
            import winreg  # type: ignore[import-not-found]

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop\WindowMetrics") as key:
                value, _ = winreg.QueryValueEx(key, "MinAnimate")
                return str(value) == "0"
        except Exception:
            return False


class WindowsDpiProvider(PlatformDpiProvider):
    """Enables per-monitor DPI awareness via shcore/user32."""

    def enable_dpi_awareness(self) -> bool:
        try:
            import ctypes

            shcore = getattr(ctypes.windll, "shcore", None)
            if shcore is not None and shcore.SetProcessDpiAwareness(2) == 0:
                return True
            user32 = getattr(ctypes.windll, "user32", None)
            if user32 is not None and hasattr(user32, "SetProcessDPIAware"):
                user32.SetProcessDPIAware()
                return True
        except Exception:
            return False
        return False

    def get_scale_factor(self, native_widget: Any = None) -> float:
        try:
            if native_widget is not None and hasattr(native_widget, "winfo_fpixels"):
                return max(1.0, float(native_widget.winfo_fpixels("1i")) / 96.0)
        except Exception:
            pass
        return 1.0


class WindowsWindowEffects(PlatformWindowEffects):
    """Applies Windows 10/11 dark titlebar and Mica/Acrylic DWM attributes."""

    def apply_titlebar_theme(self, native_window: Any, dark: bool, backdrop: str = "mica") -> bool:
        try:
            import ctypes

            hwnd = ctypes.windll.user32.GetParent(native_window.winfo_id()) or native_window.winfo_id()
            dwmapi = ctypes.windll.dwmapi
            dark_val = ctypes.c_int(1 if dark else 0)
            dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark_val), ctypes.sizeof(dark_val))

            build_parts = platform.version().split(".")
            build = int(build_parts[-1]) if build_parts and build_parts[-1].isdigit() else 0
            if build >= 22621:
                backdrop_map = {"none": 1, "mica": 2, "acrylic": 3, "mica_alt": 4}
                val = ctypes.c_int(backdrop_map.get(backdrop.lower(), 2))
                dwmapi.DwmSetWindowAttribute(hwnd, 38, ctypes.byref(val), ctypes.sizeof(val))
            return True
        except Exception:
            return False


class WindowsFontProvider(PlatformFontProvider):
    """Selects Fluent Windows typography with safe fallbacks."""

    UI_CANDIDATES = ["Segoe UI Variable", "Segoe UI", "Calibri", "Arial"]
    MONO_CANDIDATES = ["Cascadia Code", "Cascadia Mono", "Consolas", "Courier New"]

    def get_ui_font_family(self, available_families: set[str] | None = None) -> str:
        return pick_installed_font(self.UI_CANDIDATES, available_families, "Segoe UI")

    def get_mono_font_family(self, available_families: set[str] | None = None) -> str:
        return pick_installed_font(self.MONO_CANDIDATES, available_families, "Consolas")


def create_windows_platform() -> PlatformProvider:
    sys_theme = WindowsSystemTheme()
    return PlatformProvider(
        capabilities=PlatformCapabilities(
            os_name="windows",
            native_titlebar_theme=True,
            window_transparency=True,
            native_blur=True,
            system_theme_detection=True,
            high_dpi=True,
            native_file_dialog=True,
            clipboard=True,
            accessibility_api=False,
            reduced_motion=sys_theme.is_reduced_motion(),
        ),
        system_theme=sys_theme,
        font_provider=WindowsFontProvider(),
        dpi_provider=WindowsDpiProvider(),
        window_effects=WindowsWindowEffects(),
    )
