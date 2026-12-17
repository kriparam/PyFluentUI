"""DPI scaling and cross-platform helper facades delegating to pyfluentui.platforms."""

from __future__ import annotations

from dataclasses import dataclass
import sys
from typing import Any

from pyfluentui.platforms import get_platform

_available_tk_fonts: set[str] | None = None


@dataclass(slots=True)
class DpiScaleContext:
    """Logical-to-physical pixel scaling helper preventing double-multiplication."""

    scale_factor: float = 1.0

    def to_physical(self, logical_dip: float) -> int:
        """Convert a logical DIP value to integer physical pixels."""
        return max(0, int(round(float(logical_dip) * max(0.5, self.scale_factor))))

    def to_logical(self, physical_px: float) -> float:
        """Convert physical pixels back to logical DIPs."""
        return float(physical_px) / max(0.5, self.scale_factor)

    def scale_thickness(self, value: float) -> float:
        """Scale stroke/border thickness cleanly at integer pixel boundaries."""
        if value <= 0.0:
            return 0.0
        return max(1.0, float(round(value * self.scale_factor)))


_dpi_context = DpiScaleContext(1.0)


def get_dpi_context(native_widget: Any = None) -> DpiScaleContext:
    """Return active DpiScaleContext queried cleanly once from platform provider."""
    if native_widget is not None:
        try:
            scale = get_platform().dpi_provider.get_scale_factor(native_widget)
            _dpi_context.scale_factor = max(1.0, float(scale))
        except Exception:
            pass
    return _dpi_context


def set_dpi_scale_factor(scale_factor: float) -> None:
    """Explicitly configure logical-to-physical DPI scale (useful for DPI testing)."""
    _dpi_context.scale_factor = max(0.5, float(scale_factor))


def set_available_font_families(families: set[str]) -> None:
    """Register installed font families discovered from the active Tk runtime."""
    global _available_tk_fonts
    _available_tk_fonts = set(families)
    try:
        from pyfluentui.styling.typography import FontFamilyResolver

        FontFamilyResolver.clear_cache()
    except Exception:
        pass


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
