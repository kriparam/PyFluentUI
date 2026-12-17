"""Hierarchical ResourceDictionary supporting merged dictionaries and lookup."""

from __future__ import annotations

from typing import Any, Iterator

from pyfluentui.core.exceptions import ResourceNotFoundError

_MISSING = object()


class ResourceDictionary:
    """Stores keyed styles, brushes, colors, and values with merged dictionary fallback."""

    def __init__(self, initial: dict[str, Any] | None = None) -> None:
        self._items: dict[str, Any] = dict(initial) if initial else {}
        self.merged_dictionaries: list[ResourceDictionary] = []

    def __getitem__(self, key: str) -> Any:
        val = self.try_get(key, _MISSING)
        if val is _MISSING:
            raise ResourceNotFoundError(f"Resource key '{key}' not found")
        return val

    def __setitem__(self, key: str, value: Any) -> None:
        self._items[key] = value

    def __contains__(self, key: object) -> bool:
        if not isinstance(key, str):
            return False
        return self.try_get(key, _MISSING) is not _MISSING

    def __len__(self) -> int:
        return len(self.keys())

    def __iter__(self) -> Iterator[str]:
        return iter(self.keys())

    def keys(self) -> list[str]:
        seen = list(self._items.keys())
        for merged in reversed(self.merged_dictionaries):
            for k in merged.keys():
                if k not in seen:
                    seen.append(k)
        return seen

    def get(self, key: str, default: Any = None) -> Any:
        return self.try_get(key, default)

    def try_get(self, key: str, default: Any = None) -> Any:
        if key in self._items:
            return self._items[key]
        for merged in reversed(self.merged_dictionaries):
            val = merged.try_get(key, _MISSING)
            if val is not _MISSING:
                return val
        return default

    def update(self, mapping: dict[str, Any]) -> None:
        self._items.update(mapping)

    def clear(self) -> None:
        self._items.clear()
