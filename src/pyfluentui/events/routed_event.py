"""Routed event definition and tree bubbling dispatcher."""

from __future__ import annotations

from enum import Enum
from typing import Any, Callable

from pyfluentui.events.event_args import RoutedEventArgs


class RoutingStrategy(str, Enum):
    """Event propagation direction across the visual/logical tree."""

    DIRECT = "direct"
    BUBBLE = "bubble"


class RoutedEvent:
    """Identifies a routed event that can bubble up the element tree."""

    def __init__(
        self,
        name: str,
        routing_strategy: RoutingStrategy = RoutingStrategy.BUBBLE,
        args_type: type[RoutedEventArgs] = RoutedEventArgs,
    ) -> None:
        self.name = name
        self.routing_strategy = routing_strategy
        self.args_type = args_type

    def raise_event(self, source: Any, args: RoutedEventArgs | None = None) -> RoutedEventArgs:
        """Dispatch the routed event starting at source and bubbling to ancestors."""
        event_args = args if args is not None else self.args_type()
        if event_args.original_source is None:
            event_args.original_source = source
        event_args.source = source

        current = source
        visited: set[int] = set()
        while current is not None and id(current) not in visited:
            visited.add(id(current))
            slot = getattr(current, self.name, None)
            if slot is not None and callable(slot):
                slot(event_args, sender=current)
            if self.routing_strategy == RoutingStrategy.DIRECT:
                break
            current = getattr(current, "parent", None)
        return event_args


def add_routed_handler(element: Any, event_name: str, handler: Callable[..., Any], handled_events_too: bool = False) -> None:
    """Attach a routed event handler with optional handled_events_too support."""
    slot = getattr(element, event_name)
    slot.add(handler, handled_events_too=handled_events_too)
