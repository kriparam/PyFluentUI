"""Property change notification protocol and helpers."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pyfluentui.events.event import Event
from pyfluentui.events.event_args import PropertyChangedEventArgs


@runtime_checkable
class INotifyPropertyChanged(Protocol):
    """Protocol for objects that notify listeners when properties change."""

    property_changed: Event[PropertyChangedEventArgs]
