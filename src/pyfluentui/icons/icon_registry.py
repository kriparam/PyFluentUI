"""Centralized IconRegistry for vector paths, symbols, and custom icons."""

from __future__ import annotations

from typing import ClassVar

from pyfluentui.icons.icon_source import (
    DEFAULT_SYMBOL_GLYPHS,
    DEFAULT_VECTOR_ICONS,
    FontIconSource,
    IconSource,
    PathIconSource,
    Symbol,
    SymbolIconSource,
    VectorIconSource,
    VectorPrimitive,
)


class IconRegistry:
    """Registry mapping icon names to crisp vector IconSource definitions."""

    _instance: ClassVar[IconRegistry | None] = None

    def __init__(self) -> None:
        self._icons: dict[str, IconSource] = {}
        for sym_name, primitives in DEFAULT_VECTOR_ICONS.items():
            self._icons[sym_name] = VectorIconSource(primitives=primitives)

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
        if isinstance(resolved, VectorIconSource):
            return name.value if isinstance(name, Symbol) else str(name)
        return fallback

    def available_names(self) -> list[str]:
        return sorted(self._icons.keys())

    def register_vector(
        self,
        name: str,
        points: tuple[tuple[float, float], ...],
        closed: bool = True,
        stroke_width: float = 1.6,
    ) -> None:
        self.register(name, PathIconSource(points=points, closed=closed, stroke_width=stroke_width))

    def register_primitives(self, name: str, primitives: tuple[VectorPrimitive, ...]) -> None:
        self.register(name, VectorIconSource(primitives=primitives))
