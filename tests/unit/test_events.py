"""Unit tests for Event, RoutedEvent bubbling, and ICommand/DelegateCommand."""

from __future__ import annotations

from pyfluentui.core import Control, FrameworkElement
from pyfluentui.events import (
    DelegateCommand,
    Event,
    EventArgs,
    RoutedEvent,
    RoutedEventArgs,
    RoutingStrategy,
    add_routed_handler,
)
from pyfluentui.events.input_events import PointerEventArgs


def test_event_subscribe_unsubscribe_and_arity() -> None:
    class Emitter:
        clicked: Event[EventArgs] = Event()

    e = Emitter()
    log: list[str] = []

    def zero_arg() -> None:
        log.append("zero")

    def one_arg(args: EventArgs) -> None:
        log.append(f"one:{type(args).__name__}")

    def two_arg(sender: object, args: EventArgs) -> None:
        log.append(f"two:{sender is e}")

    e.clicked += zero_arg
    e.clicked += one_arg
    e.clicked += two_arg
    assert e.clicked.handler_count == 3

    e.clicked(EventArgs())
    assert log == ["zero", "one:EventArgs", "two:True"]

    log.clear()
    e.clicked -= one_arg
    assert e.clicked.handler_count == 2
    e.clicked(EventArgs())
    assert log == ["zero", "two:True"]


def test_routed_event_bubbling_and_handled() -> None:
    parent = Control(name="parent")
    child = Control(name="child")
    child.set_parent(parent)

    visited: list[str] = []
    handled_too_visited: list[str] = []

    def on_child(_s: object, args: PointerEventArgs) -> None:
        visited.append("child")
        args.handled = True

    def on_parent(_s: object, _args: PointerEventArgs) -> None:
        visited.append("parent")

    def on_parent_any(_s: object, _args: PointerEventArgs) -> None:
        handled_too_visited.append("parent_any")

    child.pointer_pressed += on_child
    parent.pointer_pressed += on_parent
    add_routed_handler(parent, "pointer_pressed", on_parent_any, handled_events_too=True)

    child._handle_pointer_press(PointerEventArgs())
    assert visited == ["child"]
    assert handled_too_visited == ["parent_any"]


def test_delegate_command() -> None:
    enabled = True
    executed: list[object] = []

    cmd = DelegateCommand(
        execute_fn=lambda p: executed.append(p),
        can_execute_fn=lambda _p: enabled,
    )
    assert cmd.can_execute("x") is True
    cmd.execute("x")
    assert executed == ["x"]

    enabled = False
    cmd.raise_can_execute_changed()
    cmd.execute("y")
    assert executed == ["x"]
