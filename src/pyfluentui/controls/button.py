"""Fluent Button control."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import ButtonBase
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.utilities.validation import coerce_bool


class Button(ButtonBase):
    """Standard Fluent push button supporting content, commands, and visual states."""

    is_default_property = DependencyProperty.register(
        "is_default",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    is_cancel_property = DependencyProperty.register(
        "is_cancel",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )

    is_default: bool = is_default_property  # type: ignore[assignment]
    is_cancel: bool = is_cancel_property  # type: ignore[assignment]

    def __init__(self, content: Any = "", **kwargs: Any) -> None:
        super().__init__(content=content, **kwargs)


for _attr_val in Button.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Button
        DependencyProperty._registry[(Button, _attr_val.name)] = _attr_val
