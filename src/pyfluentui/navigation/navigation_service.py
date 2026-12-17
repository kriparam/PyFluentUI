"""High-level NavigationService mapping route names to Page types."""

from __future__ import annotations

from typing import Any

from pyfluentui.core.exceptions import NavigationError
from pyfluentui.navigation.navigation_frame import NavigationFrame


class NavigationService:
    """Route-based navigation facade over a NavigationFrame."""

    def __init__(self, frame: NavigationFrame | None = None) -> None:
        self.frame: NavigationFrame = frame or NavigationFrame()
        self._routes: dict[str, type[Any]] = {}

    def register_route(self, route: str, page_type: type[Any]) -> None:
        self._routes[route] = page_type

    def navigate(self, route_or_page: str | type[Any], parameter: Any = None) -> bool:
        if isinstance(route_or_page, str):
            if route_or_page not in self._routes:
                raise NavigationError(f"Unknown navigation route: {route_or_page!r}")
            return self.frame.navigate(self._routes[route_or_page], parameter=parameter)
        return self.frame.navigate(route_or_page, parameter=parameter)

    def go_back(self) -> bool:
        return self.frame.go_back()

    def go_forward(self) -> bool:
        return self.frame.go_forward()

    @property
    def can_go_back(self) -> bool:
        return self.frame.can_go_back

    @property
    def can_go_forward(self) -> bool:
        return self.frame.can_go_forward
