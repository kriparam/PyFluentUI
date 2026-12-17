"""Fluent Design color tokens, spacing scale, and palettes (Light, Dark, HighContrast)."""

from __future__ import annotations

from dataclasses import dataclass, field


class SpacingScale:
    """Centralized Fluent Design spacing scale (4px base unit)."""

    SPACE_4 = 4.0
    SPACE_8 = 8.0
    SPACE_12 = 12.0
    SPACE_16 = 16.0
    SPACE_20 = 20.0
    SPACE_24 = 24.0
    SPACE_32 = 32.0
    SPACE_40 = 40.0
    SPACE_48 = 48.0
    SPACE_64 = 64.0


@dataclass(frozen=True, slots=True)
class DesignTokens:
    """Reusable Fluent spacing, sizing, and corner-radius design tokens."""

    corner_radius_small: float = 4.0
    corner_radius_medium: float = 6.0
    corner_radius_large: float = 8.0
    corner_radius_xlarge: float = 12.0
    corner_radius_pill: float = 999.0

    control_height_small: float = 24.0
    control_height_default: float = 32.0
    control_height_large: float = 40.0

    spacing_xxs: float = 2.0
    spacing_xs: float = SpacingScale.SPACE_4
    spacing_sm: float = SpacingScale.SPACE_8
    spacing_md: float = SpacingScale.SPACE_12
    spacing_lg: float = SpacingScale.SPACE_16
    spacing_xl: float = SpacingScale.SPACE_24
    spacing_xxl: float = SpacingScale.SPACE_32
    spacing_3xl: float = SpacingScale.SPACE_40
    spacing_4xl: float = SpacingScale.SPACE_48

    border_thin: float = 1.0
    focus_stroke_thickness: float = 2.0


FLUENT_TOKENS = DesignTokens()


@dataclass(frozen=True, slots=True)
class ColorPalette:
    """Semantic Fluent 2 Design color palette."""

    # Core semantic tokens
    accent: str
    accent_light: str
    accent_dark: str
    background: str
    background_secondary: str
    layer: str
    layer_alt: str
    surface: str
    surface_secondary: str
    surface_elevated: str
    text_primary: str
    text_secondary: str
    text_disabled: str
    border: str
    border_subtle: str
    divider: str
    control_fill: str
    control_fill_secondary: str
    control_fill_disabled: str
    focus_stroke: str
    system_success: str
    system_warning: str
    system_error: str
    system_info: str

    # Extended Fluent 2 interaction & gallery tokens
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
    card_background: str = "#ffffff"
    card_border: str = "#e5e5e5"
    flyout_background: str = "#fcfcfc"
    flyout_border: str = "#dcdcdc"
    input_background: str = "#ffffff"
    input_background_hover: str = "#fbfbfb"
    input_background_focused: str = "#ffffff"
    input_bottom_border: str = "#868686"
    success_background: str = "#dff6dd"
    warning_background: str = "#fff4ce"
    error_background: str = "#fde7e9"
    info_background: str = "#eef4fa"
    shadow_subtle: str = "#e2e2e2"
    hero_background: str = "#e8f1fb"
    hero_accent: str = "#005fb8"
    code_background: str = "#f8f9fa"
    code_keyword: str = "#0033b3"
    code_string: str = "#067d17"
    code_comment: str = "#6c757d"
    code_number: str = "#1750eb"
    code_builtin: str = "#795e26"
    extra: dict[str, str] = field(default_factory=dict)

    # Aliases matching Section 4.5 naming
    @property
    def control_fill_hover(self) -> str:
        return self.control_fill_secondary

    @property
    def control_fill_pressed(self) -> str:
        return self.control_fill_tertiary

    @property
    def error(self) -> str:
        return self.system_error

    @property
    def warning(self) -> str:
        return self.system_warning

    @property
    def success(self) -> str:
        return self.system_success

    def to_resource_dict(self) -> dict[str, str]:
        """Return WinUI-style PascalCase token mapping."""
        mapping = {
            "Accent": self.accent,
            "AccentLight": self.accent_light,
            "AccentDark": self.accent_dark,
            "AccentHover": self.accent_hover,
            "AccentPressed": self.accent_pressed,
            "Background": self.background,
            "BackgroundSecondary": self.background_secondary,
            "Layer": self.layer,
            "LayerAlt": self.layer_alt,
            "Surface": self.surface,
            "SurfaceSecondary": self.surface_secondary,
            "SurfaceElevated": self.surface_elevated,
            "TextPrimary": self.text_primary,
            "TextSecondary": self.text_secondary,
            "TextDisabled": self.text_disabled,
            "Border": self.border,
            "BorderSubtle": self.border_subtle,
            "Divider": self.divider,
            "ControlFill": self.control_fill,
            "ControlFillHover": self.control_fill_secondary,
            "ControlFillPressed": self.control_fill_tertiary,
            "ControlFillSecondary": self.control_fill_secondary,
            "ControlFillDisabled": self.control_fill_disabled,
            "FocusStroke": self.focus_stroke,
            "SystemSuccess": self.system_success,
            "SystemWarning": self.system_warning,
            "SystemError": self.system_error,
            "SystemInfo": self.system_info,
            "Success": self.system_success,
            "Warning": self.system_warning,
            "Error": self.system_error,
            "TextOnAccent": self.text_on_accent,
            "CardBackground": self.card_background,
            "CardBorder": self.card_border,
            "FlyoutBackground": self.flyout_background,
            "FlyoutBorder": self.flyout_border,
        }
        mapping.update(self.extra)
        return mapping


LIGHT_PALETTE = ColorPalette(
    accent="#005fb8",
    accent_light="#60cdff",
    accent_dark="#003e92",
    background="#f3f3f3",
    background_secondary="#eeeeee",
    layer="#f6f6f6",
    layer_alt="#f9f9f9",
    surface="#ffffff",
    surface_secondary="#f5f5f5",
    surface_elevated="#ffffff",
    text_primary="#1a1a1a",
    text_secondary="#5f5f5f",
    text_disabled="#9e9e9e",
    border="#e0e0e0",
    border_subtle="#ebebeb",
    divider="#e5e5e5",
    control_fill="#fbfbfb",
    control_fill_secondary="#f3f3f3",
    control_fill_disabled="#f5f5f5",
    focus_stroke="#1a1a1a",
    system_success="#0f7b0f",
    system_warning="#9d5d00",
    system_error="#c42b1c",
    system_info="#005fb8",
    control_fill_tertiary="#eaeaea",
    control_border="#d6d6d6",
    control_elevation_border="#bcbcbc",
    text_on_accent="#ffffff",
    accent_hover="#196ebf",
    accent_pressed="#004d96",
    accent_disabled="#c9d5e2",
    subtle_fill="transparent",
    subtle_fill_hover="#ebebeb",
    subtle_fill_pressed="#e2e2e2",
    card_background="#ffffff",
    card_border="#e5e5e5",
    flyout_background="#fcfcfc",
    flyout_border="#d8d8d8",
    input_background="#ffffff",
    input_background_hover="#fafafa",
    input_background_focused="#ffffff",
    input_bottom_border="#868686",
    success_background="#dff6dd",
    warning_background="#fff4ce",
    error_background="#fde7e9",
    info_background="#edf4fc",
    shadow_subtle="#e4e4e4",
    hero_background="#e8f1fb",
    hero_accent="#005fb8",
    code_background="#f6f8fa",
    code_keyword="#0550ae",
    code_string="#0a3069",
    code_comment="#6e7781",
    code_number="#0550ae",
    code_builtin="#953800",
)

DARK_PALETTE = ColorPalette(
    accent="#60cdff",
    accent_light="#99ebff",
    accent_dark="#0078d4",
    background="#202020",
    background_secondary="#1c1c1c",
    layer="#242424",
    layer_alt="#272727",
    surface="#2d2d2d",
    surface_secondary="#323232",
    surface_elevated="#333333",
    text_primary="#ffffff",
    text_secondary="#c8c8c8",
    text_disabled="#787878",
    border="#3d3d3d",
    border_subtle="#333333",
    divider="#363636",
    control_fill="#343434",
    control_fill_secondary="#3d3d3d",
    control_fill_disabled="#2b2b2b",
    focus_stroke="#ffffff",
    system_success="#6ccb5f",
    system_warning="#fce100",
    system_error="#ff99a4",
    system_info="#60cdff",
    control_fill_tertiary="#454545",
    control_border="#464646",
    control_elevation_border="#555555",
    text_on_accent="#000000",
    accent_hover="#57c0f0",
    accent_pressed="#47aadc",
    accent_disabled="#404850",
    subtle_fill="transparent",
    subtle_fill_hover="#333333",
    subtle_fill_pressed="#2c2c2c",
    card_background="#2b2b2b",
    card_border="#393939",
    flyout_background="#2c2c2c",
    flyout_border="#444444",
    input_background="#2d2d2d",
    input_background_hover="#343434",
    input_background_focused="#1f1f1f",
    input_bottom_border="#9a9a9a",
    success_background="#1f3b1f",
    warning_background="#433519",
    error_background="#442726",
    info_background="#1e3244",
    shadow_subtle="#171717",
    hero_background="#1e2d3d",
    hero_accent="#60cdff",
    code_background="#1b1b1b",
    code_keyword="#569cd6",
    code_string="#ce9178",
    code_comment="#6a9955",
    code_number="#b5cea8",
    code_builtin="#dcdcaa",
)

HIGH_CONTRAST_PALETTE = ColorPalette(
    accent="#1aebff",
    accent_light="#6ff3ff",
    accent_dark="#00b7c3",
    background="#000000",
    background_secondary="#000000",
    layer="#000000",
    layer_alt="#0a0a0a",
    surface="#000000",
    surface_secondary="#111111",
    surface_elevated="#111111",
    text_primary="#ffffff",
    text_secondary="#ffff00",
    text_disabled="#3ff23f",
    border="#ffffff",
    border_subtle="#ffffff",
    divider="#ffffff",
    control_fill="#000000",
    control_fill_secondary="#1aebff",
    control_fill_disabled="#000000",
    focus_stroke="#ffff00",
    system_success="#3ff23f",
    system_warning="#ffff00",
    system_error="#ff6b6b",
    system_info="#1aebff",
    control_fill_tertiary="#1aebff",
    control_border="#ffffff",
    control_elevation_border="#ffffff",
    text_on_accent="#000000",
    accent_hover="#6ff3ff",
    accent_pressed="#ffffff",
    accent_disabled="#3ff23f",
    subtle_fill="#000000",
    subtle_fill_hover="#1a1a1a",
    subtle_fill_pressed="#333333",
    card_background="#000000",
    card_border="#ffffff",
    flyout_background="#000000",
    flyout_border="#ffffff",
    input_background="#000000",
    input_background_hover="#111111",
    input_background_focused="#000000",
    input_bottom_border="#ffffff",
    success_background="#003300",
    warning_background="#333300",
    error_background="#330000",
    info_background="#002233",
    shadow_subtle="#000000",
    hero_background="#001a26",
    hero_accent="#1aebff",
    code_background="#000000",
    code_keyword="#1aebff",
    code_string="#ffff00",
    code_comment="#3ff23f",
    code_number="#ff99ff",
    code_builtin="#ffffff",
)
