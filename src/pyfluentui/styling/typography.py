"""Fluent Design typography ramp, font fallback chains, per-control roles, and metric resolution."""

from __future__ import annotations

from dataclasses import dataclass
import sys
from typing import Any

from pyfluentui.utilities.dpi import (
    get_available_font_families,
    get_mono_font_family,
    get_system_font_family,
)


@dataclass(frozen=True, slots=True)
class TypographyToken:
    """Defines a named Fluent typography style."""

    name: str
    font_size: float
    font_weight: str
    line_height: float
    font_family: str | None = None
    character_spacing: float = 0.0
    foreground_token: str = "text_primary"

    def to_tk_font(self, fallback_family: str | None = None) -> tuple[str, int, str]:
        return make_tk_font(self.font_family or fallback_family, self.font_size, self.font_weight)


@dataclass(frozen=True, slots=True)
class FontMetrics:
    """Real rendered font metrics queried from backend or estimated deterministically."""

    family: str
    size_px: int
    ascent: float
    descent: float
    linespace: float

    @property
    def optical_center_offset(self) -> float:
        """Vertical shift from bbox midpoint to cap-height visual center."""
        bbox_mid = self.linespace / 2.0
        cap_mid = (self.ascent * 0.72) / 2.0
        return round((self.ascent - self.ascent * 0.72) + cap_mid - bbox_mid, 2)


class TypographyRamp:
    """WinUI 3 Type Ramp tokens."""

    CAPTION = TypographyToken("Caption", 12.0, "normal", 16.0)
    CAPTION_STRONG = TypographyToken("CaptionStrong", 12.0, "semibold", 16.0)
    BODY = TypographyToken("Body", 14.0, "normal", 20.0)
    BODY_STRONG = TypographyToken("BodyStrong", 14.0, "semibold", 20.0)
    BODY_LARGE = TypographyToken("BodyLarge", 18.0, "normal", 24.0)
    SUBTITLE = TypographyToken("Subtitle", 20.0, "semibold", 28.0)
    TITLE = TypographyToken("Title", 28.0, "semibold", 36.0)
    TITLE_LARGE = TypographyToken("TitleLarge", 40.0, "semibold", 52.0)
    DISPLAY = TypographyToken("Display", 68.0, "semibold", 92.0)

    ALL: dict[str, TypographyToken] = {
        "Caption": CAPTION,
        "CaptionStrong": CAPTION_STRONG,
        "Body": BODY,
        "BodyStrong": BODY_STRONG,
        "BodyLarge": BODY_LARGE,
        "Subtitle": SUBTITLE,
        "Title": TITLE,
        "TitleLarge": TITLE_LARGE,
        "Display": DISPLAY,
    }


_MONO_HINT_NAMES = {
    "consolas",
    "cascadia code",
    "cascadia mono",
    "courier",
    "courier new",
    "menlo",
    "monaco",
    "sf mono",
    "jetbrains mono",
    "dejavu sans mono",
    "ubuntu mono",
    "nimbus mono l",
}


class FontFallbackProvider:
    """Provides platform-specific UI and monospace font fallback chains."""

    WINDOWS_UI = ("Segoe UI Variable", "Segoe UI", "Calibri", "Arial")
    LINUX_UI = ("Noto Sans", "Ubuntu", "Nimbus Sans L", "DejaVu Sans", "Liberation Sans")
    MACOS_UI = ("SF Pro Text", "Helvetica Neue", "Helvetica", "Arial")

    WINDOWS_MONO = ("Cascadia Mono", "Consolas", "Courier New")
    LINUX_MONO = ("JetBrains Mono", "Ubuntu Mono", "DejaVu Sans Mono", "Nimbus Mono L", "Courier New")
    MACOS_MONO = ("SF Mono", "Menlo", "Monaco", "Courier New")

    @classmethod
    def get_ui_chain(cls, platform_name: str | None = None) -> tuple[str, ...]:
        plat = (platform_name or sys.platform).lower()
        if plat.startswith("win"):
            return cls.WINDOWS_UI + cls.LINUX_UI
        if plat == "darwin" or plat == "macos":
            return cls.MACOS_UI + cls.LINUX_UI
        return cls.LINUX_UI

    @classmethod
    def get_mono_chain(cls, platform_name: str | None = None) -> tuple[str, ...]:
        plat = (platform_name or sys.platform).lower()
        if plat.startswith("win"):
            return cls.WINDOWS_MONO + cls.LINUX_MONO
        if plat == "darwin" or plat == "macos":
            return cls.MACOS_MONO + cls.LINUX_MONO
        return cls.LINUX_MONO


class FontFamilyResolver:
    """Resolves requested font families cleanly against installed platform fonts with caching."""

    preferred_ui_font: str = "Segoe UI"
    preferred_mono_font: str = "Consolas"
    _cache: dict[tuple[str, tuple[str, ...] | None], str] = {}

    @classmethod
    def clear_cache(cls) -> None:
        cls._cache.clear()

    @classmethod
    def configure_preferred_fonts(cls, ui_font: str | None = None, mono_font: str | None = None) -> None:
        if ui_font:
            cls.preferred_ui_font = ui_font
        if mono_font:
            cls.preferred_mono_font = mono_font
        cls.clear_cache()

    @classmethod
    def resolve(
        cls,
        requested: str | None,
        available: set[str] | None = None,
        platform_name: str | None = None,
    ) -> str:
        avail = available if available is not None else get_available_font_families()
        avail_map = {f.lower(): f for f in avail} if avail else None
        key = ((requested or "").strip().lower(), tuple(sorted(avail_map.keys())) if avail_map else None)
        if platform_name is None and key in cls._cache:
            return cls._cache[key]

        norm = (requested or "").strip().lower()
        is_mono = norm in _MONO_HINT_NAMES or norm == cls.preferred_mono_font.lower()
        chain = FontFallbackProvider.get_mono_chain(platform_name) if is_mono else FontFallbackProvider.get_ui_chain(platform_name)

        resolved: str | None = None
        if avail_map:
            if norm and norm in avail_map:
                resolved = avail_map[norm]
            else:
                for cand in chain:
                    if cand.lower() in avail_map:
                        resolved = avail_map[cand.lower()]
                        break
            if resolved is None:
                resolved = get_mono_font_family() if is_mono else get_system_font_family()
        else:
            if not requested:
                resolved = get_system_font_family()
            elif is_mono:
                resolved = get_mono_font_family()
            elif norm in {"segoe ui", "segoe ui variable"} and platform_name is None:
                resolved = get_system_font_family()
            else:
                resolved = requested

        if platform_name is None:
            cls._cache[key] = resolved
        return resolved


class FontResourceManager:
    """Centralized singleton registry managing custom role fonts and metric lookups."""

    _instance: FontResourceManager | None = None

    def __init__(self) -> None:
        self._role_overrides: dict[str, str] = {}

    @classmethod
    def instance(cls) -> FontResourceManager:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register_font(self, role_or_key: str, font_family: str) -> None:
        """Bind a named typography role or control key to a custom font family."""
        self._role_overrides[role_or_key.lower()] = font_family

    def get_font_for_role(self, role: str, default_family: str | None = None) -> str:
        override = self._role_overrides.get(role.lower())
        return FontFamilyResolver.resolve(override or default_family)

    def reset(self) -> None:
        self._role_overrides.clear()


class ControlTypography:
    """Per-control and per-part Fluent typography specifications."""

    ROLES: dict[str, TypographyToken] = {
        "button": TypographyToken("Button", 14.0, "normal", 20.0),
        "hyperlink_button": TypographyToken("HyperlinkButton", 14.0, "normal", 20.0, foreground_token="accent"),
        "text_box": TypographyToken("TextBox", 14.0, "normal", 20.0),
        "text_box_header": TypographyToken("TextBoxHeader", 14.0, "normal", 20.0),
        "text_box_placeholder": TypographyToken("TextBoxPlaceholder", 14.0, "normal", 20.0, foreground_token="text_secondary"),
        "text_box_description": TypographyToken("TextBoxDescription", 12.0, "normal", 16.0, foreground_token="text_secondary"),
        "combo_box": TypographyToken("ComboBox", 14.0, "normal", 20.0),
        "check_box": TypographyToken("CheckBox", 14.0, "normal", 20.0),
        "radio_button": TypographyToken("RadioButton", 14.0, "normal", 20.0),
        "toggle_switch": TypographyToken("ToggleSwitch", 14.0, "normal", 20.0),
        "slider_header": TypographyToken("SliderHeader", 14.0, "normal", 20.0),
        "navigation_item": TypographyToken("NavigationItem", 14.0, "normal", 20.0),
        "navigation_group_header": TypographyToken("NavigationGroupHeader", 12.0, "semibold", 16.0, foreground_token="text_secondary"),
        "navigation_header": TypographyToken("NavigationHeader", 24.0, "semibold", 32.0),
        "tab_header": TypographyToken("TabHeader", 13.0, "normal", 18.0),
        "menu_item": TypographyToken("MenuItem", 14.0, "normal", 20.0),
        "menu_shortcut": TypographyToken("MenuShortcut", 12.0, "normal", 16.0, foreground_token="text_secondary"),
        "dialog_title": TypographyToken("DialogTitle", 20.0, "semibold", 28.0),
        "dialog_body": TypographyToken("DialogBody", 14.0, "normal", 20.0),
        "tool_tip": TypographyToken("ToolTip", 12.0, "normal", 16.0),
        "list_item": TypographyToken("ListItem", 14.0, "normal", 20.0),
        "data_grid_header": TypographyToken("DataGridHeader", 13.0, "semibold", 18.0),
        "data_grid_cell": TypographyToken("DataGridCell", 14.0, "normal", 20.0),
        "progress_label": TypographyToken("ProgressLabel", 12.0, "normal", 16.0, foreground_token="text_secondary"),
        "info_bar_title": TypographyToken("InfoBarTitle", 14.0, "semibold", 20.0),
        "info_bar_message": TypographyToken("InfoBarMessage", 14.0, "normal", 20.0),
        "caption": TypographyRamp.CAPTION,
    }


class TypographyTokenResolver:
    """Resolves typography tokens by ramp key or control role into rendered font specs."""

    @classmethod
    def resolve(cls, role_or_token: str, override_family: str | None = None) -> TypographyToken:
        if role_or_token in TypographyRamp.ALL:
            tok = TypographyRamp.ALL[role_or_token]
        elif role_or_token.lower() in ControlTypography.ROLES:
            tok = ControlTypography.ROLES[role_or_token.lower()]
        else:
            tok = TypographyRamp.BODY
        resolved_family = FontResourceManager.instance().get_font_for_role(
            role_or_token, override_family or tok.font_family
        )
        return TypographyToken(
            name=tok.name,
            font_size=tok.font_size,
            font_weight=tok.font_weight,
            line_height=tok.line_height,
            font_family=resolved_family,
            character_spacing=tok.character_spacing,
            foreground_token=tok.foreground_token,
        )


def resolve_font_family(requested: str | None) -> str:
    """Resolve requested font family to an installed cross-platform scalable font."""
    return FontFamilyResolver.resolve(requested)


def make_tk_font(font_family: str | None, font_size: float, font_weight: str = "normal") -> tuple[str, int, str]:
    """Convert PyFluentUI DIP font attributes into a pixel-sized Tkinter font tuple."""
    family = FontFamilyResolver.resolve(font_family)
    # Negative integer size in Tk specifies exact pixel height matching WinUI DIPs.
    px_size = -max(9, int(round(font_size)))
    norm_weight = (font_weight or "normal").strip().lower()
    tk_weight = "bold" if norm_weight in {"bold", "semibold", "medium", "extrabold", "black"} else "normal"
    return (family, px_size, tk_weight)


def get_font_metrics(
    font_family: str | None,
    font_size: float,
    font_weight: str = "normal",
    backend: Any = None,
) -> FontMetrics:
    """Query actual Tk font ascent/descent/linespace metrics when a backend is available."""
    fam, px_size, tk_weight = make_tk_font(font_family, font_size, font_weight)
    if backend is not None and hasattr(backend, "_get_font"):
        try:
            tkf = backend._get_font(fam, font_size, font_weight)
            ascent = float(tkf.metrics("ascent") or font_size * 0.8)
            descent = float(tkf.metrics("descent") or font_size * 0.25)
            linespace = float(tkf.metrics("linespace") or max(ascent + descent, font_size * 1.35))
            return FontMetrics(fam, px_size, ascent, descent, linespace)
        except Exception:
            pass
    ascent = round(font_size * 0.82, 2)
    descent = round(font_size * 0.26, 2)
    linespace = round(max(ascent + descent, font_size * 1.38), 2)
    return FontMetrics(fam, px_size, ascent, descent, linespace)
