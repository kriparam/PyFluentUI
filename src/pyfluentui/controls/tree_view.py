"""Fluent TreeView and TreeViewNode hierarchical controls."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs, SelectionChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment


@dataclass(slots=True)
class TreeViewItemInvokedEventArgs(EventArgs):
    """Arguments emitted when a TreeViewNode is clicked."""

    invoked_item: TreeViewNode | None = None


class TreeViewNode:
    """Hierarchical node within a TreeView."""

    def __init__(
        self,
        content: Any = "",
        children: list[TreeViewNode] | None = None,
        is_expanded: bool = False,
        tag: Any = None,
    ) -> None:
        self.content = content
        self.children: list[TreeViewNode] = list(children) if children else []
        self.is_expanded = is_expanded
        self.tag = tag

    def add_child(self, node: TreeViewNode) -> TreeViewNode:
        self.children.append(node)
        return node


class TreeView(Control):
    """Fluent hierarchical tree view with expandable nodes and selection indicator."""

    item_invoked: Event[TreeViewItemInvokedEventArgs] = Event()
    selection_changed: Event[SelectionChangedEventArgs] = Event()
    expanding: Event[TreeViewItemInvokedEventArgs] = Event()
    collapsed: Event[TreeViewItemInvokedEventArgs] = Event()

    ROW_HEIGHT = 32.0

    def __init__(self, root_nodes: list[TreeViewNode] | None = None, **kwargs: Any) -> None:
        self.root_nodes: list[TreeViewNode] = list(root_nodes) if root_nodes else []
        self._selected_node: TreeViewNode | None = None
        self._row_hits: list[tuple[Rect, Rect | None, TreeViewNode]] = []
        super().__init__(**kwargs)

    @property
    def selected_node(self) -> TreeViewNode | None:
        return self._selected_node

    @selected_node.setter
    def selected_node(self, node: TreeViewNode | None) -> None:
        if self._selected_node is node:
            return
        old = self._selected_node
        self._selected_node = node
        self.selection_changed(
            SelectionChangedEventArgs(
                source=self, original_source=self,
                added_items=[node] if node else [],
                removed_items=[old] if old else [],
            )
        )
        self.invalidate_visual()

    def add_node(self, node: TreeViewNode) -> TreeViewNode:
        self.root_nodes.append(node)
        self.invalidate_measure()
        return node

    def _flatten_visible(self) -> list[tuple[int, TreeViewNode]]:
        result: list[tuple[int, TreeViewNode]] = []

        def walk(nodes: list[TreeViewNode], depth: int) -> None:
            for n in nodes:
                result.append((depth, n))
                if n.is_expanded and n.children:
                    walk(n.children, depth + 1)

        walk(self.root_nodes, 0)
        return result

    def toggle_node(self, node: TreeViewNode) -> None:
        if not node.children:
            return
        node.is_expanded = not node.is_expanded
        if node.is_expanded:
            self.expanding(TreeViewItemInvokedEventArgs(invoked_item=node))
        else:
            self.collapsed(TreeViewItemInvokedEventArgs(invoked_item=node))
        self.invalidate_measure()
        self.invalidate_visual()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        for row_rect, exp_rect, node in self._row_hits:
            if row_rect.contains(args.position):
                if exp_rect is not None and exp_rect.contains(args.position):
                    self.toggle_node(node)
                else:
                    self.selected_node = node
                    self.item_invoked(TreeViewItemInvokedEventArgs(invoked_item=node))
                break

    def measure_override(self, available_size: Size) -> Size:
        rows = self._flatten_visible()
        return Size(240.0, max(120.0, len(rows) * self.ROW_HEIGHT + 8.0))

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        self._row_hits.clear()
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=4.0, fill=palette.layer, outline=palette.border, outline_width=1.0,
        )
        rows = self._flatten_visible()
        for idx, (depth, node) in enumerate(rows):
            ry = 4.0 + idx * self.ROW_HEIGHT
            if ry > self.actual_height:
                break
            row_rect = Rect(4.0, ry, max(1.0, self.actual_width - 8.0), self.ROW_HEIGHT)
            is_sel = node is self._selected_node
            if is_sel:
                renderer.draw_rounded_rect(canvas, row_rect.x, row_rect.y + 1, row_rect.width, row_rect.height - 2, radius=4.0, fill=palette.subtle_fill_hover, outline="")
                renderer.draw_rounded_rect(canvas, row_rect.x + 2, row_rect.y + 7, 3.0, row_rect.height - 14, radius=1.5, fill=palette.accent, outline="")

            indent = 10.0 + depth * 18.0
            exp_rect: Rect | None = None
            if node.children:
                exp_rect = Rect(indent, ry + 4.0, 20.0, self.ROW_HEIGHT - 8.0)
                renderer.draw_chevron(
                    canvas, exp_rect.x + 10.0, ry + self.ROW_HEIGHT / 2.0, 8.0, palette.text_secondary,
                    direction="down" if node.is_expanded else "right",
                )
            self._row_hits.append((row_rect, exp_rect, node))
            renderer.draw_text_aligned(
                canvas, str(node.content), indent + 24.0, ry,
                max(0.0, self.actual_width - indent - 32.0), self.ROW_HEIGHT,
                color=palette.text_primary,
                font=make_tk_font(self.font_family, self.font_size, "semibold" if is_sel else "normal"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )
