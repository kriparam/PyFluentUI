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
from pyfluentui.styling.control_templates import (
    ControlRenderer,
    ControlStyle,
    ControlTemplate,
    StyleResolver,
    ThemeResourceResolver,
    VisualStateManager,
)
from pyfluentui.styling.geometry_tokens import ControlGeometrySpec, GeometryResolver
from pyfluentui.styling.materials import MaterialKind, SurfaceMaterial, resolve_material
from pyfluentui.styling.resource_dictionary import ResourceDictionary
from pyfluentui.styling.resources import find_resource
from pyfluentui.styling.styles import Setter, Style
from pyfluentui.styling.theme import DARK_THEME, HIGH_CONTRAST_THEME, LIGHT_THEME, Theme, ThemeMode
from pyfluentui.styling.theme_manager import ThemeChangedEventArgs, ThemeManager
from pyfluentui.styling.typography import (
    REJECTED_BITMAP_FONTS,
    ControlTypography,
    FontDiagnostics,
    FontFallbackProvider,
    FontFamilyResolver,
    FontMetrics,
    FontResolutionDiagnostic,
    FontResourceManager,
    TypographyRamp,
    TypographyToken,
    TypographyTokenResolver,
    detect_tk_font_backend,
    get_font_metrics,
    make_tk_font,
    resolve_font_family,
    resolve_font_weight,
)

__all__ = [
    "AcrylicBrush",
    "Brush",
    "ColorPalette",
    "ControlGeometrySpec",
    "ControlRenderer",
    "ControlStyle",
    "ControlTemplate",
    "ControlTypography",
    "DARK_PALETTE",
    "DARK_THEME",
    "DesignTokens",
    "FLUENT_TOKENS",
    "FontDiagnostics",
    "FontFallbackProvider",
    "FontFamilyResolver",
    "FontMetrics",
    "FontResolutionDiagnostic",
    "FontResourceManager",
    "GeometryResolver",
    "HIGH_CONTRAST_PALETTE",
    "HIGH_CONTRAST_THEME",
    "LIGHT_PALETTE",
    "LIGHT_THEME",
    "LinearGradientBrush",
    "MaterialKind",
    "PropertyAnimation",
    "REJECTED_BITMAP_FONTS",
    "ResourceDictionary",
    "Setter",
    "SolidColorBrush",
    "SpacingScale",
    "Style",
    "StyleResolver",
    "SurfaceMaterial",
    "Theme",
    "ThemeChangedEventArgs",
    "ThemeManager",
    "ThemeMode",
    "ThemeResourceResolver",
    "TypographyRamp",
    "TypographyToken",
    "TypographyTokenResolver",
    "VisualStateManager",
    "detect_tk_font_backend",
    "ease_out_cubic",
    "find_resource",
    "get_font_metrics",
    "interpolate_color",
    "lerp",
    "make_tk_font",
    "resolve_font_family",
    "resolve_font_weight",
    "resolve_material",
]
