"""ViewModel base class for PyFluentUI MVVM applications."""

from __future__ import annotations

from typing import Any

from pyfluentui.binding.observable_object import ObservableObject


class ViewModel(ObservableObject):
    """Base ViewModel with observable properties, busy flag, title, and lifecycle hooks."""

    def __init__(self, title: str = "") -> None:
        super().__init__()
        self._title = title
        self._is_busy = False

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        self.set_property("_title", value, "title")

    @property
    def is_busy(self) -> bool:
        return self._is_busy

    @is_busy.setter
    def is_busy(self, value: bool) -> None:
        self.set_property("_is_busy", bool(value), "is_busy")

    def on_navigated_to(self, parameter: Any = None) -> None:
        """Lifecycle hook called when a Page using this ViewModel is navigated to."""

    def on_navigated_from(self) -> None:
        """Lifecycle hook called when navigating away from a Page using this ViewModel."""
