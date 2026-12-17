"""Style and Setter system for reusable Fluent control styling."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.utilities.helpers import to_snake_case


@dataclass(frozen=True, slots=True)
class Setter:
    """Represents a property-value pair within a Style."""

    property_name: str
    value: Any


class Style:
    """WinUI-inspired reusable Style targeting a specific control type."""

    def __init__(
        self,
        target_type: type[Any],
        setters: dict[str, Any] | list[Setter] | None = None,
        based_on: Style | None = None,
    ) -> None:
        self.target_type = target_type
        self.based_on = based_on
        self.setters: list[Setter] = []
        if isinstance(setters, dict):
            for prop, val in setters.items():
                self.setters.append(Setter(to_snake_case(prop), val))
        elif isinstance(setters, list):
            self.setters.extend(setters)

    def add_setter(self, property_name: str, value: Any) -> Style:
        self.setters.append(Setter(to_snake_case(property_name), value))
        return self

    def resolved_setters(self) -> dict[str, Any]:
        """Collect setters including based_on inheritance."""
        merged: dict[str, Any] = {}
        if self.based_on is not None:
            merged.update(self.based_on.resolved_setters())
        for setter in self.setters:
            merged[to_snake_case(setter.property_name)] = setter.value
        return merged

    def apply(self, target: Any) -> None:
        """Apply setters as style-tier values on target DependencyObject."""
        if not isinstance(target, self.target_type):
            raise TypeError(
                f"Style targeting {self.target_type.__name__} cannot be applied to {type(target).__name__}"
            )
        from pyfluentui.core.dependency_property import DependencyProperty

        for prop_name, value in self.resolved_setters().items():
            dp = DependencyProperty.find(type(target), prop_name)
            if dp is not None:
                target.set_style_value(dp, value)
            elif hasattr(target, prop_name):
                setattr(target, prop_name, value)
