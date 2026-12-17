"""ObservableObject base class implementing property-changed notifications."""

from __future__ import annotations

from typing import Any

from pyfluentui.events.event import Event
from pyfluentui.events.event_args import PropertyChangedEventArgs


class ObservableObject:
    """Base class for bindable models and ViewModels supporting notify_property_changed."""

    property_changed: Event[PropertyChangedEventArgs] = Event()

    def notify_property_changed(self, property_name: str) -> None:
        """Emit PropertyChangedEventArgs for property_name."""
        self.property_changed(PropertyChangedEventArgs(property_name=property_name))

    def set_property(self, private_attr: str, value: Any, property_name: str | None = None) -> bool:
        """Update backing field and emit notification if value changed."""
        old = getattr(self, private_attr, None)
        if old == value and type(old) is type(value):
            return False
        setattr(self, private_attr, value)
        pub_name = property_name or private_attr.lstrip("_")
        self.notify_property_changed(pub_name)
        return True
