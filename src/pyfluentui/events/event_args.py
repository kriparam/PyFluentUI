"""Event argument classes for PyFluentUI."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class EventArgs:
    """Base class for all event arguments."""

    @classmethod
    def empty(cls) -> EventArgs:
        return cls()


@dataclass(slots=True)
class RoutedEventArgs(EventArgs):
    """Event arguments supporting routed bubbling and handled tracking."""

    source: Any = None
    original_source: Any = None
    handled: bool = False


@dataclass(slots=True)
class CancelEventArgs(EventArgs):
    """Event arguments that allow cancelling an operation."""

    cancel: bool = False


@dataclass(slots=True)
class DependencyPropertyChangedEventArgs(EventArgs):
    """Arguments passed when a DependencyProperty changes."""

    property_name: str = ""
    old_value: Any = None
    new_value: Any = None


@dataclass(slots=True)
class PropertyChangedEventArgs(EventArgs):
    """INotifyPropertyChanged-style event arguments."""

    property_name: str = ""


@dataclass(slots=True)
class CollectionChangedEventArgs(EventArgs):
    """Arguments describing changes to an ObservableCollection."""

    action: str = "reset"  # add, remove, replace, move, reset
    new_items: list[Any] = field(default_factory=list)
    old_items: list[Any] = field(default_factory=list)
    new_index: int = -1
    old_index: int = -1


@dataclass(slots=True)
class SelectionChangedEventArgs(RoutedEventArgs):
    """Arguments passed when a selection control changes its selected item(s)."""

    added_items: list[Any] = field(default_factory=list)
    removed_items: list[Any] = field(default_factory=list)
    old_index: int = -1
    new_index: int = -1


@dataclass(slots=True)
class TextChangedEventArgs(RoutedEventArgs):
    """Arguments passed when text changes in a text input control."""

    old_text: str = ""
    new_text: str = ""


@dataclass(slots=True)
class ValueChangedEventArgs(RoutedEventArgs):
    """Arguments passed when a numeric/range control value changes."""

    old_value: float = 0.0
    new_value: float = 0.0
