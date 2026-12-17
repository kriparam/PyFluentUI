"""Fluent styling, themes, materials, brushes, typography, and resource dictionaries."""

from pyfluentui.styling.animations import PropertyAnimation, ease_out_cubic, interpolate_color, lerp
from pyfluentui.styling.brushes import AcrylicBrush, Brush, LinearGradientBrush, SolidColorBrush
from pyfluentui.styling.colors import (
    DARK_PALETTE,
    FLUENT_TOKENS,
    HIGH_CONTRAST_PALETTE,
    LIGHT_PALETTE,
    ColorPalette,
    DesignTokens,
    SpacingScale,
)
from pyfluentui.styling.control_templates import ControlTemplate
from pyfluentui.styling.materials import MaterialKind, SurfaceMaterial, resolve_material
from pyfluentui.styling.resource_dictionary import ResourceDictionary
from pyfluentui.styling.resources import find_resource
from pyfluentui.styling.styles import Setter, Style
from pyfluentui.styling.theme import DARK_THEME, HIGH_CONTRAST_THEME, LIGHT_THEME, Theme, ThemeMode
from pyfluentui.styling.theme_manager import ThemeChangedEventArgs, ThemeManager
from pyfluentui.styling.typography import TypographyRamp, TypographyToken, make_tk_font, resolve_font_family

__all__ = [
    "AcrylicBrush",
    "Brush",
    "ColorPalette",
    "ControlTemplate",
    "DARK_PALETTE",
    "DARK_THEME",
    "DesignTokens",
    "FLUENT_TOKENS",
    "HIGH_CONTRAST_PALETTE",
    "HIGH_CONTRAST_THEME",
    "LIGHT_PALETTE",
    "LIGHT_THEME",
    "LinearGradientBrush",
    "MaterialKind",
    "PropertyAnimation",
    "ResourceDictionary",
    "Setter",
    "SolidColorBrush",
    "SpacingScale",
    "Style",
    "SurfaceMaterial",
    "Theme",
    "ThemeChangedEventArgs",
    "ThemeManager",
    "ThemeMode",
    "TypographyRamp",
    "TypographyToken",
    "ease_out_cubic",
    "find_resource",
    "interpolate_color",
    "lerp",
    "make_tk_font",
    "resolve_font_family",
    "resolve_material",
]
