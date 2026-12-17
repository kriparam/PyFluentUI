"""Property metadata definitions for PyFluentUI dependency properties."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


class _UnsetValueType:
    """Sentinel representing an unset dependency property value."""

    def __repr__(self) -> str:
        return "UNSET_VALUE"


UNSET_VALUE = _UnsetValueType()


@dataclass(slots=True)
class PropertyMetadata:
    """Configuration metadata for a DependencyProperty."""

    default_value: Any = None
    default_factory: Callable[[], Any] | None = None
    property_changed_callback: Callable[[Any, Any], None] | None = None
    coerce_value_callback: Callable[[Any, Any], Any] | None = None
    validate_value_callback: Callable[[Any], bool] | None = None
    inherits: bool = False
    affects_measure: bool = False
    affects_arrange: bool = False
    affects_render: bool = True
    read_only: bool = False
    browsable: bool = True

    def create_default(self) -> Any:
        """Return default value or invoke default_factory."""
        if self.default_factory is not None:
            return self.default_factory()
        return self.default_value
