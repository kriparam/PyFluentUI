"""Fluent RadioButton control with mutually exclusive GroupName coordination."""

from __future__ import annotations

from typing import Any, ClassVar
from weakref import WeakSet

from pyfluentui.controls._helpers import (
    execute_bound_command,
    measure_text_with_backend,
    resolve_parent_background,
    sync_command_can_execute,
    update_command_subscription,
)
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.rendering.control_renderers import RadioButtonRenderer
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.utilities.geometry import Size, Thickness
from pyfluentui.utilities.validation import coerce_bool


class RadioButton(Control):
    """WinUI 3 RadioButton with dedicated circular indicator and group exclusivity."""

    _RENDERER = RadioButtonRenderer()
    _all_instances: ClassVar[WeakSet[RadioButton]] = WeakSet()

    content_property = DependencyProperty.register(
        "content", Any, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    group_name_property = DependencyProperty.register(
        "group_name",
        str,
        object,
        PropertyMetadata(
            default_value="",
            property_changed_callback=lambda o, _a: o._on_group_changed(),
        ),
    )
    is_checked_property = DependencyProperty.register(
        "is_checked",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_checked_changed(a.new_value),
            affects_render=True,
        ),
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
    group_name: str = group_name_property  # type: ignore[assignment]
    is_checked: bool = is_checked_property  # type: ignore[assignment]
    command: Any = command_property  # type: ignore[assignment]
    command_parameter: Any = command_parameter_property  # type: ignore[assignment]

    checked: Event[RoutedEventArgs] = Event()
    unchecked: Event[RoutedEventArgs] = Event()
    click: Event[RoutedEventArgs] = Event()

    def __init__(
        self,
        content: Any = "",
        group_name: str = "",
        is_checked: bool = False,
        **kwargs: Any,
    ) -> None:
        if "padding" not in kwargs:
            kwargs["padding"] = Thickness(3.0, 4.0, 4.0, 4.0)
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        RadioButton._all_instances.add(self)
        super().__init__(content=content, group_name=group_name, is_checked=is_checked, **kwargs)

    def set_parent(self, parent: FrameworkElement | None) -> None:
        super().set_parent(parent)
        if self.is_checked and parent is not None:
            self._uncheck_siblings()

    def _on_group_changed(self) -> None:
        if self.is_checked:
            self._uncheck_siblings()

    def _same_group(self, other: RadioButton) -> bool:
        if self.group_name:
            return other.group_name == self.group_name
        return (
            other.parent is not None
            and other.parent is self.parent
            and not other.group_name
        )

    def _group_peers(self) -> list[RadioButton]:
        peers = [rb for rb in list(RadioButton._all_instances) if rb is self or self._same_group(rb)]
        return peers

    def _on_checked_changed(self, new_val: bool) -> None:
        args = RoutedEventArgs(source=self, original_source=self)
        if new_val:
            self._uncheck_siblings()
            self.checked(args)
        else:
            self.unchecked(args)

    def _uncheck_siblings(self) -> None:
        for rb in list(RadioButton._all_instances):
            if rb is self or not rb.is_checked:
                continue
            if self._same_group(rb):
                rb.is_checked = False

    def select(self) -> None:
        if not self.is_enabled:
            return
        if not self.is_checked:
            self.is_checked = True
            execute_bound_command(self)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self.click(RoutedEventArgs(source=self, original_source=self))
            self.select()

    def _move_group_selection(self, step: int) -> bool:
        enabled_peers = [rb for rb in self._group_peers() if rb.is_enabled]
        if len(enabled_peers) <= 1 or self not in enabled_peers:
            return False
        idx = enabled_peers.index(self)
        target = enabled_peers[(idx + step) % len(enabled_peers)]
        target.select()
        target.focus(reason="keyboard")
        return True

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if args.handled or not self.is_enabled:
            return
        if args.key in {"space", "Return", "KP_Enter"}:
            args.handled = True
            self.click(RoutedEventArgs(source=self, original_source=self))
            self.select()
        elif args.key in {"Down", "Right"}:
            if self._move_group_selection(1):
                args.handled = True
        elif args.key in {"Up", "Left"}:
            if self._move_group_selection(-1):
                args.handled = True

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("radio_button")
        text = "" if self.content is None else str(self.content)
        pad = self.padding
        circle = geom.indicator_size
        if not text:
            return Size(max(geom.min_width, circle + pad.horizontal), max(geom.default_height, circle + pad.vertical))
        ts = measure_text_with_backend(self, text, self.font_family, self.font_size, self.font_weight)
        return Size(
            circle + geom.icon_spacing + ts.width + pad.horizontal + 2.0,
            max(geom.default_height, max(circle, ts.height) + pad.vertical),
        )

    def render_control(self, backend: Any, host: Any) -> None:
        parent_bg = resolve_parent_background(self)
        self._RENDERER.render(self, backend, host, parent_bg)


for _attr_val in RadioButton.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = RadioButton
        DependencyProperty._registry[(RadioButton, _attr_val.name)] = _attr_val
