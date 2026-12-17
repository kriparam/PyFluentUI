"""Fluent Design typography ramp and pixel-accurate cross-platform font resolution."""

from __future__ import annotations

from dataclasses import dataclass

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

    def to_tk_font(self, fallback_family: str | None = None) -> tuple[str, int, str]:
        return make_tk_font(self.font_family or fallback_family, self.font_size, self.font_weight)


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


_MONO_HINT_NAMES = {"consolas", "cascadia code", "cascadia mono", "courier", "courier new", "menlo", "monaco", "jetbrains mono", "dejavu sans mono", "ubuntu mono", "nimbus mono l"}


def resolve_font_family(requested: str | None) -> str:
    """Resolve requested font family to an installed cross-platform scalable font."""
    avail = get_available_font_families()
    if not requested:
        return get_system_font_family()
    norm = requested.strip().lower()
    if norm in _MONO_HINT_NAMES:
        if avail:
            for f in avail:
                if f.lower() == norm:
                    return f
        return get_mono_font_family()
    if avail:
        for f in avail:
            if f.lower() == norm:
                return f
        return get_system_font_family()
    return requested


def make_tk_font(font_family: str | None, font_size: float, font_weight: str) -> tuple[str, int, str]:
    """Convert PyFluentUI DIP font attributes into a pixel-sized Tkinter font tuple."""
    family = resolve_font_family(font_family)
    # Negative integer size in Tk specifies exact pixel height matching WinUI DIPs.
    px_size = -max(9, int(round(font_size)))
    norm_weight = (font_weight or "normal").strip().lower()
    tk_weight = "bold" if norm_weight in {"bold", "semibold", "medium", "extrabold", "black"} else "normal"
    return (family, px_size, tk_weight)
