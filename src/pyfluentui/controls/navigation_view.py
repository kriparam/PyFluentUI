"""Fluent NavigationView, NavigationViewItem, and NavigationViewItemHeader controls."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core.control import ContentControl
from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.icons.icon_source import Symbol
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, validate_positive


class NavigationViewPaneDisplayMode(str, Enum):
    """Layout modes for NavigationView pane."""

    LEFT = "left"
    LEFT_COMPACT = "left_compact"
    TOP = "top"

    @classmethod
    def coerce(cls, value: NavigationViewPaneDisplayMode | str) -> NavigationViewPaneDisplayMode:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for m in cls:
                if m.value == norm or m.name.lower() == norm:
                    return m
        raise ValueError(f"Invalid NavigationViewPaneDisplayMode: {value!r}")


@dataclass(slots=True)
class NavigationViewSelectionChangedEventArgs(EventArgs):
    """Arguments emitted when NavigationView selection changes."""

    selected_item: NavigationViewItem | None = None
    is_settings_selected: bool = False


@dataclass(slots=True)
class NavigationViewItemInvokedEventArgs(EventArgs):
    """Arguments emitted when a NavigationViewItem is clicked."""

    invoked_item: Any = None
    invoked_item_container: NavigationViewItem | None = None


class NavigationViewItemHeader:
    """Visual section header inside NavigationView menu_items."""

    def __init__(self, content: str = "") -> None:
        self.content = content


class NavigationViewItemSeparator:
    """Visual divider line inside NavigationView menu_items."""


class NavigationViewItem(DependencyObject):
    """Item entry inside NavigationView supporting icons, nesting, and selection."""

    def __init__(
        self,
        content: str = "",
        icon: Any = None,
        tag: Any = None,
        page_type: type[Any] | None = None,
        is_enabled: bool = True,
        children: list[NavigationViewItem] | None = None,
        is_expanded: bool = False,
        selects_on_invoked: bool = True,
    ) -> None:
        super().__init__()
        self.content = content
        self.icon = icon
        self.tag = tag
        self.page_type = page_type
        self.is_enabled = is_enabled
        self.children: list[NavigationViewItem] = list(children) if children else []
        self.is_expanded = is_expanded
        self.selects_on_invoked = selects_on_invoked


class NavigationView(ContentControl):
    """WinUI 3-inspired NavigationView with collapsible pane, vector icons, search slot, nested items, and header."""

    pane_title_property = DependencyProperty.register(
        "pane_title", str, object, PropertyMetadata(default_value="", affects_render=True)
    )
    header_property = DependencyProperty.register(
        "header", Any, object, PropertyMetadata(default_value="", affects_measure=True, affects_arrange=True, affects_render=True)
    )
    is_pane_open_property = DependencyProperty.register(
        "is_pane_open",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_arrange=True, affects_render=True),
    )
    pane_display_mode_property = DependencyProperty.register(
        "pane_display_mode",
        NavigationViewPaneDisplayMode,
        object,
        PropertyMetadata(
            default_value=NavigationViewPaneDisplayMode.LEFT,
            coerce_value_callback=lambda _o, v: NavigationViewPaneDisplayMode.coerce(v),
            affects_arrange=True,
            affects_render=True,
        ),
    )
    open_pane_length_property = DependencyProperty.register(
        "open_pane_length", float, object, PropertyMetadata(default_value=260.0, validate_value_callback=validate_positive, affects_arrange=True)
    )
    compact_pane_length_property = DependencyProperty.register(
        "compact_pane_length", float, object, PropertyMetadata(default_value=48.0, validate_value_callback=validate_positive, affects_arrange=True)
    )
    is_settings_visible_property = DependencyProperty.register(
        "is_settings_visible", bool, object, PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True)
    )
    is_back_button_visible_property = DependencyProperty.register(
        "is_back_button_visible", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True)
    )
    is_back_enabled_property = DependencyProperty.register(
        "is_back_enabled", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True)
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
    compact_mode_threshold_width_property = DependencyProperty.register(
        "compact_mode_threshold_width", float, object, PropertyMetadata(default_value=760.0)
    )

    pane_title: str = pane_title_property  # type: ignore[assignment]
    header: Any = header_property  # type: ignore[assignment]
    is_pane_open: bool = is_pane_open_property  # type: ignore[assignment]
    pane_display_mode: NavigationViewPaneDisplayMode = pane_display_mode_property  # type: ignore[assignment]
    open_pane_length: float = open_pane_length_property  # type: ignore[assignment]
    compact_pane_length: float = compact_pane_length_property  # type: ignore[assignment]
    is_settings_visible: bool = is_settings_visible_property  # type: ignore[assignment]
    is_back_button_visible: bool = is_back_button_visible_property  # type: ignore[assignment]
    is_back_enabled: bool = is_back_enabled_property  # type: ignore[assignment]
    selected_item: Any = selected_item_property  # type: ignore[assignment]
    compact_mode_threshold_width: float = compact_mode_threshold_width_property  # type: ignore[assignment]

    selection_changed: Event[NavigationViewSelectionChangedEventArgs] = Event()
    item_invoked: Event[NavigationViewItemInvokedEventArgs] = Event()
    back_requested: Event[EventArgs] = Event()

    def __init__(
        self,
        menu_items: list[Any] | None = None,
        footer_menu_items: list[Any] | None = None,
        pane_search_box: FrameworkElement | None = None,
        header_actions: FrameworkElement | None = None,
        **kwargs: Any,
    ) -> None:
        self.menu_items: list[Any] = list(menu_items) if menu_items else []
        self.footer_menu_items: list[Any] = list(footer_menu_items) if footer_menu_items else []
        self._pane_search_box: FrameworkElement | None = pane_search_box
        self._header_actions: FrameworkElement | None = header_actions
        self._settings_item = NavigationViewItem(content="Settings", icon=Symbol.SETTINGS, tag="settings")
        self._item_hit_rects: list[tuple[Rect, Any, int]] = []
        self._hover_target: Any = None
        self._pane_scroll_y: float = 0.0
        self._user_toggled_pane: bool = False
        super().__init__(**kwargs)
        if self._pane_search_box is not None:
            self._pane_search_box.set_parent(self)
        if self._header_actions is not None:
            self._header_actions.set_parent(self)

    @property
    def pane_search_box(self) -> FrameworkElement | None:
        return self._pane_search_box

    @pane_search_box.setter
    def pane_search_box(self, val: FrameworkElement | None) -> None:
        if self._pane_search_box is not None:
            self._pane_search_box.set_parent(None)
        self._pane_search_box = val
        if val is not None:
            val.set_parent(self)
        self.invalidate_measure()

    def _iter_child_elements(self) -> list[Any]:
        children = super()._iter_child_elements()
        if self._pane_search_box is not None:
            children.append(self._pane_search_box)
        if self._header_actions is not None:
            children.append(self._header_actions)
        return children

    def _on_selected_item_changed(self, new_item: Any) -> None:
        is_settings = new_item is self._settings_item
        self.selection_changed(
            NavigationViewSelectionChangedEventArgs(
                selected_item=new_item if isinstance(new_item, NavigationViewItem) else None,
                is_settings_selected=is_settings,
            )
        )

    def add_menu_item(self, item: Any) -> None:
        self.menu_items.append(item)
        self.invalidate_visual()

    def _effective_pane_open(self) -> bool:
        if self.pane_display_mode == NavigationViewPaneDisplayMode.LEFT_COMPACT:
            return False
        return self.is_pane_open

    def _pane_width(self) -> float:
        if self.pane_display_mode == NavigationViewPaneDisplayMode.TOP:
            return 0.0
        return self.open_pane_length if self._effective_pane_open() else self.compact_pane_length

    def _header_height(self) -> float:
        top_bar = 44.0 if self.pane_display_mode == NavigationViewPaneDisplayMode.TOP else 0.0
        hdr = 52.0 if (self.header or self._header_actions is not None) else 0.0
        return top_bar + hdr

    def _iter_flat_menu(self) -> list[tuple[int, Any]]:
        out: list[tuple[int, Any]] = []

        def walk(items: list[Any], depth: int) -> None:
            for it in items:
                out.append((depth, it))
                if isinstance(it, NavigationViewItem) and it.children and (it.is_expanded or not self._effective_pane_open()):
                    if it.is_expanded:
                        walk(it.children, depth + 1)

        walk(self.menu_items, 0)
        return out

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<Motion>", self._on_pointer_move, add="+")
            host.native.bind("<Leave>", lambda _e: self._clear_hover(), add="+")
        return host

    def _handle_mouse_scroll(self, delta_units: float) -> bool:
        # Scroll navigation sidebar if items overflow vertically
        flat = self._iter_flat_menu()
        content_h = len(flat) * 38.0 + 160.0
        max_scroll = max(0.0, content_h - self.actual_height)
        if max_scroll <= 0:
            return False
        self._pane_scroll_y = max(0.0, min(max_scroll, self._pane_scroll_y + delta_units * 36.0))
        self.render()
        return True

    def _clear_hover(self) -> None:
        if self._hover_target is not None:
            self._hover_target = None
            self.render()

    def _on_pointer_move(self, ev: Any) -> None:
        px, py = float(ev.x), float(ev.y)
        hit: Any = None
        for rect, target, _ in self._item_hit_rects:
            if rect.left <= px <= rect.right and rect.top <= py <= rect.bottom:
                hit = target
                break
        if hit != self._hover_target:
            self._hover_target = hit
            self.render()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        px, py = args.position.x, args.position.y
        for rect, target, _ in self._item_hit_rects:
            if rect.left <= px <= rect.right and rect.top <= py <= rect.bottom:
                if target == "__back_btn__":
                    if self.is_back_enabled:
                        self.back_requested(EventArgs())
                elif target == "__toggle_pane__":
                    self._user_toggled_pane = True
                    self.is_pane_open = not self.is_pane_open
                elif isinstance(target, NavigationViewItem) and target.is_enabled:
                    if target.children and not target.selects_on_invoked:
                        target.is_expanded = not target.is_expanded
                        self.render()
                    else:
                        if target.children:
                            target.is_expanded = not target.is_expanded
                        self.selected_item = target
                    self.item_invoked(
                        NavigationViewItemInvokedEventArgs(
                            invoked_item=target.content,
                            invoked_item_container=target,
                        )
                    )
                break

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not self.is_enabled:
            return
        selectable = [it for _, it in self._iter_flat_menu() if isinstance(it, NavigationViewItem) and it.is_enabled and it.selects_on_invoked]
        if not selectable:
            return
        if args.key == "Down":
            idx = selectable.index(self.selected_item) + 1 if self.selected_item in selectable else 0
            self.selected_item = selectable[min(len(selectable) - 1, idx)]
            args.handled = True
        elif args.key == "Up":
            idx = selectable.index(self.selected_item) - 1 if self.selected_item in selectable else 0
            self.selected_item = selectable[max(0, idx)]
            args.handled = True

    def measure_override(self, available_size: Size) -> Size:
        pw = self._pane_width()
        hh = self._header_height()
        if self._pane_search_box is not None and self._effective_pane_open():
            self._pane_search_box.measure(Size(max(40.0, pw - 20.0), 34.0))
        if self._header_actions is not None:
            self._header_actions.measure(Size(320.0, 40.0))
        if isinstance(self.content, FrameworkElement):
            cw = max(0.0, available_size.width - pw)
            ch = max(0.0, available_size.height - hh)
            csize = self.content.measure(Size(cw, ch))
            return Size(max(400.0, pw + csize.width), max(300.0, hh + csize.height))
        return Size(640.0, 420.0)

    def arrange_override(self, final_size: Size) -> Size:
        if not self._user_toggled_pane and self.pane_display_mode == NavigationViewPaneDisplayMode.LEFT:
            should_open = final_size.width >= self.compact_mode_threshold_width
            if self.is_pane_open != should_open:
                self._local_values[NavigationView.is_pane_open_property] = should_open

        pw = self._pane_width()
        hh = self._header_height()
        if self._pane_search_box is not None:
            if self._effective_pane_open() and self.pane_display_mode != NavigationViewPaneDisplayMode.TOP:
                self._pane_search_box.arrange(Rect(10.0, 48.0, max(40.0, pw - 20.0), 34.0))
            else:
                self._pane_search_box.arrange(Rect(0.0, 0.0, 0.0, 0.0))
                if self._backend is not None and self._pane_search_box._host is not None:
                    self._backend.set_visible(self._pane_search_box._host, False)

        if self._header_actions is not None:
            act_w = min(320.0, max(80.0, self._header_actions.desired_size.width))
            self._header_actions.arrange(
                Rect(max(pw + 12.0, final_size.width - act_w - 20.0), 10.0, act_w, 34.0)
            )

        if isinstance(self.content, FrameworkElement):
            self.content.arrange(
                Rect(pw, hh, max(0.0, final_size.width - pw), max(0.0, final_size.height - hh))
            )
        return final_size

    def _fit_text(self, text: str, max_w: float, font_size: float, weight: str) -> str:
        if max_w <= 12 or not text:
            return ""
        if measure_text_with_backend(self, text, self.font_family, font_size, weight).width <= max_w:
            return text
        cur = text
        while len(cur) > 1:
            cur = cur[:-1]
            cand = cur.rstrip() + "..."
            if measure_text_with_backend(self, cand, self.font_family, font_size, weight).width <= max_w:
                return cand
        return "..."

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        self._item_hit_rects.clear()

        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        w = self.actual_width
        h = self.actual_height

        if self.pane_display_mode == NavigationViewPaneDisplayMode.TOP:
            bar_h = 44.0
            canvas.create_rectangle(0, 0, w, bar_h, fill=palette.layer, outline="", tags=("fluent",))
            canvas.create_rectangle(0, bar_h, w, h, fill=palette.background, outline="", tags=("fluent",))
            canvas.create_line(0, bar_h, w, bar_h, fill=palette.divider, tags=("fluent",))
            x = 12.0
            if self.pane_title:
                renderer.draw_text_aligned(
                    canvas, self._fit_text(self.pane_title, 150.0, 14, "semibold"), x, 0, 150.0, bar_h,
                    color=palette.text_primary, font=make_tk_font(self.font_family, 14, "semibold"),
                    h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
                )
                x += 160.0
            for item in self.menu_items:
                if not isinstance(item, NavigationViewItem):
                    continue
                iw = max(84.0, len(item.content) * 8.0 + 36.0)
                rect = Rect(x, 6.0, iw, 32.0)
                self._item_hit_rects.append((rect, item, 0))
                is_sel = item is self.selected_item
                if is_sel or item is self._hover_target:
                    renderer.draw_rounded_rect(canvas, rect.x, rect.y, rect.width, rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
                if is_sel:
                    renderer.draw_rounded_rect(canvas, rect.x + 12, rect.bottom - 3, rect.width - 24, 3, radius=1.5, fill=palette.accent, outline="")
                renderer.draw_text_aligned(
                    canvas, item.content, rect.x, rect.y, rect.width, rect.height,
                    color=palette.text_primary, font=make_tk_font(self.font_family, 13, "semibold" if is_sel else "normal"),
                )
                x += iw + 4.0
            content_x = 0.0
            content_y = bar_h
        else:
            pw = self._pane_width()
            pane_open = self._effective_pane_open()
            canvas.create_rectangle(0, 0, pw, h, fill=palette.layer, outline="", tags=("fluent",))
            canvas.create_rectangle(pw, 0, w, h, fill=palette.background, outline="", tags=("fluent",))
            canvas.create_line(pw, 0, pw, h, fill=palette.divider, tags=("fluent",))

            # Optional Back button + Hamburger toggle button
            if self.is_back_button_visible and not pane_open:
                back_rect = Rect(6.0, 8.0, 36.0, 32.0)
                self._item_hit_rects.append((back_rect, "__back_btn__", 0))
                if self._hover_target == "__back_btn__" and self.is_back_enabled:
                    renderer.draw_rounded_rect(canvas, back_rect.x, back_rect.y, back_rect.width, back_rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
                renderer.draw_vector_icon(
                    canvas, Symbol.BACK, back_rect.x + 10.0, back_rect.y + 8.0, 16.0,
                    palette.text_primary if self.is_back_enabled else palette.text_disabled,
                )
                toggle_rect = Rect(6.0, 42.0, 36.0, 32.0)
                self._item_hit_rects.append((toggle_rect, "__toggle_pane__", 0))
                if self._hover_target == "__toggle_pane__":
                    renderer.draw_rounded_rect(canvas, toggle_rect.x, toggle_rect.y, toggle_rect.width, toggle_rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
                renderer.draw_vector_icon(canvas, Symbol.MENU, toggle_rect.x + 10.0, toggle_rect.y + 8.0, 16.0, palette.text_primary)
            else:
                tx_start = 6.0
                if self.is_back_button_visible:
                    back_rect = Rect(6.0, 8.0, 34.0, 32.0)
                    self._item_hit_rects.append((back_rect, "__back_btn__", 0))
                    if self._hover_target == "__back_btn__" and self.is_back_enabled:
                        renderer.draw_rounded_rect(canvas, back_rect.x, back_rect.y, back_rect.width, back_rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
                    renderer.draw_vector_icon(
                        canvas,
                        Symbol.BACK,
                        back_rect.x + 9.0,
                        back_rect.y + 8.0,
                        16.0,
                        palette.text_primary if self.is_back_enabled else palette.text_disabled,
                    )
                    tx_start = 42.0

                toggle_rect = Rect(tx_start, 8.0, 36.0, 32.0)
                self._item_hit_rects.append((toggle_rect, "__toggle_pane__", 0))
                if self._hover_target == "__toggle_pane__":
                    renderer.draw_rounded_rect(canvas, toggle_rect.x, toggle_rect.y, toggle_rect.width, toggle_rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
                renderer.draw_vector_icon(canvas, Symbol.MENU, toggle_rect.x + 10.0, toggle_rect.y + 8.0, 16.0, palette.text_primary)

                if pane_open and self.pane_title:
                    title_x = tx_start + 40.0
                    title_max = max(20.0, pw - title_x - 12.0)
                    title_txt = self._fit_text(self.pane_title, title_max, 14, "semibold")
                    renderer.draw_text_aligned(
                        canvas, title_txt, title_x, 8.0, title_max, 32.0,
                        color=palette.text_primary, font=make_tk_font(self.font_family, 14, "semibold"),
                        h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
                    )

            # Footer reserve
            nav_geom = GeometryResolver.resolve("navigation_item")
            grp_tok = TypographyTokenResolver.resolve("navigation_group_header", self.font_family)
            row_h = nav_geom.default_height
            footer_items = list(self.footer_menu_items)
            if self.is_settings_visible:
                footer_items.append(self._settings_item)
            footer_h = len(footer_items) * (row_h + 2.0) + 16.0
            menu_top = 90.0 if (self._pane_search_box is not None and pane_open) else (80.0 if (self.is_back_button_visible and not pane_open) else 48.0)
            menu_bottom = h - footer_h

            y = menu_top - self._pane_scroll_y
            for depth, entry in self._iter_flat_menu():
                if isinstance(entry, NavigationViewItemSeparator):
                    if menu_top <= y + 4.0 <= menu_bottom:
                        canvas.create_line(12.0, y + 4.0, max(16.0, pw - 12.0), y + 4.0, fill=palette.divider, tags=("fluent",))
                    y += 10.0
                    continue
                if isinstance(entry, NavigationViewItemHeader):
                    if pane_open:
                        if menu_top <= y + 12.0 <= menu_bottom:
                            renderer.draw_text_aligned(
                                canvas, entry.content, 16.0, y + 4.0, max(0.0, pw - 24.0), 22.0,
                                color=palette.text_secondary, font=make_tk_font(grp_tok.font_family, grp_tok.font_size, grp_tok.font_weight),
                                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
                            )
                        y += 28.0
                    continue
                if y + row_h >= menu_top and y <= menu_bottom:
                    rect = Rect(6.0, y, max(32.0, pw - 12.0), row_h)
                    self._item_hit_rects.append((rect, entry, depth))
                    self._draw_pane_item(canvas, renderer, palette, rect, entry, depth, pane_open)
                y += row_h + 2.0

            # Paint footer background cap over scrolled menu
            canvas.create_rectangle(0, menu_bottom, pw, h, fill=palette.layer, outline="", tags=("fluent",))
            canvas.create_line(10.0, menu_bottom, max(12.0, pw - 10.0), menu_bottom, fill=palette.divider, tags=("fluent",))
            fy = h - 8.0
            for item in reversed(footer_items):
                fy -= row_h
                rect = Rect(6.0, fy, max(32.0, pw - 12.0), row_h)
                self._item_hit_rects.append((rect, item, 0))
                self._draw_pane_item(canvas, renderer, palette, rect, item, 0, pane_open)
                fy -= 4.0

            content_x = pw
            content_y = 0.0

        if self.header:
            act_reserve = 340.0 if self._header_actions is not None else 32.0
            hdr_max = max(80.0, w - content_x - 24.0 - act_reserve)
            renderer.draw_text_aligned(
                canvas,
                self._fit_text(str(self.header), hdr_max, 24, "semibold"),
                content_x + 24.0,
                content_y + 10.0,
                hdr_max,
                36.0,
                color=palette.text_primary,
                font=make_tk_font(self.font_family, 24, "semibold"),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

    def _draw_pane_item(
        self,
        canvas: Any,
        renderer: Any,
        palette: Any,
        rect: Rect,
        item: NavigationViewItem,
        depth: int,
        pane_open: bool,
    ) -> None:
        nav_geom = GeometryResolver.resolve("navigation_item")
        item_tok = TypographyTokenResolver.resolve("navigation_item", self.font_family)
        is_sel = item is self.selected_item
        is_hover = item is self._hover_target
        if is_sel or is_hover:
            fill = palette.subtle_fill_hover if is_sel else palette.subtle_fill_pressed
            renderer.draw_rounded_rect(canvas, rect.x, rect.y, rect.width, rect.height, radius=nav_geom.corner_radius, fill=fill, outline="")
        if is_sel:
            bar_h = min(16.0, rect.height - 12.0)
            bar_y = rect.y + (rect.height - bar_h) / 2.0
            renderer.draw_rounded_rect(
                canvas, rect.x + 2.0, bar_y, 3.0, bar_h, radius=1.5, fill=palette.accent, outline=""
            )

        indent = depth * 16.0 if pane_open else 0.0
        fg = palette.text_primary if item.is_enabled else palette.text_disabled
        if item.icon is not None:
            ix = rect.x + (10.0 if not pane_open else 12.0 + indent)
            iy = rect.y + (rect.height - nav_geom.icon_size) / 2.0
            renderer.draw_vector_icon(canvas, item.icon, ix, iy, nav_geom.icon_size, palette.accent if is_sel else fg)

        if pane_open:
            tx = rect.x + indent + ((12.0 + nav_geom.icon_size + nav_geom.icon_spacing) if item.icon is not None else 14.0)
            chev_reserve = 22.0 if item.children else 8.0
            max_tw = max(0.0, rect.right - tx - chev_reserve)
            weight = "semibold" if is_sel else item_tok.font_weight
            renderer.draw_text_aligned(
                canvas,
                self._fit_text(item.content, max_tw, item_tok.font_size, weight),
                tx,
                rect.y,
                max_tw,
                rect.height,
                color=fg,
                font=make_tk_font(item_tok.font_family, item_tok.font_size, weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )
            if item.children:
                renderer.draw_chevron(
                    canvas,
                    rect.right - 12.0,
                    rect.y + rect.height / 2.0,
                    8.0,
                    palette.text_secondary,
                    direction="up" if item.is_expanded else "down",
                )


for _attr_val in NavigationView.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = NavigationView
        DependencyProperty._registry[(NavigationView, _attr_val.name)] = _attr_val
