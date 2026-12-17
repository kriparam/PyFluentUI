"""Pointer, keyboard, and focus input event arguments."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.utilities.geometry import Point


class PointerButton(str, Enum):
    """Mouse/pointer buttons."""

    NONE = "none"
    LEFT = "left"
    MIDDLE = "middle"
    RIGHT = "right"


@dataclass(slots=True)
class PointerEventArgs(RoutedEventArgs):
    """Arguments for pointer enter/exit/press/release/move events."""

    position: Point = Point(0.0, 0.0)
    button: PointerButton = PointerButton.NONE
    click_count: int = 1
    shift_pressed: bool = False
    ctrl_pressed: bool = False
    alt_pressed: bool = False


@dataclass(slots=True)
class KeyEventArgs(RoutedEventArgs):
    """Arguments for KeyDown and KeyUp events."""

    key: str = ""
    key_code: int = 0
    char: str = ""
    shift_pressed: bool = False
    ctrl_pressed: bool = False
    alt_pressed: bool = False


@dataclass(slots=True)
class FocusEventArgs(RoutedEventArgs):
    """Arguments for GotFocus and LostFocus events."""

    reason: str = "programmatic"  # pointer, keyboard, programmatic
