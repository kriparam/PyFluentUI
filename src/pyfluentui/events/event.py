"""Event descriptor and subscription slot supporting += and -= operators."""

from __future__ import annotations

from typing import Any, Callable, Generic, TypeVar

from pyfluentui.events.event_args import EventArgs
from pyfluentui.utilities.helpers import invoke_callback

TArgs = TypeVar("TArgs", bound=EventArgs)


class EventSlot(Generic[TArgs]):
    """Per-instance event handler container supporting +=, -=, and invocation."""

    def __init__(self, sender: Any, name: str) -> None:
        self._sender = sender
        self._name = name
        self._handlers: list[tuple[Callable[..., Any], bool]] = []

    @property
    def name(self) -> str:
        return self._name

    @property
    def handler_count(self) -> int:
        return len(self._handlers)

    def add(self, handler: Callable[..., Any], handled_events_too: bool = False) -> EventSlot[TArgs]:
        """Subscribe a handler if not already registered."""
        if not callable(handler):
            raise TypeError(f"Event handler must be callable, got {type(handler).__name__}")
        if not any(h == handler for h, _ in self._handlers):
            self._handlers.append((handler, handled_events_too))
        return self

    def remove(self, handler: Callable[..., Any]) -> EventSlot[TArgs]:
        """Unsubscribe a handler if registered."""
        self._handlers = [(h, het) for h, het in self._handlers if h != handler]
        return self

    def clear(self) -> None:
        """Remove all registered handlers."""
        self._handlers.clear()

    def __iadd__(self, handler: Callable[..., Any]) -> EventSlot[TArgs]:
        return self.add(handler)

    def __isub__(self, handler: Callable[..., Any]) -> EventSlot[TArgs]:
        return self.remove(handler)

    def __call__(self, args: TArgs | None = None, sender: Any = None) -> TArgs:
        """Invoke all subscribed handlers in registration order."""
        actual_sender = self._sender if sender is None else sender
        actual_args: Any = EventArgs() if args is None else args
        for handler, handled_events_too in list(self._handlers):
            if getattr(actual_args, "handled", False) and not handled_events_too:
                continue
            invoke_callback(handler, actual_sender, actual_args)
        return actual_args


class Event(Generic[TArgs]):
    """Descriptor exposing a per-instance EventSlot on UI classes."""

    def __init__(self, name: str = "") -> None:
        self._name = name
        self._slot_attr = ""

    def __set_name__(self, owner: type[Any], name: str) -> None:
        self._name = name
        self._slot_attr = f"__event_slot_{name}"

    def __get__(self, instance: Any, owner: type[Any] | None = None) -> Any:
        if instance is None:
            return self
        slot = instance.__dict__.get(self._slot_attr)
        if slot is None:
            slot = EventSlot(instance, self._name)
            instance.__dict__[self._slot_attr] = slot
        return slot

    def __set__(self, instance: Any, value: Any) -> None:
        # Allow `obj.click += handler` which rebinds `obj.click = slot.__iadd__(handler)`.
        slot = self.__get__(instance, type(instance))
        if value is slot:
            return
        if callable(value):
            slot.clear()
            slot.add(value)
            return
        raise TypeError(
            f"Cannot assign {type(value).__name__!r} directly to event '{self._name}'. "
            "Use '+=' or '-=' instead."
        )
