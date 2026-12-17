"""UIElement base class adding hit testing, focus, cursor, tooltip, transform, and input events."""

from __future__ import annotations

from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.input_events import FocusEventArgs, KeyEventArgs, PointerEventArgs
from pyfluentui.events.routed_event import RoutedEvent, RoutingStrategy
from pyfluentui.utilities.geometry import Rect, Transform
from pyfluentui.utilities.validation import coerce_bool


def _coerce_clip(value: Any) -> Rect | None:
    if value is None or isinstance(value, Rect):
        return value
    if isinstance(value, (tuple, list)) and len(value) == 4:
        return Rect(*(float(x) for x in value))
    raise ValueError(f"Cannot coerce {value!r} to Rect")


class UIElement(FrameworkElement):
    """Base class for interactive elements supporting pointer, keyboard, and focus routing."""

    is_hit_test_visible_property = DependencyProperty.register(
        "is_hit_test_visible",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    focusable_property = DependencyProperty.register(
        "focusable",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    is_focused_property = DependencyProperty.register(
        "is_focused",
        bool,
        object,
        PropertyMetadata(default_value=False, read_only=True, affects_render=True),
    )
    cursor_property = DependencyProperty.register(
        "cursor",
        str,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, _a: o._sync_cursor(),
            affects_render=True,
        ),
    )
    tool_tip_property = DependencyProperty.register(
        "tool_tip",
        Any,
        object,
        PropertyMetadata(default_value=None, affects_render=False),
    )
    render_transform_property = DependencyProperty.register(
        "render_transform",
        Transform,
        object,
        PropertyMetadata(default_value=None, affects_arrange=True, affects_render=True),
    )
    clip_property = DependencyProperty.register(
        "clip",
        Rect,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: _coerce_clip(v),
            affects_render=True,
        ),
    )

    is_hit_test_visible: bool = is_hit_test_visible_property  # type: ignore[assignment]
    focusable: bool = focusable_property  # type: ignore[assignment]
    is_focused: bool = is_focused_property  # type: ignore[assignment]
    cursor: str | None = cursor_property  # type: ignore[assignment]
    tool_tip: Any = tool_tip_property  # type: ignore[assignment]
    render_transform: Transform | None = render_transform_property  # type: ignore[assignment]
    clip: Rect | None = clip_property  # type: ignore[assignment]

    # Routed event definitions
    pointer_entered_event = RoutedEvent("pointer_entered", RoutingStrategy.DIRECT, PointerEventArgs)
    pointer_exited_event = RoutedEvent("pointer_exited", RoutingStrategy.DIRECT, PointerEventArgs)
    pointer_pressed_event = RoutedEvent("pointer_pressed", RoutingStrategy.BUBBLE, PointerEventArgs)
    pointer_released_event = RoutedEvent("pointer_released", RoutingStrategy.BUBBLE, PointerEventArgs)
    key_down_event = RoutedEvent("key_down", RoutingStrategy.BUBBLE, KeyEventArgs)
    key_up_event = RoutedEvent("key_up", RoutingStrategy.BUBBLE, KeyEventArgs)
    got_focus_event = RoutedEvent("got_focus", RoutingStrategy.BUBBLE, FocusEventArgs)
    lost_focus_event = RoutedEvent("lost_focus", RoutingStrategy.BUBBLE, FocusEventArgs)

    pointer_entered: Event[PointerEventArgs] = Event()
    pointer_exited: Event[PointerEventArgs] = Event()
    pointer_pressed: Event[PointerEventArgs] = Event()
    pointer_released: Event[PointerEventArgs] = Event()
    key_down: Event[KeyEventArgs] = Event()
    key_up: Event[KeyEventArgs] = Event()
    got_focus: Event[FocusEventArgs] = Event()
    lost_focus: Event[FocusEventArgs] = Event()

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._is_pointer_over: bool = False
        self._is_pressed: bool = False

    def _sync_cursor(self) -> None:
        if self._backend is not None and self._host is not None:
            self._backend.set_cursor(self._host, self.cursor)

    def _attach_tree(self, backend: Any, window: Any) -> None:
        super()._attach_tree(backend, window)
        if self.cursor:
            self._sync_cursor()

    def focus(self, reason: str = "programmatic") -> bool:
        """Attempt to give keyboard focus to this element."""
        if not self.focusable or not self.is_enabled:
            return False
        if self._window is not None and hasattr(self._window, "_set_focused_element"):
            return self._window._set_focused_element(self, reason=reason)
        self._set_focus_state(True, reason=reason)
        return True

    def _set_focus_state(self, focused: bool, reason: str = "programmatic") -> None:
        if self.is_focused == focused:
            return
        self._set_readonly_value(UIElement.is_focused_property, focused)
        if focused and reason != "native":
            if self._backend is not None and self._host is not None:
                self._backend.focus_widget(self._host)
        if focused:
            self.got_focus_event.raise_event(self, FocusEventArgs(reason=reason))
        else:
            self.lost_focus_event.raise_event(self, FocusEventArgs(reason=reason))
        self.invalidate_visual()

    def _handle_pointer_enter(self, args: PointerEventArgs | None = None) -> None:
        if not self.is_hit_test_visible:
            return
        self._is_pointer_over = True
        self.pointer_entered_event.raise_event(self, args or PointerEventArgs())
        self.invalidate_visual()

    def _handle_pointer_exit(self, args: PointerEventArgs | None = None) -> None:
        self._is_pointer_over = False
        self._is_pressed = False
        self.pointer_exited_event.raise_event(self, args or PointerEventArgs())
        self.invalidate_visual()

    def _handle_pointer_press(self, args: PointerEventArgs | None = None) -> None:
        if not self.is_hit_test_visible or not self.is_enabled:
            return
        self._is_pressed = True
        if self.focusable:
            self.focus(reason="pointer")
        self.pointer_pressed_event.raise_event(self, args or PointerEventArgs())
        self.invalidate_visual()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        if not self.is_hit_test_visible:
            return
        self._is_pressed = False
        self.pointer_released_event.raise_event(self, args or PointerEventArgs())
        self.invalidate_visual()

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        if not self.is_enabled:
            return
        self.key_down_event.raise_event(self, args)

    def _handle_key_up(self, args: KeyEventArgs) -> None:
        if not self.is_enabled:
            return
        self.key_up_event.raise_event(self, args)


for _attr_val in UIElement.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = UIElement
        DependencyProperty._registry[(UIElement, _attr_val.name)] = _attr_val
