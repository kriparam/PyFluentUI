"""Fluent Design typography ramp, font fallback chains, diagnostics, and metric resolution."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import logging
import sys
from typing import Any

from pyfluentui.utilities.dpi import (
    get_available_font_families,
    get_mono_font_family,
    get_system_font_family,
)

_LOG = logging.getLogger("pyfluentui.typography")

REJECTED_BITMAP_FONTS = frozenset({"fixed", "cursor", "clean", "terminal"})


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
    is_fixed_metric: bool = False

    @property
    def optical_center_offset(self) -> float:
        """Vertical shift from bbox midpoint to cap-height visual center."""
        bbox_mid = self.linespace / 2.0
        cap_mid = (self.ascent * 0.72) / 2.0
        return round((self.ascent - self.ascent * 0.72) + cap_mid - bbox_mid, 2)


@dataclass(frozen=True, slots=True)
class FontResolutionDiagnostic:
    """Structured diagnostic record for every font family, weight, and metric resolution."""

    requested_family: str
    resolved_family: str
    actual_family: str
    requested_weight: str
    resolved_weight: str
    actual_weight: str
    size_px: int
    ascent: float
    descent: float
    linespace: float
    is_fixed_metric: bool
    fallback_used: bool
    rejected_fixed: bool
    font_backend: str
    platform: str
    warning: str = ""


class FontDiagnostics:
    """Centralized recorder and logger for PyFluentUI font resolution events."""

    _instance: FontDiagnostics | None = None

    def __init__(self, maxlen: int = 200) -> None:
        self._records: deque[FontResolutionDiagnostic] = deque(maxlen=maxlen)

    @classmethod
    def instance(cls) -> FontDiagnostics:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def record(self, entry: FontResolutionDiagnostic, emit_log: bool = True) -> FontResolutionDiagnostic:
        self._records.append(entry)
        if emit_log:
            if entry.warning or entry.rejected_fixed:
                _LOG.warning(
                    "Font resolution [%s -> %s (actual=%s), weight=%s->%s (actual=%s), backend=%s]: %s",
                    entry.requested_family,
                    entry.resolved_family,
                    entry.actual_family,
                    entry.requested_weight,
                    entry.resolved_weight,
                    entry.actual_weight,
                    entry.font_backend,
                    entry.warning or "rejected bitmap 'fixed' font",
                )
            else:
                _LOG.debug(
                    "Font resolved: req=%s -> res=%s (actual=%s), weight=%s->%s (actual=%s), size=%dpx, metrics=%g/%g/%g, backend=%s",
                    entry.requested_family,
                    entry.resolved_family,
                    entry.actual_family,
                    entry.requested_weight,
                    entry.resolved_weight,
                    entry.actual_weight,
                    entry.size_px,
                    entry.ascent,
                    entry.descent,
                    entry.linespace,
                    entry.font_backend,
                )
        return entry

    def history(self) -> list[FontResolutionDiagnostic]:
        return list(self._records)

    def latest(self) -> FontResolutionDiagnostic | None:
        return self._records[-1] if self._records else None

    def rejected_fixed_events(self) -> list[FontResolutionDiagnostic]:
        return [r for r in self._records if r.rejected_fixed]

    def summary(self) -> dict[str, Any]:
        records = list(self._records)
        return {
            "total_resolutions": len(records),
            "rejected_fixed_count": sum(1 for r in records if r.rejected_fixed),
            "fallback_count": sum(1 for r in records if r.fallback_used),
            "latest": records[-1] if records else None,
        }

    def clear(self) -> None:
        self._records.clear()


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
    """Configurable platform-specific UI and monospace font fallback chains."""

    WINDOWS_UI: tuple[str, ...] = ("Segoe UI Variable", "Segoe UI", "Calibri", "Arial")
    LINUX_UI: tuple[str, ...] = (
        "Noto Sans",
        "Ubuntu",
        "Inter",
        "Cantarell",
        "DejaVu Sans",
        "Liberation Sans",
        "Nimbus Sans L",
        "FreeSans",
        "Helvetica",
    )
    MACOS_UI: tuple[str, ...] = ("SF Pro Text", "Helvetica Neue", "Helvetica", "Arial")

    WINDOWS_MONO: tuple[str, ...] = ("Cascadia Mono", "Consolas", "Courier New")
    LINUX_MONO: tuple[str, ...] = (
        "JetBrains Mono",
        "DejaVu Sans Mono",
        "Ubuntu Mono",
        "Liberation Mono",
        "Nimbus Mono L",
        "Courier New",
    )
    MACOS_MONO: tuple[str, ...] = ("SF Mono", "Menlo", "Monaco", "Courier New")

    _custom_ui: dict[str, tuple[str, ...]] = {}
    _custom_mono: dict[str, tuple[str, ...]] = {}

    @classmethod
    def _normalize_platform(cls, platform_name: str | None) -> str:
        plat = (platform_name or sys.platform).lower()
        if plat.startswith("win"):
            return "windows"
        if plat in {"darwin", "macos"}:
            return "macos"
        return "linux"

    @classmethod
    def configure_platform_candidates(
        cls,
        platform_name: str,
        ui_candidates: list[str] | tuple[str, ...] | None = None,
        mono_candidates: list[str] | tuple[str, ...] | None = None,
    ) -> None:
        key = cls._normalize_platform(platform_name)
        if ui_candidates is not None:
            cls._custom_ui[key] = tuple(ui_candidates)
        if mono_candidates is not None:
            cls._custom_mono[key] = tuple(mono_candidates)
        FontFamilyResolver.clear_cache()

    @classmethod
    def reset_platform_candidates(cls) -> None:
        cls._custom_ui.clear()
        cls._custom_mono.clear()
        FontFamilyResolver.clear_cache()

    @classmethod
    def get_ui_chain(cls, platform_name: str | None = None) -> tuple[str, ...]:
        key = cls._normalize_platform(platform_name)
        if key in cls._custom_ui:
            return cls._custom_ui[key]
        if key == "windows":
            return cls.WINDOWS_UI + cls.LINUX_UI
        if key == "macos":
            return cls.MACOS_UI + cls.LINUX_UI
        return cls.LINUX_UI

    @classmethod
    def get_mono_chain(cls, platform_name: str | None = None) -> tuple[str, ...]:
        key = cls._normalize_platform(platform_name)
        if key in cls._custom_mono:
            return cls._custom_mono[key]
        if key == "windows":
            return cls.WINDOWS_MONO + cls.LINUX_MONO
        if key == "macos":
            return cls.MACOS_MONO + cls.LINUX_MONO
        return cls.LINUX_MONO


def detect_tk_font_backend(available_families: set[str] | None = None, platform_name: str | None = None) -> str:
    """Identify whether active Tk runtime uses Xft/Fontconfig, legacy X11 XLFD, or native OS APIs."""
    key = FontFallbackProvider._normalize_platform(platform_name)
    if key in {"windows", "macos"}:
        return "native"
    avail = available_families if available_families is not None else get_available_font_families()
    if not avail:
        return "unknown"
    lowered = {f.lower() for f in avail}
    if any(x in lowered for x in ("noto sans", "dejavu sans", "liberation sans", "ubuntu")) or len(avail) >= 80:
        return "xft/fontconfig"
    return "x11-xlfd"


def resolve_font_weight(requested_weight: str | None) -> tuple[str, str]:
    """Return (normalized_logical_weight, tk_weight) for Regular/Medium/SemiBold/Bold."""
    norm = (requested_weight or "normal").strip().lower()
    if norm in {"regular", "normal"}:
        logical = "regular" if norm == "regular" else "normal"
        return logical, "normal"
    if norm in {"light", "thin", "extralight", "ultralight"}:
        return norm, "normal"
    if norm in {"medium", "semibold", "demibold", "bold", "extrabold", "ultrabold", "black", "heavy"}:
        return norm, "bold"
    return norm or "normal", "normal"


class FontFamilyResolver:
    """Resolves requested font families cleanly against installed fonts and rejects 'fixed' fallback."""

    preferred_ui_font: str = "Segoe UI"
    preferred_mono_font: str = "Consolas"
    _cache: dict[tuple[str, tuple[str, ...] | None, str], str] = {}
    _runtime_verified_map: dict[str, str] = {}

    @classmethod
    def clear_cache(cls) -> None:
        cls._cache.clear()
        cls._runtime_verified_map.clear()

    @classmethod
    def configure_preferred_fonts(cls, ui_font: str | None = None, mono_font: str | None = None) -> None:
        if ui_font:
            cls.preferred_ui_font = ui_font
        if mono_font:
            cls.preferred_mono_font = mono_font
        cls.clear_cache()

    @classmethod
    def register_runtime_fallback(cls, requested_family: str, verified_family: str) -> None:
        """Cache a Tk-verified non-'fixed' family so measurement and rendering stay identical."""
        req_key = (requested_family or "").strip().lower()
        if req_key and verified_family and verified_family.lower() not in REJECTED_BITMAP_FONTS:
            cls._runtime_verified_map[req_key] = verified_family

    @classmethod
    def resolve_with_diagnostic(
        cls,
        requested: str | None,
        available: set[str] | None = None,
        platform_name: str | None = None,
        size: float = 14.0,
        weight: str = "normal",
    ) -> tuple[str, FontResolutionDiagnostic]:
        """Resolve font family while rejecting bitmap 'fixed' and emitting structured diagnostic info."""
        avail = available if available is not None else get_available_font_families()
        avail_map = {f.lower(): f for f in avail} if avail else None
        plat_key = FontFallbackProvider._normalize_platform(platform_name)
        req_str = requested or cls.preferred_ui_font
        norm = (requested or "").strip().lower()
        rejected_fixed = norm in REJECTED_BITMAP_FONTS
        is_mono = norm in _MONO_HINT_NAMES or norm == cls.preferred_mono_font.lower()
        chain = FontFallbackProvider.get_mono_chain(plat_key) if is_mono else FontFallbackProvider.get_ui_chain(plat_key)
        font_backend = detect_tk_font_backend(avail, plat_key)
        logical_w, tk_w = resolve_font_weight(weight)

        resolved: str | None = None
        fallback_used = False
        warning = ""

        if platform_name is None and not rejected_fixed and norm in cls._runtime_verified_map:
            resolved = cls._runtime_verified_map[norm]
            fallback_used = resolved.lower() != norm
        elif avail_map is not None:
            if norm and norm in avail_map and not rejected_fixed:
                resolved = avail_map[norm]
            else:
                if rejected_fixed:
                    warning = f"Rejected disallowed bitmap font {requested!r}; selecting scalable fallback"
                elif norm:
                    warning = f"Requested font {requested!r} unavailable under {font_backend}; using fallback chain"
                fallback_used = True
                for cand in chain:
                    ck = cand.lower()
                    if ck in avail_map and ck not in REJECTED_BITMAP_FONTS:
                        resolved = avail_map[ck]
                        break
                if resolved is None:
                    sys_fam = get_mono_font_family() if is_mono else get_system_font_family()
                    if sys_fam and sys_fam.lower() not in REJECTED_BITMAP_FONTS and sys_fam.lower() in avail_map:
                        resolved = avail_map[sys_fam.lower()]
                if resolved is None:
                    for ck, orig in sorted(avail_map.items()):
                        if ck not in REJECTED_BITMAP_FONTS:
                            resolved = orig
                            break
                if resolved is None:
                    rejected_fixed = True
                    resolved = chain[0]
                    warning = f"No non-fixed fonts found in available list for {requested!r}"
        else:
            if rejected_fixed:
                fallback_used = True
                warning = f"Rejected disallowed bitmap font {requested!r}; using scalable fallback"
                resolved = chain[0]
            elif not requested:
                resolved = get_system_font_family()
            elif is_mono:
                resolved = get_mono_font_family()
                fallback_used = resolved.lower() != norm
            elif norm in {"segoe ui", "segoe ui variable"} and platform_name is None:
                resolved = get_system_font_family()
                fallback_used = resolved.lower() != norm
            else:
                resolved = requested

        px_size = max(9, int(round(size)))
        diag = FontResolutionDiagnostic(
            requested_family=req_str,
            resolved_family=resolved,
            actual_family=resolved,
            requested_weight=logical_w,
            resolved_weight=tk_w,
            actual_weight=tk_w,
            size_px=px_size,
            ascent=round(size * 0.82, 2),
            descent=round(size * 0.26, 2),
            linespace=round(max(size * 1.08, size * 1.38), 2),
            is_fixed_metric=resolved.lower() in REJECTED_BITMAP_FONTS,
            fallback_used=fallback_used,
            rejected_fixed=rejected_fixed,
            font_backend=font_backend,
            platform=plat_key,
            warning=warning,
        )
        return resolved, diag

    @classmethod
    def resolve(
        cls,
        requested: str | None,
        available: set[str] | None = None,
        platform_name: str | None = None,
    ) -> str:
        avail = available if available is not None else get_available_font_families()
        avail_tuple = tuple(sorted(f.lower() for f in avail)) if avail else None
        plat_key = FontFallbackProvider._normalize_platform(platform_name)
        key = ((requested or "").strip().lower(), avail_tuple, plat_key)
        if platform_name is None and available is None and key in cls._cache:
            cached = cls._cache[key]
            return cls._runtime_verified_map.get((requested or "").strip().lower(), cached)

        resolved, diag = cls.resolve_with_diagnostic(
            requested, available=avail, platform_name=platform_name
        )
        if diag.fallback_used or diag.rejected_fixed:
            FontDiagnostics.instance().record(diag, emit_log=False)
        if platform_name is None and available is None:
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
    """Resolve requested font family to an installed non-'fixed' scalable font."""
    return FontFamilyResolver.resolve(requested)


def make_tk_font(font_family: str | None, font_size: float, font_weight: str = "normal") -> tuple[str, int, str]:
    """Convert PyFluentUI DIP font attributes into a pixel-sized Tkinter font tuple."""
    family = FontFamilyResolver.resolve(font_family)
    # Negative integer size in Tk specifies exact pixel height matching WinUI DIPs.
    px_size = -max(9, int(round(font_size)))
    _logical_w, tk_weight = resolve_font_weight(font_weight)
    return (family, px_size, tk_weight)


def get_font_metrics(
    font_family: str | None,
    font_size: float,
    font_weight: str = "normal",
    backend: Any = None,
) -> FontMetrics:
    """Query actual Tk font ascent/descent/linespace metrics when a backend is available."""
    fam, px_size, _tk_weight = make_tk_font(font_family, font_size, font_weight)
    if backend is not None and hasattr(backend, "_get_font"):
        try:
            tkf = backend._get_font(fam, font_size, font_weight)
            act = tkf.actual()
            met = tkf.metrics()
            act_fam = str(act.get("family", fam))
            ascent = float(met.get("ascent") or font_size * 0.8)
            descent = float(met.get("descent") or font_size * 0.25)
            linespace = float(met.get("linespace") or max(ascent + descent, font_size * 1.35))
            is_fixed = bool(met.get("fixed", 0))
            return FontMetrics(act_fam, px_size, ascent, descent, linespace, is_fixed_metric=is_fixed)
        except Exception:
            pass
    ascent = round(font_size * 0.82, 2)
    descent = round(font_size * 0.26, 2)
    linespace = round(max(ascent + descent, font_size * 1.38), 2)
    return FontMetrics(fam, px_size, ascent, descent, linespace, is_fixed_metric=False)
