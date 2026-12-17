"""Searchable Controls Gallery catalog registry."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from pyfluentui.icons import Symbol


@dataclass
class GalleryEntry:
    """Metadata and page factory for a gallery category or control page."""

    key: str
    title: str
    category: str
    description: str
    icon: Symbol
    builder: Callable[[], Any]
    keywords: list[str] = field(default_factory=list)
    featured: bool = False
    api_class: str = ""
