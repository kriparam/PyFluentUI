"""Fluent RepeatButton control that fires repeated Click events while held."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import ButtonBase
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.utilities.validation import coerce_int, validate_positive


class RepeatButton(ButtonBase):
    """Button that repeatedly invokes Click while pressed."""

    delay_property = DependencyProperty.register(
        "delay",
        int,
        object,
        PropertyMetadata(
            default_value=500,
            coerce_value_callback=lambda _o, v: coerce_int(v),
            validate_value_callback=validate_positive,
        ),
    )
    interval_property = DependencyProperty.register(
        "interval",
        int,
        object,
        PropertyMetadata(
            default_value=100,
            coerce_value_callback=lambda _o, v: coerce_int(v),
            validate_value_callback=validate_positive,
        ),
    )

    delay: int = delay_property  # type: ignore[assignment]
    interval: int = interval_property  # type: ignore[assignment]

    def __init__(self, content: Any = "", **kwargs: Any) -> None:
        super().__init__(content=content, **kwargs)
        self._repeat_token: Any = None

    def _handle_pointer_press(self, args: PointerEventArgs | None = None) -> None:
        super()._handle_pointer_press(args)
        if not self.is_enabled:
            return
        self.invoke_click()
        self._schedule_repeat(self.delay)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        self._cancel_repeat()
        # Avoid double firing on release since press/interval already fires
        self._is_pressed = False
        from pyfluentui.core.ui_element import UIElement

        UIElement._handle_pointer_release(self, args)

    def _handle_pointer_exit(self, args: PointerEventArgs | None = None) -> None:
        self._cancel_repeat()
        super()._handle_pointer_exit(args)

    def _schedule_repeat(self, delay_ms: int) -> None:
        if self._backend is not None and self._is_pressed:
            self._repeat_token = self._backend.invoke_after(delay_ms, self._on_repeat_tick)

    def _on_repeat_tick(self) -> None:
        if self._is_pressed and self._is_pointer_over and self.is_enabled:
            self.invoke_click()
            self._schedule_repeat(self.interval)

    def _cancel_repeat(self) -> None:
        if self._repeat_token is not None and self._backend is not None:
            self._backend.cancel_scheduled(self._repeat_token)
            self._repeat_token = None


for _attr_val in RepeatButton.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = RepeatButton
        DependencyProperty._registry[(RepeatButton, _attr_val.name)] = _attr_val
