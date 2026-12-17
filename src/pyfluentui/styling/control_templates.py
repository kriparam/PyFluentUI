"""ControlTemplate abstraction for custom control rendering overrides."""

from __future__ import annotations

from typing import Any, Callable


class ControlTemplate:
    """Allows replacing or customizing a Control's visual rendering pipeline."""

    def __init__(
        self,
        target_type: type[Any],
        build_fn: Callable[[Any, Any], None],
    ) -> None:
        self.target_type = target_type
        self.build_fn = build_fn

    def render(self, control: Any, renderer: Any) -> None:
        self.build_fn(control, renderer)
