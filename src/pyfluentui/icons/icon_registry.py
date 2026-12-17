"""Centralized IconRegistry for symbol glyphs and custom vector icons."""

from __future__ import annotations

from typing import ClassVar

from pyfluentui.icons.icon_source import (
    DEFAULT_SYMBOL_GLYPHS,
    FontIconSource,
    IconSource,
    PathIconSource,
    Symbol,
    SymbolIconSource,
)


class IconRegistry:
    """Registry mapping icon names to glyphs or vector IconSource definitions."""

    _instance: ClassVar[IconRegistry | None] = None

    def __init__(self) -> None:
        self._icons: dict[str, IconSource] = {}
        for sym_name, glyph in DEFAULT_SYMBOL_GLYPHS.items():
            self._icons[sym_name] = FontIconSource(glyph=glyph)

    @classmethod
    def instance(cls) -> IconRegistry:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register(self, name: str, source: IconSource | str) -> None:
        key = name.value if isinstance(name, Symbol) else str(name).strip().lower()
        if isinstance(source, str):
            self._icons[key] = FontIconSource(glyph=source)
        else:
            self._icons[key] = source

    def resolve(self, name: Symbol | str) -> IconSource | None:
        key = name.value if isinstance(name, Symbol) else str(name).strip().lower()
        return self._icons.get(key)

    def get_glyph(self, name: Symbol | str, fallback: str = "•") -> str:
        resolved = self.resolve(name)
        if isinstance(resolved, FontIconSource):
            return resolved.glyph
        if isinstance(resolved, SymbolIconSource):
            return DEFAULT_SYMBOL_GLYPHS.get(str(resolved.symbol), fallback)
        return fallback

    def available_names(self) -> list[str]:
        return sorted(self._icons.keys())

    def register_vector(
        self,
        name: str,
        points: tuple[tuple[float, float], ...],
        closed: bool = True,
        stroke_width: float = 1.5,
    ) -> None:
        self.register(name, PathIconSource(points=points, closed=closed, stroke_width=stroke_width))
