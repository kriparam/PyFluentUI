"""Fluent NavigationView and NavigationViewItem shell navigation controls."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import ContentControl
from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.icons.icon_registry import IconRegistry
from pyfluentui.styling.typography import make_tk_font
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


class NavigationViewItem(DependencyObject):
    """Item entry inside NavigationView menu_items or footer_menu_items."""

    def __init__(
        self,
        content: str = "",
        icon: Any = None,
        tag: Any = None,
        page_type: type[Any] | None = None,
        is_enabled: bool = True,
    ) -> None:
        super().__init__()
        self.content = content
        self.icon = icon
        self.tag = tag
        self.page_type = page_type
        self.is_enabled = is_enabled


class NavigationView(ContentControl):
    """WinUI 3-inspired NavigationView with collapsible pane, icons, header, and content."""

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
        "open_pane_length", float, object, PropertyMetadata(default_value=240.0, validate_value_callback=validate_positive, affects_arrange=True)
    )
    compact_pane_length_property = DependencyProperty.register(
        "compact_pane_length", float, object, PropertyMetadata(default_value=48.0, validate_value_callback=validate_positive, affects_arrange=True)
    )
    is_settings_visible_property = DependencyProperty.register(
        "is_settings_visible", bool, object, PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True)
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

    pane_title: str = pane_title_property  # type: ignore[assignment]
    header: Any = header_property  # type: ignore[assignment]
    is_pane_open: bool = is_pane_open_property  # type: ignore[assignment]
    pane_display_mode: NavigationViewPaneDisplayMode = pane_display_mode_property  # type: ignore[assignment]
    open_pane_length: float = open_pane_length_property  # type: ignore[assignment]
    compact_pane_length: float = compact_pane_length_property  # type: ignore[assignment]
    is_settings_visible: bool = is_settings_visible_property  # type: ignore[assignment]
    selected_item: Any = selected_item_property  # type: ignore[assignment]

    selection_changed: Event[NavigationViewSelectionChangedEventArgs] = Event()
    item_invoked: Event[NavigationViewItemInvokedEventArgs] = Event()

    def __init__(
        self,
        menu_items: list[NavigationViewItem] | None = None,
        footer_menu_items: list[NavigationViewItem] | None = None,
        **kwargs: Any,
    ) -> None:
        self.menu_items: list[NavigationViewItem] = list(menu_items) if menu_items else []
        self.footer_menu_items: list[NavigationViewItem] = list(footer_menu_items) if footer_menu_items else []
        self._settings_item = NavigationViewItem(content="Settings", icon="settings", tag="settings")
        self._item_hit_rects: list[tuple[Rect, NavigationViewItem | str]] = []
        self._hover_target: NavigationViewItem | str | None = None
        super().__init__(**kwargs)

    def _on_selected_item_changed(self, new_item: Any) -> None:
        is_settings = new_item is self._settings_item
        self.selection_changed(
            NavigationViewSelectionChangedEventArgs(
                selected_item=new_item if isinstance(new_item, NavigationViewItem) else None,
                is_settings_selected=is_settings,
            )
        )

    def add_menu_item(self, item: NavigationViewItem) -> None:
        self.menu_items.append(item)
        self.invalidate_visual()

    def _pane_width(self) -> float:
        if self.pane_display_mode == NavigationViewPaneDisplayMode.TOP:
            return 0.0
        return self.open_pane_length if self.is_pane_open else self.compact_pane_length

    def _header_height(self) -> float:
        top_bar = 44.0 if self.pane_display_mode == NavigationViewPaneDisplayMode.TOP else 0.0
        hdr = 48.0 if self.header else 0.0
        return top_bar + hdr

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<Motion>", self._on_pointer_move, add="+")
        return host

    def _on_pointer_move(self, ev: Any) -> None:
        px, py = float(ev.x), float(ev.y)
        hit: NavigationViewItem | str | None = None
        for rect, target in self._item_hit_rects:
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
        for rect, target in self._item_hit_rects:
            if rect.left <= px <= rect.right and rect.top <= py <= rect.bottom:
                if target == "__toggle_pane__":
                    self.is_pane_open = not self.is_pane_open
                elif isinstance(target, NavigationViewItem) and target.is_enabled:
                    self.selected_item = target
                    self.item_invoked(
                        NavigationViewItemInvokedEventArgs(
                            invoked_item=target.content,
                            invoked_item_container=target,
                        )
                    )
                break

    def measure_override(self, available_size: Size) -> Size:
        pw = self._pane_width()
        hh = self._header_height()
        if isinstance(self.content, FrameworkElement):
            cw = max(0.0, available_size.width - pw)
            ch = max(0.0, available_size.height - hh)
            csize = self.content.measure(Size(cw, ch))
            return Size(max(400.0, pw + csize.width), max(300.0, hh + csize.height))
        return Size(640.0, 420.0)

    def arrange_override(self, final_size: Size) -> Size:
        pw = self._pane_width()
        hh = self._header_height()
        if isinstance(self.content, FrameworkElement):
            self.content.arrange(
                Rect(pw, hh, max(0.0, final_size.width - pw), max(0.0, final_size.height - hh))
            )
        return final_size

    def _resolve_icon_glyph(self, icon: Any) -> str:
        if icon is None:
            return ""
        if isinstance(icon, str):
            return IconRegistry.instance().get_glyph(icon, icon if len(icon) <= 2 else "•")
        sym = getattr(icon, "symbol", None)
        if sym is not None:
            return IconRegistry.instance().get_glyph(sym)
        glyph = getattr(icon, "glyph", None)
        if glyph is not None:
            return str(glyph)
        return "•"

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
            # Top navigation strip
            bar_h = 44.0
            canvas.create_rectangle(0, 0, w, bar_h, fill=palette.layer, outline="", tags=("fluent",))
            canvas.create_line(0, bar_h, w, bar_h, fill=palette.divider, tags=("fluent",))
            x = 12.0
            if self.pane_title:
                renderer.draw_text_aligned(
                    canvas, self.pane_title, x, 0, 140.0, bar_h,
                    color=palette.text_primary, font=make_tk_font(self.font_family, 14, "semibold"),
                    h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
                )
                x += 148.0
            for item in self.menu_items:
                iw = max(84.0, len(item.content) * 8.0 + 36.0)
                rect = Rect(x, 6.0, iw, 32.0)
                self._item_hit_rects.append((rect, item))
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
            # Pane surface + content surface
            canvas.create_rectangle(0, 0, pw, h, fill=palette.layer, outline="", tags=("fluent",))
            canvas.create_rectangle(pw, 0, w, h, fill=palette.layer_alt, outline="", tags=("fluent",))
            canvas.create_line(pw, 0, pw, h, fill=palette.divider, tags=("fluent",))

            # Hamburger toggle button
            toggle_rect = Rect(4.0, 6.0, 40.0, 34.0)
            self._item_hit_rects.append((toggle_rect, "__toggle_pane__"))
            if self._hover_target == "__toggle_pane__":
                renderer.draw_rounded_rect(canvas, toggle_rect.x, toggle_rect.y, toggle_rect.width, toggle_rect.height, radius=4.0, fill=palette.subtle_fill_hover, outline="")
            renderer.draw_text_aligned(
                canvas, "☰", toggle_rect.x, toggle_rect.y, toggle_rect.width, toggle_rect.height,
                color=palette.text_primary, font=make_tk_font(self.font_family, 14, "normal"),
            )

            if self.is_pane_open and self.pane_title:
                renderer.draw_text_aligned(
                    canvas, self.pane_title, 48.0, 6.0, max(0.0, pw - 56.0), 34.0,
                    color=palette.text_primary, font=make_tk_font(self.font_family, 14, "semibold"),
                    h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
                )

            y = 48.0
            row_h = 36.0
            for item in self.menu_items:
                rect = Rect(4.0, y, max(32.0, pw - 8.0), row_h)
                self._item_hit_rects.append((rect, item))
                self._draw_pane_item(canvas, renderer, palette, rect, item)
                y += row_h + 2.0

            # Footer items from bottom up
            footer_items = list(self.footer_menu_items)
            if self.is_settings_visible:
                footer_items.append(self._settings_item)
            fy = h - 8.0
            for item in reversed(footer_items):
                fy -= row_h
                rect = Rect(4.0, fy, max(32.0, pw - 8.0), row_h)
                self._item_hit_rects.append((rect, item))
                self._draw_pane_item(canvas, renderer, palette, rect, item)
                fy -= 2.0

            content_x = pw
            content_y = 0.0

        if self.header:
            renderer.draw_text_aligned(
                canvas, str(self.header), content_x + 24.0, content_y + 8.0,
                max(0.0, w - content_x - 48.0), 36.0,
                color=palette.text_primary, font=make_tk_font(self.font_family, 22, "semibold"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )

    def _draw_pane_item(self, canvas: Any, renderer: Any, palette: Any, rect: Rect, item: NavigationViewItem) -> None:
        is_sel = item is self.selected_item
        is_hover = item is self._hover_target
        if is_sel or is_hover:
            fill = palette.subtle_fill_hover if is_sel else palette.subtle_fill_pressed
            renderer.draw_rounded_rect(canvas, rect.x, rect.y, rect.width, rect.height, radius=4.0, fill=fill, outline="")
        if is_sel:
            renderer.draw_rounded_rect(canvas, rect.x + 2.0, rect.y + 9.0, 3.0, rect.height - 18.0, radius=1.5, fill=palette.accent, outline="")
        glyph = self._resolve_icon_glyph(item.icon)
        fg = palette.text_primary if item.is_enabled else palette.text_disabled
        if glyph:
            renderer.draw_text_aligned(
                canvas, glyph, rect.x + 6.0, rect.y, 28.0, rect.height,
                color=fg, font=make_tk_font(self.font_family, 13, "normal"),
            )
        if self.is_pane_open:
            tx = rect.x + (38.0 if glyph else 14.0)
            renderer.draw_text_aligned(
                canvas, item.content, tx, rect.y, max(0.0, rect.width - (tx - rect.x) - 8.0), rect.height,
                color=fg, font=make_tk_font(self.font_family, 13, "semibold" if is_sel else "normal"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )


for _attr_val in NavigationView.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = NavigationView
        DependencyProperty._registry[(NavigationView, _attr_val.name)] = _attr_val
