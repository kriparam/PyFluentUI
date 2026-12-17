"""LogicalTreeHelper for traversing logical parent-child relationships and named elements."""

from __future__ import annotations

from typing import Any, Iterator


class LogicalTreeHelper:
    """Provides WinUI-inspired logical tree traversal and FindName utilities."""

    @staticmethod
    def get_parent(element: Any) -> Any:
        return getattr(element, "parent", None)

    @staticmethod
    def get_children(element: Any) -> list[Any]:
        if hasattr(element, "_get_logical_children"):
            return list(element._get_logical_children())
        children = getattr(element, "children", None)
        if children is not None:
            return list(children)
        content = getattr(element, "content", None)
        if content is not None and hasattr(content, "measure"):
            return [content]
        return []

    @staticmethod
    def iter_descendants(element: Any) -> Iterator[Any]:
        for child in LogicalTreeHelper.get_children(element):
            yield child
            yield from LogicalTreeHelper.iter_descendants(child)

    @staticmethod
    def find_by_name(root: Any, name: str) -> Any:
        """Find first element matching `name` in the logical subtree."""
        if getattr(root, "name", None) == name:
            return root
        for desc in LogicalTreeHelper.iter_descendants(root):
            if getattr(desc, "name", None) == name:
                return desc
        return None
