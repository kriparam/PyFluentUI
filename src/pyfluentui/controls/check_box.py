"""Fluent CheckBox control supporting two-state and three-state selection."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import (
    execute_bound_command,
    measure_text_with_backend,
    resolve_parent_background,
    sync_command_can_execute,
    update_command_subscription,
)
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.rendering.control_renderers import CheckBoxRenderer
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.utilities.geometry import Size, Thickness
from pyfluentui.utilities.validation import coerce_bool


def _coerce_three_state(value: Any) -> bool | None:
    if value is None:
        return None
    if isinstance(value, str) and value.strip().lower() in {"none", "indeterminate", "null"}:
        return None
    return coerce_bool(value)


class CheckBox(Control):
    """WinUI 3 CheckBox control with checked, unchecked, and indeterminate states."""

    _RENDERER = CheckBoxRenderer()

    content_property = DependencyProperty.register(
        "content", Any, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    is_checked_property = DependencyProperty.register(
        "is_checked",
        Any,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: _coerce_three_state(v),
            property_changed_callback=lambda o, a: o._on_checked_changed(a.new_value),
            affects_render=True,
        ),
    )
    is_three_state_property = DependencyProperty.register(
        "is_three_state",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    command_property = DependencyProperty.register(
        "command",
        Any,
        object,
        PropertyMetadata(default_value=None, property_changed_callback=lambda o, a: update_command_subscription(o, a.old_value, a.new_value)),
    )
    command_parameter_property = DependencyProperty.register(
        "command_parameter",
        Any,
        object,
        PropertyMetadata(default_value=None, property_changed_callback=lambda o, _a: sync_command_can_execute(o)),
    )

    content: Any = content_property  # type: ignore[assignment]
    is_checked: bool | None = is_checked_property  # type: ignore[assignment]
    is_three_state: bool = is_three_state_property  # type: ignore[assignment]
    command: Any = command_property  # type: ignore[assignment]
    command_parameter: Any = command_parameter_property  # type: ignore[assignment]

    checked: Event[RoutedEventArgs] = Event()
    unchecked: Event[RoutedEventArgs] = Event()
    indeterminate: Event[RoutedEventArgs] = Event()
    click: Event[RoutedEventArgs] = Event()

    def __init__(self, content: Any = "", is_checked: bool | None = False, **kwargs: Any) -> None:
        if "padding" not in kwargs:
            kwargs["padding"] = Thickness(3.0, 4.0, 4.0, 4.0)
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        super().__init__(content=content, is_checked=is_checked, **kwargs)

    def _on_checked_changed(self, new_val: Any) -> None:
        args = RoutedEventArgs(source=self, original_source=self)
        if new_val is True:
            self.checked(args)
        elif new_val is None:
            self.indeterminate(args)
        else:
            self.unchecked(args)

    def toggle(self) -> None:
        if not self.is_enabled:
            return
        if self.is_three_state:
            if self.is_checked is False:
                self.is_checked = True
            elif self.is_checked is True:
                self.is_checked = None
            else:
                self.is_checked = False
        else:
            self.is_checked = not bool(self.is_checked)
        self.click(RoutedEventArgs(source=self, original_source=self))
        execute_bound_command(self)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self.toggle()

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not args.handled and self.is_enabled and args.key in {"space", "Return", "KP_Enter"}:
            args.handled = True
            self.toggle()

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("check_box")
        text = "" if self.content is None else str(self.content)
        pad = self.padding
        box_size = geom.indicator_size
        if not text:
            return Size(max(geom.min_width, box_size + pad.horizontal), max(geom.default_height, box_size + pad.vertical))
        ts = measure_text_with_backend(self, text, self.font_family, self.font_size, self.font_weight)
        return Size(
            box_size + geom.icon_spacing + ts.width + pad.horizontal + 2.0,
            max(geom.default_height, max(box_size, ts.height) + pad.vertical),
        )

    def render_control(self, backend: Any, host: Any) -> None:
        parent_bg = resolve_parent_background(self)
        self._RENDERER.render(self, backend, host, parent_bg)


for _attr_val in CheckBox.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = CheckBox
        DependencyProperty._registry[(CheckBox, _attr_val.name)] = _attr_val
