"""Fluent Design surface materials and layered backdrop abstractions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from pyfluentui.styling.colors import ColorPalette
from pyfluentui.utilities.helpers import blend_colors


class MaterialKind(str, Enum):
    """Named Fluent surface materials."""

    SOLID = "solid"
    SUBTLE = "subtle"
    ELEVATED = "elevated"
    ACRYLIC = "acrylic"
    MICA = "mica"
    CARD = "card"
    DIALOG = "dialog"


@dataclass(frozen=True, slots=True)
class SurfaceMaterial:
    """Resolved visual attributes for a Fluent surface material."""

    kind: MaterialKind
    fill: str
    border: str
    shadow_color: str | None = None
    elevation_depth: int = 0
    is_simulated: bool = False
    note: str = ""


def resolve_material(kind: MaterialKind | str, palette: ColorPalette) -> SurfaceMaterial:
    """Resolve a Fluent SurfaceMaterial from the active ColorPalette."""
    k = kind if isinstance(kind, MaterialKind) else MaterialKind(str(kind).lower())
    if k == MaterialKind.SOLID:
        return SurfaceMaterial(k, palette.surface, palette.border)
    if k == MaterialKind.SUBTLE:
        return SurfaceMaterial(k, palette.layer, palette.border_subtle)
    if k == MaterialKind.ELEVATED:
        return SurfaceMaterial(k, palette.surface_elevated, palette.border, palette.shadow_subtle, elevation_depth=2)
    if k == MaterialKind.CARD:
        return SurfaceMaterial(k, palette.card_background, palette.card_border, palette.shadow_subtle, elevation_depth=1)
    if k == MaterialKind.DIALOG:
        return SurfaceMaterial(k, palette.flyout_background, palette.flyout_border, palette.shadow_subtle, elevation_depth=3)
    if k == MaterialKind.ACRYLIC:
        tinted = blend_colors(palette.surface, palette.background, 0.85)
        return SurfaceMaterial(
            k, tinted, palette.border_subtle, palette.shadow_subtle, elevation_depth=1,
            is_simulated=True, note="Tkinter lacks per-pixel Gaussian blur; simulated via tinted layer blend.",
        )
    # MaterialKind.MICA
    tinted = blend_colors(palette.accent, palette.background, 0.06)
    return SurfaceMaterial(
        k, tinted, palette.border_subtle, None, elevation_depth=0,
        is_simulated=True, note="Uses DWM Mica on Windows 11 when supported; calibrated accent-tinted layer elsewhere.",
    )
