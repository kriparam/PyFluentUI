"""VisualTreeHelper for traversing rendered UI elements."""

from __future__ import annotations

from typing import Any, Iterator


class VisualTreeHelper:
    """Provides WinUI-inspired visual tree traversal utilities."""

    @staticmethod
    def get_parent(element: Any) -> Any:
        return getattr(element, "parent", None)

    @staticmethod
    def get_children_count(element: Any) -> int:
        return len(VisualTreeHelper.get_children(element))

    @staticmethod
    def get_children(element: Any) -> list[Any]:
        if hasattr(element, "_get_visual_children"):
            return list(element._get_visual_children())
        children = getattr(element, "children", None)
        if children is not None:
            return list(children)
        content = getattr(element, "content", None)
        if content is not None and hasattr(content, "measure"):
            return [content]
        return []

    @staticmethod
    def get_child(element: Any, index: int) -> Any:
        return VisualTreeHelper.get_children(element)[index]

    @staticmethod
    def iter_descendants(element: Any) -> Iterator[Any]:
        for child in VisualTreeHelper.get_children(element):
            yield child
            yield from VisualTreeHelper.iter_descendants(child)

    @staticmethod
    def find_ancestor(element: Any, predicate_type: type[Any]) -> Any:
        current = VisualTreeHelper.get_parent(element)
        visited: set[int] = set()
        while current is not None and id(current) not in visited:
            visited.add(id(current))
            if isinstance(current, predicate_type):
                return current
            current = VisualTreeHelper.get_parent(current)
        return None
