"""macOS platform adapters (AppleInterfaceStyle dark mode, SF Pro/Helvetica Neue fonts)."""

from __future__ import annotations

import subprocess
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


class MacOSSystemTheme(PlatformSystemTheme):
    """Detects macOS dark mode via defaults AppleInterfaceStyle."""

    def is_dark_mode(self) -> bool | None:
        try:
            res = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True,
                text=True,
                timeout=0.5,
                check=False,
            )
            if res.returncode == 0:
                return "dark" in res.stdout.lower()
            return False
        except Exception:
            return None


class MacOSDpiProvider(PlatformDpiProvider):
    """Retina DPI awareness on macOS Tk."""

    def enable_dpi_awareness(self) -> bool:
        return True

    def get_scale_factor(self, native_widget: Any = None) -> float:
        try:
            if native_widget is not None and hasattr(native_widget, "tk"):
                return max(1.0, float(native_widget.tk.call("tk", "scaling")))
        except Exception:
            pass
        return 1.0


class MacOSFontProvider(PlatformFontProvider):
    """Selects macOS system UI and monospace fonts."""

    UI_CANDIDATES = ["SF Pro Text", "SF Pro Display", "Helvetica Neue", "Helvetica", "Arial"]
    MONO_CANDIDATES = ["SF Mono", "Menlo", "Monaco", "Courier New"]

    def get_ui_font_family(self, available_families: set[str] | None = None) -> str:
        return pick_installed_font(self.UI_CANDIDATES, available_families, "Helvetica Neue")

    def get_mono_font_family(self, available_families: set[str] | None = None) -> str:
        return pick_installed_font(self.MONO_CANDIDATES, available_families, "Menlo")


def create_macos_platform() -> PlatformProvider:
    sys_theme = MacOSSystemTheme()
    return PlatformProvider(
        capabilities=PlatformCapabilities(
            os_name="macos",
            native_titlebar_theme=False,
            window_transparency=True,
            native_blur=False,
            system_theme_detection=True,
            high_dpi=True,
            native_file_dialog=True,
            clipboard=True,
            accessibility_api=False,
            reduced_motion=False,
        ),
        system_theme=sys_theme,
        font_provider=MacOSFontProvider(),
        dpi_provider=MacOSDpiProvider(),
        window_effects=PlatformWindowEffects(),
    )
