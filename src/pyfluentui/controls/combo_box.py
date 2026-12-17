"""Fluent ComboBox dropdown selection control."""

from __future__ import annotations

import tkinter as tk
from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_interactive_colors, resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs, SelectionChangedEventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import CornerRadius, HorizontalAlignment, Size, Thickness, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_int, validate_positive


class ComboBox(Control):
    """Fluent ComboBox supporting Items, ItemsSource, selection, and floating dropdown list."""

    items_property = DependencyProperty.register(
        "items",
        list,
        object,
        PropertyMetadata(default_factory=list, affects_measure=True, affects_render=True),
    )
    items_source_property = DependencyProperty.register(
        "items_source",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, a: o._on_items_source_changed(a.new_value),
            affects_measure=True,
            affects_render=True,
        ),
    )
    selected_index_property = DependencyProperty.register(
        "selected_index",
        int,
        object,
        PropertyMetadata(
            default_value=-1,
            coerce_value_callback=lambda _o, v: coerce_int(v),
            property_changed_callback=lambda o, a: o._on_selected_index_changed(a.old_value, a.new_value),
            affects_render=True,
        ),
    )
    selected_item_property = DependencyProperty.register(
        "selected_item",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, a: o._on_selected_item_changed(a.new_value),
            affects_render=True,
        ),
    )
    selected_value_property = DependencyProperty.register(
        "selected_value",
        Any,
        object,
        PropertyMetadata(default_value=None),
    )
    placeholder_text_property = DependencyProperty.register(
        "placeholder_text",
        str,
        object,
        PropertyMetadata(default_value="Select an item", affects_measure=True, affects_render=True),
    )
    is_editable_property = DependencyProperty.register(
        "is_editable",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    is_drop_down_open_property = DependencyProperty.register(
        "is_drop_down_open",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_dropdown_toggled(a.new_value),
        ),
    )
    max_drop_down_height_property = DependencyProperty.register(
        "max_drop_down_height",
        float,
        object,
        PropertyMetadata(default_value=240.0, validate_value_callback=validate_positive),
    )
    header_property = DependencyProperty.register(
        "header",
        str,
        object,
        PropertyMetadata(default_value="", affects_measure=True, affects_render=True),
    )
    display_member_path_property = DependencyProperty.register(
        "display_member_path",
        str,
        object,
        PropertyMetadata(default_value="", affects_measure=True, affects_render=True),
    )
    item_template_property = DependencyProperty.register(
        "item_template",
        Any,
        object,
        PropertyMetadata(default_value=None, affects_measure=True, affects_render=True),
    )

    items: list[Any] = items_property  # type: ignore[assignment]
    items_source: Any = items_source_property  # type: ignore[assignment]
    selected_index: int = selected_index_property  # type: ignore[assignment]
    selected_item: Any = selected_item_property  # type: ignore[assignment]
    selected_value: Any = selected_value_property  # type: ignore[assignment]
    placeholder_text: str = placeholder_text_property  # type: ignore[assignment]
    is_editable: bool = is_editable_property  # type: ignore[assignment]
    is_drop_down_open: bool = is_drop_down_open_property  # type: ignore[assignment]
    max_drop_down_height: float = max_drop_down_height_property  # type: ignore[assignment]
    header: str = header_property  # type: ignore[assignment]
    display_member_path: str = display_member_path_property  # type: ignore[assignment]
    item_template: Any = item_template_property  # type: ignore[assignment]

    selection_changed: Event[SelectionChangedEventArgs] = Event()
    drop_down_opened: Event[EventArgs] = Event()
    drop_down_closed: Event[EventArgs] = Event()

    def __init__(
        self,
        items: list[Any] | None = None,
        selected_index: int = -1,
        placeholder_text: str = "Select an item",
        **kwargs: Any,
    ) -> None:
        geom = GeometryResolver.resolve("combo_box")
        if "padding" not in kwargs:
            kwargs["padding"] = geom.padding
        if "corner_radius" not in kwargs:
            kwargs["corner_radius"] = geom.corner_radius
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._syncing_selection = False
        self._popup: tk.Toplevel | None = None
        super().__init__(
            items=list(items) if items is not None else [],
            selected_index=selected_index,
            placeholder_text=placeholder_text,
            **kwargs,
        )

    def _active_items(self) -> list[Any]:
        if self.items_source is not None:
            return list(self.items_source)
        return self.items

    def _format_item(self, item: Any) -> str:
        """Render an item using item_template or display_member_path when provided."""
        if item is None:
            return ""
        tpl = self.get_value(ComboBox.item_template_property)
        if callable(tpl):
            try:
                return str(tpl(item))
            except Exception:
                pass
        path = self.get_value(ComboBox.display_member_path_property) or ""
        if path:
            cur = item
            for part in path.split("."):
                if isinstance(cur, dict):
                    cur = cur.get(part)
                else:
                    cur = getattr(cur, part, None)
                if cur is None:
                    break
            if cur is not None:
                return str(cur)
        return str(item)

    def _on_items_source_changed(self, new_source: Any) -> None:
        if new_source is not None:
            self.items = list(new_source)
        if self.selected_index >= len(self._active_items()):
            self.selected_index = -1

    def _on_selected_index_changed(self, old_idx: int, new_idx: int) -> None:
        if self._syncing_selection:
            return
        items = self._active_items()
        old_item = items[old_idx] if 0 <= old_idx < len(items) else None
        new_item = items[new_idx] if 0 <= new_idx < len(items) else None
        self._syncing_selection = True
        try:
            self.selected_item = new_item
            self.selected_value = new_item
        finally:
            self._syncing_selection = False
        self.selection_changed(
            SelectionChangedEventArgs(
                source=self,
                original_source=self,
                added_items=[new_item] if new_item is not None else [],
                removed_items=[old_item] if old_item is not None else [],
                old_index=old_idx,
                new_index=new_idx,
            )
        )

    def _on_selected_item_changed(self, new_item: Any) -> None:
        if self._syncing_selection:
            return
        items = self._active_items()
        idx = items.index(new_item) if new_item in items else -1
        self._syncing_selection = True
        try:
            old_idx = self.selected_index
            self.selected_index = idx
            self.selected_value = new_item
        finally:
            self._syncing_selection = False
        if old_idx != idx:
            self.selection_changed(
                SelectionChangedEventArgs(
                    source=self,
                    original_source=self,
                    added_items=[new_item] if new_item is not None else [],
                    removed_items=[],
                    old_index=old_idx,
                    new_index=idx,
                )
            )

    def _on_dropdown_toggled(self, is_open: bool) -> None:
        if is_open:
            self._show_popup()
            self.drop_down_opened(EventArgs())
        else:
            self._close_popup()
            self.drop_down_closed(EventArgs())

    def _show_popup(self) -> None:
        self._close_popup()
        if self._host is None or not hasattr(self._host.native, "winfo_rootx"):
            return
        items = self._active_items()
        if not items:
            return
        canvas = self._host.native
        palette = self.theme_palette
        header_h = 22.0 if self.header else 0.0
        x = canvas.winfo_rootx()
        y = canvas.winfo_rooty() + int(self.actual_height) + 2
        w = max(140, int(self.actual_width))
        row_h = int(GeometryResolver.resolve("menu_flyout").default_height + 2)
        h = min(int(self.max_drop_down_height), len(items) * row_h + 10)

        popup = tk.Toplevel(canvas)
        popup.wm_overrideredirect(True)
        popup.wm_geometry(f"{w}x{h}+{x}+{y}")
        popup.configure(bg=palette.flyout_border)

        inner = tk.Canvas(popup, bg=palette.flyout_background, highlightthickness=0, bd=0)
        inner.pack(fill="both", expand=True, padx=1, pady=1)

        def _draw_items(hover_idx: int = -1) -> None:
            inner.delete("all")
            for idx, item in enumerate(items):
                ry = 5 + idx * row_h
                is_sel = idx == self.selected_index
                if is_sel or idx == hover_idx:
                    inner.create_rectangle(5, ry, w - 7, ry + row_h - 3, fill=palette.subtle_fill_hover, outline="")
                if is_sel:
                    inner.create_rectangle(5, ry + 7, 8, ry + row_h - 10, fill=palette.accent, outline="")
                inner.create_text(
                    16,
                    ry + (row_h - 2) / 2,
                    text=self._format_item(item),
                    fill=palette.text_primary,
                    font=make_tk_font(self.font_family, self.font_size, "semibold" if is_sel else "normal"),
                    anchor="w",
                )

        _draw_items()

        def _index_at(ev: tk.Event[Any]) -> int:
            idx = (ev.y - 5) // row_h
            return idx if 0 <= idx < len(items) else -1

        def _on_motion(ev: tk.Event[Any]) -> None:
            _draw_items(_index_at(ev))

        def _on_click(ev: tk.Event[Any]) -> None:
            idx = _index_at(ev)
            if idx >= 0:
                self.selected_index = idx
            self.is_drop_down_open = False

        inner.bind("<Motion>", _on_motion)
        inner.bind("<Button-1>", _on_click)
        popup.bind("<FocusOut>", lambda _e: setattr(self, "is_drop_down_open", False))
        popup.bind("<Escape>", lambda _e: setattr(self, "is_drop_down_open", False))
        popup.focus_set()
        self._popup = popup
        _ = header_h

    def _close_popup(self) -> None:
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None

    def _detach_tree(self) -> None:
        self._close_popup()
        super()._detach_tree()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self.is_drop_down_open = not self.is_drop_down_open

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not self.is_enabled:
            return
        items = self._active_items()
        if args.key == "Down" and items:
            self.selected_index = min(len(items) - 1, self.selected_index + 1)
            args.handled = True
        elif args.key == "Up" and items:
            self.selected_index = max(0, self.selected_index - 1)
            args.handled = True
        elif args.key in {"space", "Return"}:
            self.is_drop_down_open = not self.is_drop_down_open
            args.handled = True

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("combo_box")
        header_h = 22.0 if self.header else 0.0
        candidates = [self.placeholder_text] + [self._format_item(i) for i in self._active_items()]
        max_w = max(
            measure_text_with_backend(self, c, self.font_family, self.font_size, self.font_weight).width
            for c in candidates
        )
        return Size(max(geom.min_width, max_w + self.padding.horizontal + 14.0), header_h + geom.default_height)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        parent_bg = resolve_parent_background(self)
        header_h = 22.0 if self.header else 0.0
        box_h = max(24.0, self.actual_height - header_h)
        usable_w = max(1.0, self.actual_width - 1.0)
        usable_box_h = max(1.0, box_h - 1.0)

        fill, border, fg, elev = resolve_interactive_colors(self)
        renderer.clear(canvas)
        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        if self.header:
            hdr_tok = TypographyTokenResolver.resolve("text_box_header", self.font_family)
            renderer.draw_text_aligned(
                canvas,
                text=self.header,
                x=0,
                y=0,
                width=self.actual_width,
                height=header_h - 2,
                color=palette.text_primary if self.is_enabled else palette.text_disabled,
                font=make_tk_font(hdr_tok.font_family, hdr_tok.font_size, hdr_tok.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

        renderer.draw_rounded_rect(
            canvas,
            0.0,
            header_h,
            usable_w,
            usable_box_h,
            radius=self.corner_radius,
            fill=fill,
            outline=border,
            outline_width=1.0,
        )
        if elev and not self.is_focused:
            canvas.create_line(
                4.0, header_h + usable_box_h - 0.5, max(5.0, usable_w - 4.0), header_h + usable_box_h - 0.5,
                fill=elev, width=1.0, tags=("fluent",),
            )
        if self.is_focused:
            renderer.draw_rounded_rect(
                canvas, 0.5, header_h + 0.5, max(1.0, usable_w - 1.0), max(1.0, usable_box_h - 1.0),
                radius=self.corner_radius, fill="", outline=palette.focus_stroke, outline_width=2.0,
            )

        items = self._active_items()
        has_sel = 0 <= self.selected_index < len(items)
        display_text = self._format_item(items[self.selected_index]) if has_sel else self.placeholder_text
        text_color = fg if has_sel else (palette.text_secondary if self.is_enabled else palette.text_disabled)
        renderer.draw_text_aligned(
            canvas,
            text=display_text,
            x=self.padding.left,
            y=header_h,
            width=max(0.0, usable_w - self.padding.horizontal),
            height=box_h,
            color=text_color,
            font=make_tk_font(self.font_family, self.font_size, self.font_weight),
            h_align=HorizontalAlignment.LEFT,
            v_align=VerticalAlignment.CENTER,
        )
        renderer.draw_chevron(
            canvas,
            cx=usable_w - 14.0,
            cy=header_h + box_h / 2.0,
            size=10.0,
            color=palette.text_secondary if self.is_enabled else palette.text_disabled,
            direction="up" if self.is_drop_down_open else "down",
        )


for _attr_val in ComboBox.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ComboBox
        DependencyProperty._registry[(ComboBox, _attr_val.name)] = _attr_val
