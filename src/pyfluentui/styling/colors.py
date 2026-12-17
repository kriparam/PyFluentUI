"""Fluent Design color tokens for Light and Dark themes."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class DesignTokens:
    """Reusable Fluent spacing, sizing, and corner-radius design tokens."""

    corner_radius_small: float = 4.0
    corner_radius_medium: float = 6.0
    corner_radius_large: float = 8.0
    corner_radius_pill: float = 999.0

    control_height_small: float = 24.0
    control_height_default: float = 32.0
    control_height_large: float = 40.0

    spacing_xxs: float = 2.0
    spacing_xs: float = 4.0
    spacing_sm: float = 8.0
    spacing_md: float = 12.0
    spacing_lg: float = 16.0
    spacing_xl: float = 24.0
    spacing_xxl: float = 32.0

    border_thin: float = 1.0
    focus_stroke_thickness: float = 2.0


FLUENT_TOKENS = DesignTokens()


@dataclass(frozen=True, slots=True)
class ColorPalette:
    """Semantic Fluent Design color palette."""

    # Required core tokens
    accent: str
    accent_light: str
    accent_dark: str
    background: str
    layer: str
    layer_alt: str
    surface: str
    surface_secondary: str
    text_primary: str
    text_secondary: str
    text_disabled: str
    border: str
    divider: str
    control_fill: str
    control_fill_secondary: str
    control_fill_disabled: str
    focus_stroke: str
    system_success: str
    system_warning: str
    system_error: str
    system_info: str

    # Extended Fluent 2 semantic tokens
    control_fill_tertiary: str = "#e9e9e9"
    control_border: str = "#d1d1d1"
    control_elevation_border: str = "#b8b8b8"
    text_on_accent: str = "#ffffff"
    accent_hover: str = "#1975c5"
    accent_pressed: str = "#004e8c"
    accent_disabled: str = "#c5c5c5"
    subtle_fill: str = "transparent"
    subtle_fill_hover: str = "#eaeaea"
    subtle_fill_pressed: str = "#e0e0e0"
    card_background: str = "#fbfbfb"
    card_border: str = "#e5e5e5"
    flyout_background: str = "#fcfcfc"
    flyout_border: str = "#dfdfdf"
    input_background: str = "#ffffff"
    input_background_hover: str = "#fbfbfb"
    input_background_focused: str = "#ffffff"
    input_bottom_border: str = "#868686"
    success_background: str = "#dff6dd"
    warning_background: str = "#fff4ce"
    error_background: str = "#fde7e9"
    info_background: str = "#f4f4f4"
    extra: dict[str, str] = field(default_factory=dict)

    def to_resource_dict(self) -> dict[str, str]:
        """Return WinUI-style PascalCase and snake_case token mapping."""
        mapping = {
            "Accent": self.accent,
            "AccentLight": self.accent_light,
            "AccentDark": self.accent_dark,
            "Background": self.background,
            "Layer": self.layer,
            "LayerAlt": self.layer_alt,
            "Surface": self.surface,
            "SurfaceSecondary": self.surface_secondary,
            "TextPrimary": self.text_primary,
            "TextSecondary": self.text_secondary,
            "TextDisabled": self.text_disabled,
            "Border": self.border,
            "Divider": self.divider,
            "ControlFill": self.control_fill,
            "ControlFillSecondary": self.control_fill_secondary,
            "ControlFillDisabled": self.control_fill_disabled,
            "FocusStroke": self.focus_stroke,
            "SystemSuccess": self.system_success,
            "SystemWarning": self.system_warning,
            "SystemError": self.system_error,
            "SystemInfo": self.system_info,
            "TextOnAccent": self.text_on_accent,
            "CardBackground": self.card_background,
            "CardBorder": self.card_border,
            "FlyoutBackground": self.flyout_background,
            "FlyoutBorder": self.flyout_border,
        }
        mapping.update(self.extra)
        return mapping


LIGHT_PALETTE = ColorPalette(
    accent="#0067c0",
    accent_light="#60cdff",
    accent_dark="#003e92",
    background="#f3f3f3",
    layer="#f9f9f9",
    layer_alt="#ffffff",
    surface="#ffffff",
    surface_secondary="#f6f6f6",
    text_primary="#1b1b1b",
    text_secondary="#5d5d5d",
    text_disabled="#a0a0a0",
    border="#e0e0e0",
    divider="#e5e5e5",
    control_fill="#fbfbfb",
    control_fill_secondary="#f3f3f3",
    control_fill_disabled="#f5f5f5",
    focus_stroke="#1b1b1b",
    system_success="#0f7b0f",
    system_warning="#9d5d00",
    system_error="#c42b1c",
    system_info="#0067c0",
    control_fill_tertiary="#ebebeb",
    control_border="#dcdcdc",
    control_elevation_border="#c2c2c2",
    text_on_accent="#ffffff",
    accent_hover="#1a76c6",
    accent_pressed="#0055a2",
    accent_disabled="#d0d0d0",
    subtle_fill="transparent",
    subtle_fill_hover="#eaeaea",
    subtle_fill_pressed="#dfdfdf",
    card_background="#fbfbfb",
    card_border="#e5e5e5",
    flyout_background="#fcfcfc",
    flyout_border="#dcdcdc",
    input_background="#ffffff",
    input_background_hover="#fafafa",
    input_background_focused="#ffffff",
    input_bottom_border="#868686",
    success_background="#dff6dd",
    warning_background="#fff4ce",
    error_background="#fde7e9",
    info_background="#eef4fa",
)

DARK_PALETTE = ColorPalette(
    accent="#60cdff",
    accent_light="#99ebff",
    accent_dark="#0078d4",
    background="#202020",
    layer="#272727",
    layer_alt="#2d2d2d",
    surface="#2c2c2c",
    surface_secondary="#323232",
    text_primary="#ffffff",
    text_secondary="#cfcfcf",
    text_disabled="#787878",
    border="#3d3d3d",
    divider="#383838",
    control_fill="#363636",
    control_fill_secondary="#3f3f3f",
    control_fill_disabled="#2d2d2d",
    focus_stroke="#ffffff",
    system_success="#6ccb5f",
    system_warning="#fce100",
    system_error="#ff99a4",
    system_info="#60cdff",
    control_fill_tertiary="#484848",
    control_border="#454545",
    control_elevation_border="#525252",
    text_on_accent="#000000",
    accent_hover="#57c0f0",
    accent_pressed="#47aadc",
    accent_disabled="#434343",
    subtle_fill="transparent",
    subtle_fill_hover="#373737",
    subtle_fill_pressed="#303030",
    card_background="#2b2b2b",
    card_border="#3a3a3a",
    flyout_background="#2c2c2c",
    flyout_border="#424242",
    input_background="#2d2d2d",
    input_background_hover="#343434",
    input_background_focused="#1f1f1f",
    input_bottom_border="#9a9a9a",
    success_background="#1f3b1f",
    warning_background="#433519",
    error_background="#442726",
    info_background="#1f3242",
)
