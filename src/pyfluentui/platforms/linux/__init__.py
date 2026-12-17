"""Linux desktop platform adapters (X11/Wayland/GTK theme & scalable font resolution)."""

from __future__ import annotations

import os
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


class LinuxSystemTheme(PlatformSystemTheme):
    """Detects dark mode and reduced motion via GNOME gsettings or GTK_THEME."""

    def is_dark_mode(self) -> bool | None:
        gtk_theme = os.environ.get("GTK_THEME", "").lower()
        if "dark" in gtk_theme:
            return True
        try:
            res = subprocess.run(
                ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
                capture_output=True,
                text=True,
                timeout=0.5,
                check=False,
            )
            if res.returncode == 0:
                out = res.stdout.strip().lower()
                if "prefer-dark" in out:
                    return True
                if "prefer-light" in out or "default" in out:
                    return False
        except Exception:
            pass
        return None

    def is_reduced_motion(self) -> bool:
        try:
            res = subprocess.run(
                ["gsettings", "get", "org.gnome.desktop.interface", "enable-animations"],
                capture_output=True,
                text=True,
                timeout=0.5,
                check=False,
            )
            if res.returncode == 0 and res.stdout.strip().lower() == "false":
                return True
        except Exception:
            pass
        return False


class LinuxDpiProvider(PlatformDpiProvider):
    """Reads X11/Tk DPI scaling factor."""

    def enable_dpi_awareness(self) -> bool:
        return True

    def get_scale_factor(self, native_widget: Any = None) -> float:
        try:
            if native_widget is not None and hasattr(native_widget, "winfo_fpixels"):
                return max(1.0, float(native_widget.winfo_fpixels("1i")) / 96.0)
        except Exception:
            pass
        return 1.0


class LinuxFontProvider(PlatformFontProvider):
    """Selects installed scalable sans-serif/monospace fonts and rejects X11 bitmap 'fixed' fallback."""

    UI_CANDIDATES = [
        "Noto Sans",
        "Ubuntu",
        "Inter",
        "Cantarell",
        "DejaVu Sans",
        "Liberation Sans",
        "FreeSans",
        "Nimbus Sans L",
        "Latin Modern Sans",
        "Helvetica",
    ]
    MONO_CANDIDATES = [
        "JetBrains Mono",
        "Fira Code",
        "DejaVu Sans Mono",
        "Ubuntu Mono",
        "Liberation Mono",
        "Nimbus Mono L",
        "Courier 10 Pitch",
        "Courier New",
    ]

    def get_ui_font_family(self, available_families: set[str] | None = None) -> str:
        return pick_installed_font(self.UI_CANDIDATES, available_families, "nimbus sans l")

    def get_mono_font_family(self, available_families: set[str] | None = None) -> str:
        return pick_installed_font(self.MONO_CANDIDATES, available_families, "nimbus mono l")


def create_linux_platform() -> PlatformProvider:
    sys_theme = LinuxSystemTheme()
    return PlatformProvider(
        capabilities=PlatformCapabilities(
            os_name="linux",
            native_titlebar_theme=False,
            window_transparency=True,
            native_blur=False,
            system_theme_detection=True,
            high_dpi=True,
            native_file_dialog=True,
            clipboard=True,
            accessibility_api=False,
            reduced_motion=sys_theme.is_reduced_motion(),
        ),
        system_theme=sys_theme,
        font_provider=LinuxFontProvider(),
        dpi_provider=LinuxDpiProvider(),
        window_effects=PlatformWindowEffects(),
    )
