"""Resource resolution helpers across element tree, window, application, and theme."""

from __future__ import annotations

from typing import Any

from pyfluentui.core.exceptions import ResourceNotFoundError
from pyfluentui.styling.theme_manager import ThemeManager

_MISSING = object()


def find_resource(element: Any, key: str, default: Any = _MISSING) -> Any:
    """Resolve a resource key walking element -> ancestors -> window -> app -> active theme."""
    current = element
    visited: set[int] = set()
    while current is not None and id(current) not in visited:
        visited.add(id(current))
        resources = getattr(current, "resources", None)
        if resources is not None:
            val = resources.try_get(key, _MISSING)
            if val is not _MISSING:
                return val
        current = getattr(current, "parent", None)

    app_resources = ThemeManager.instance().resources
    val = app_resources.try_get(key, _MISSING)
    if val is not _MISSING:
        return val

    theme_val = ThemeManager.instance().current_theme.resources.try_get(key, _MISSING)
    if theme_val is not _MISSING:
        return theme_val

    if default is not _MISSING:
        return default
    raise ResourceNotFoundError(f"Resource '{key}' could not be resolved")
