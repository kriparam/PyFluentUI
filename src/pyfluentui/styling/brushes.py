"""Brush abstractions for Fluent Design fills and strokes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.utilities.helpers import blend_colors


class Brush:
    """Base brush class."""

    def primary_color(self) -> str:
        return "#000000"


@dataclass(frozen=True, slots=True)
class SolidColorBrush(Brush):
    """Solid color fill brush with optional opacity."""

    color: str
    opacity: float = 1.0

    def primary_color(self) -> str:
        return self.color

    def resolve(self, backdrop: str = "#ffffff") -> str:
        if self.opacity >= 1.0:
            return self.color
        return blend_colors(self.color, backdrop, self.opacity)


@dataclass(frozen=True, slots=True)
class LinearGradientBrush(Brush):
    """Linear gradient brush represented by ordered color stops."""

    stops: tuple[tuple[float, str], ...]
    angle: float = 90.0

    def primary_color(self) -> str:
        return self.stops[0][1] if self.stops else "#000000"


@dataclass(frozen=True, slots=True)
class AcrylicBrush(Brush):
    """Acrylic-inspired tinted surface brush (approximated over backdrop on Tkinter)."""

    tint_color: str
    tint_opacity: float = 0.82
    fallback_color: str = "#f3f3f3"

    def primary_color(self) -> str:
        return blend_colors(self.tint_color, self.fallback_color, self.tint_opacity)


def coerce_brush(value: Any) -> Brush | None:
    """Coerce str hex color or Brush into a Brush instance (or None)."""
    if value is None or isinstance(value, Brush):
        return value
    if isinstance(value, str):
        return SolidColorBrush(value)
    raise ValueError(f"Cannot coerce {value!r} to Brush")


def resolve_brush_color(value: Brush | str | None, fallback: str = "#000000", backdrop: str = "#ffffff") -> str:
    """Resolve a Brush or hex string into a concrete hex color string."""
    if value is None:
        return fallback
    if isinstance(value, str):
        return fallback if value == "" else value
    if isinstance(value, SolidColorBrush):
        return value.resolve(backdrop)
    return value.primary_color()
