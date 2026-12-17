"""Fluent Design typography ramp and font specification helpers."""

from __future__ import annotations

from dataclasses import dataclass

from pyfluentui.utilities.dpi import get_system_font_family


@dataclass(frozen=True, slots=True)
class TypographyToken:
    """Defines a named Fluent typography style."""

    name: str
    font_size: float
    font_weight: str
    line_height: float
    font_family: str | None = None

    def to_tk_font(self, fallback_family: str | None = None) -> tuple[str, int, str]:
        family = self.font_family or fallback_family or get_system_font_family()
        weight = "bold" if self.font_weight in {"bold", "semibold"} else "normal"
        return (family, int(round(self.font_size)), weight)


class TypographyRamp:
    """WinUI 3 Type Ramp tokens."""

    CAPTION = TypographyToken("Caption", 12.0, "normal", 16.0)
    BODY = TypographyToken("Body", 14.0, "normal", 20.0)
    BODY_STRONG = TypographyToken("BodyStrong", 14.0, "semibold", 20.0)
    BODY_LARGE = TypographyToken("BodyLarge", 18.0, "normal", 24.0)
    SUBTITLE = TypographyToken("Subtitle", 20.0, "semibold", 28.0)
    TITLE = TypographyToken("Title", 28.0, "semibold", 36.0)
    TITLE_LARGE = TypographyToken("TitleLarge", 40.0, "semibold", 52.0)
    DISPLAY = TypographyToken("Display", 68.0, "semibold", 92.0)

    ALL: dict[str, TypographyToken] = {
        "Caption": CAPTION,
        "Body": BODY,
        "BodyStrong": BODY_STRONG,
        "BodyLarge": BODY_LARGE,
        "Subtitle": SUBTITLE,
        "Title": TITLE,
        "TitleLarge": TITLE_LARGE,
        "Display": DISPLAY,
    }


def make_tk_font(font_family: str | None, font_size: float, font_weight: str) -> tuple[str, int, str]:
    """Convert PyFluentUI font attributes into a Tkinter font tuple."""
    family = font_family or get_system_font_family()
    size = max(6, int(round(font_size)))
    norm_weight = (font_weight or "normal").strip().lower()
    tk_weight = "bold" if norm_weight in {"bold", "semibold", "medium", "extrabold", "black"} else "normal"
    return (family, size, tk_weight)
