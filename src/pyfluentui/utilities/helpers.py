"""Utility functions for naming conversion, color blending, and callback dispatch."""

from __future__ import annotations

import inspect
import re
from typing import Any, Callable

_CAMEL_1 = re.compile(r"(.)([A-Z][a-z]+)")
_CAMEL_2 = re.compile(r"([a-z0-9])([A-Z])")


def to_snake_case(name: str) -> str:
    """Convert PascalCase or camelCase identifiers to snake_case."""
    s1 = _CAMEL_1.sub(r"\1_\2", name)
    return _CAMEL_2.sub(r"\1_\2", s1).lower()


def to_pascal_case(name: str) -> str:
    """Convert snake_case identifiers to PascalCase."""
    return "".join(part.capitalize() for part in name.split("_") if part)


def parse_hex_color(color: str) -> tuple[int, int, int, float]:
    """Parse #RGB, #RRGGBB, or #AARRGGBB into (r, g, b, alpha_0_to_1)."""
    c = color.strip()
    if not c.startswith("#"):
        raise ValueError(f"Unsupported color format (expected hex): {color!r}")
    hex_part = c[1:]
    if len(hex_part) == 3:
        r, g, b = (int(ch * 2, 16) for ch in hex_part)
        return r, g, b, 1.0
    if len(hex_part) == 6:
        r = int(hex_part[0:2], 16)
        g = int(hex_part[2:4], 16)
        b = int(hex_part[4:6], 16)
        return r, g, b, 1.0
    if len(hex_part) == 8:
        a = int(hex_part[0:2], 16) / 255.0
        r = int(hex_part[2:4], 16)
        g = int(hex_part[4:6], 16)
        b = int(hex_part[6:8], 16)
        return r, g, b, a
    raise ValueError(f"Invalid hex color length: {color!r}")


def format_hex_color(r: int, g: int, b: int) -> str:
    """Format RGB integers [0..255] into #RRGGBB."""
    r = max(0, min(255, int(round(r))))
    g = max(0, min(255, int(round(g))))
    b = max(0, min(255, int(round(b))))
    return f"#{r:02x}{g:02x}{b:02x}"


def blend_colors(fg: str, bg: str, alpha: float | None = None) -> str:
    """Alpha-composite foreground hex color over opaque background hex color."""
    if not fg or fg.lower() == "transparent":
        return bg
    try:
        fr, fg_c, fb, fa = parse_hex_color(fg)
        br, bg_c, bb, _ = parse_hex_color(bg)
    except ValueError:
        return fg
    effective_alpha = fa if alpha is None else max(0.0, min(1.0, fa * alpha))
    r = fr * effective_alpha + br * (1.0 - effective_alpha)
    g = fg_c * effective_alpha + bg_c * (1.0 - effective_alpha)
    b = fb * effective_alpha + bb * (1.0 - effective_alpha)
    return format_hex_color(int(round(r)), int(round(g)), int(round(b)))


def adjust_luminance(color: str, factor: float) -> str:
    """Lighten (factor > 0) or darken (factor < 0) a hex color."""
    try:
        r, g, b, _ = parse_hex_color(color)
    except ValueError:
        return color
    if factor >= 0:
        r = int(r + (255 - r) * min(1.0, factor))
        g = int(g + (255 - g) * min(1.0, factor))
        b = int(b + (255 - b) * min(1.0, factor))
    else:
        scale = max(0.0, 1.0 + factor)
        r = int(r * scale)
        g = int(g * scale)
        b = int(b * scale)
    return format_hex_color(r, g, b)


def invoke_callback(handler: Callable[..., Any], sender: Any, args: Any) -> Any:
    """Invoke a callback supporting 0-arg (), 1-arg (args), or 2-arg (sender, args) signatures."""
    try:
        sig = inspect.signature(handler)
    except (ValueError, TypeError):
        return handler(sender, args)

    positional = [
        p
        for p in sig.parameters.values()
        if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    has_varargs = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in sig.parameters.values())

    if has_varargs or len(positional) >= 2:
        return handler(sender, args)
    if len(positional) == 1:
        return handler(args)
    return handler()
