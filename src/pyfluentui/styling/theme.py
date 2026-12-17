"""Theme definition bundling ThemeMode, ColorPalette, DesignTokens, and resources."""

from __future__ import annotations

from enum import Enum

from pyfluentui.styling.colors import (
    DARK_PALETTE,
    FLUENT_TOKENS,
    HIGH_CONTRAST_PALETTE,
    LIGHT_PALETTE,
    ColorPalette,
    DesignTokens,
)
from pyfluentui.styling.resource_dictionary import ResourceDictionary


class ThemeMode(str, Enum):
    """Application theme mode."""

    LIGHT = "light"
    DARK = "dark"
    SYSTEM = "system"
    HIGH_CONTRAST = "high_contrast"

    @classmethod
    def coerce(cls, value: ThemeMode | str) -> ThemeMode:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower().replace("-", "_")
            aliases = {"highcontrast": cls.HIGH_CONTRAST}
            if norm in aliases:
                return aliases[norm]
            for m in cls:
                if m.value == norm or m.name.lower() == norm:
                    return m
        raise ValueError(f"Invalid ThemeMode: {value!r}")


class Theme:
    """Encapsulates active colors, design tokens, and theme ResourceDictionary."""

    def __init__(
        self,
        name: str,
        mode: ThemeMode,
        palette: ColorPalette,
        tokens: DesignTokens = FLUENT_TOKENS,
    ) -> None:
        self.name = name
        self.mode = mode
        self.palette = palette
        self.tokens = tokens
        self.resources = ResourceDictionary(palette.to_resource_dict())

    @property
    def is_dark(self) -> bool:
        return self.mode in {ThemeMode.DARK, ThemeMode.HIGH_CONTRAST}


LIGHT_THEME = Theme("FluentLight", ThemeMode.LIGHT, LIGHT_PALETTE)
DARK_THEME = Theme("FluentDark", ThemeMode.DARK, DARK_PALETTE)
HIGH_CONTRAST_THEME = Theme("FluentHighContrast", ThemeMode.HIGH_CONTRAST, HIGH_CONTRAST_PALETTE)
