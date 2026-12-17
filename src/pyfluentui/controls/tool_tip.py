"""Fluent ToolTip control and ToolTipService helper."""

from __future__ import annotations

from typing import Any

from pyfluentui.core.control import ContentControl
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.utilities.validation import coerce_bool


class ToolTip(ContentControl):
    """Fluent ToolTip content model and service."""

    is_open_property = DependencyProperty.register(
        "is_open", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v))
    )
    placement_property = DependencyProperty.register(
        "placement", str, object, PropertyMetadata(default_value="top")
    )

    is_open: bool = is_open_property  # type: ignore[assignment]
    placement: str = placement_property  # type: ignore[assignment]

    def __init__(self, content: Any = "", placement: str = "top", **kwargs: Any) -> None:
        super().__init__(content=content, placement=placement, **kwargs)


class ToolTipService:
    """Attached service for assigning tooltips to UIElements."""

    @staticmethod
    def set_tool_tip(element: FrameworkElement, value: str | ToolTip | None) -> None:
        element.set_property("tool_tip", value)

    @staticmethod
    def get_tool_tip(element: FrameworkElement) -> Any:
        return element.get_property("tool_tip")


for _attr_val in ToolTip.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ToolTip
        DependencyProperty._registry[(ToolTip, _attr_val.name)] = _attr_val
