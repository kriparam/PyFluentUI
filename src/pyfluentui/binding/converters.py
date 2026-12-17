"""Value converter interfaces and common WinUI-inspired converters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pyfluentui.utilities.geometry import Visibility


class IValueConverter(ABC):
    """Converts values between binding source and target."""

    @abstractmethod
    def convert(self, value: Any, target_type: Any = None, parameter: Any = None) -> Any:
        """Convert source value to target value."""

    def convert_back(self, value: Any, target_type: Any = None, parameter: Any = None) -> Any:
        """Convert target value back to source value (for TwoWay binding)."""
        return value


class BoolToVisibilityConverter(IValueConverter):
    """Converts bool to Visibility.VISIBLE or Visibility.COLLAPSED."""

    def __init__(self, invert: bool = False) -> None:
        self.invert = invert

    def convert(self, value: Any, target_type: Any = None, parameter: Any = None) -> Visibility:
        flag = bool(value)
        if self.invert:
            flag = not flag
        return Visibility.VISIBLE if flag else Visibility.COLLAPSED

    def convert_back(self, value: Any, target_type: Any = None, parameter: Any = None) -> bool:
        vis = Visibility.coerce(value)
        flag = vis == Visibility.VISIBLE
        return (not flag) if self.invert else flag


class InverseBoolConverter(IValueConverter):
    """Inverts boolean values."""

    def convert(self, value: Any, target_type: Any = None, parameter: Any = None) -> bool:
        return not bool(value)

    def convert_back(self, value: Any, target_type: Any = None, parameter: Any = None) -> bool:
        return not bool(value)


class StringFormatConverter(IValueConverter):
    """Formats a value using a Python format string."""

    def __init__(self, fmt: str = "{}") -> None:
        self.fmt = fmt

    def convert(self, value: Any, target_type: Any = None, parameter: Any = None) -> str:
        pattern = str(parameter) if parameter else self.fmt
        return pattern.format(value)


class NullToVisibilityConverter(IValueConverter):
    """Converts None/empty values to COLLAPSED and non-null values to VISIBLE."""

    def convert(self, value: Any, target_type: Any = None, parameter: Any = None) -> Visibility:
        return Visibility.COLLAPSED if value is None or value == "" else Visibility.VISIBLE
