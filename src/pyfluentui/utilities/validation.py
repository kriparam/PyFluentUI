"""Validation and coercion helpers for dependency properties."""

from __future__ import annotations

import math
from typing import Any


def validate_non_negative(value: float) -> bool:
    """Return True if value is a finite or infinite non-negative number."""
    return isinstance(value, (int, float)) and not math.isnan(value) and value >= 0.0


def validate_positive(value: float) -> bool:
    """Return True if value is strictly greater than 0."""
    return isinstance(value, (int, float)) and not math.isnan(value) and value > 0.0


def coerce_opacity(value: Any) -> float:
    """Coerce and clamp opacity into [0.0, 1.0]."""
    v = float(value)
    if math.isnan(v):
        return 1.0
    return max(0.0, min(1.0, v))


def coerce_optional_float(value: Any) -> float | None:
    """Coerce None/NaN to None, otherwise non-negative float."""
    if value is None:
        return None
    v = float(value)
    if math.isnan(v):
        return None
    if v < 0.0:
        raise ValueError(f"Dimension cannot be negative: {v}")
    return v


def coerce_float(value: Any) -> float:
    """Coerce any numeric value or numeric string to float."""
    return float(value)


def coerce_int(value: Any) -> int:
    """Coerce value to int."""
    return int(value)


def coerce_bool(value: Any) -> bool:
    """Coerce booleans and common string representations to bool."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        norm = value.strip().lower()
        if norm in {"true", "1", "yes", "on"}:
            return True
        if norm in {"false", "0", "no", "off"}:
            return False
    return bool(value)
