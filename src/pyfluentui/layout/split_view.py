"""Fluent SplitView layout container with collapsible pane and display modes."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement, Visibility
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import CancelEventArgs, EventArgs
from pyfluentui.layout.panel import Panel
from pyfluentui.styling.brushes import Brush, coerce_brush, resolve_brush_color
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.utilities.geometry import Rect, Size
from pyfluentui.utilities.validation import coerce_bool, coerce_float, validate_positive


class SplitViewDisplayMode(str, Enum):
    """Display behavior of the SplitView pane relative to its content."""

    OVERLAY = "overlay"
    INLINE = "inline"
    COMPACT_OVERLAY = "compact_overlay"
    COMPACT_INLINE = "compact_inline"

    @classmethod
    def coerce(cls, value: SplitViewDisplayMode | str) -> SplitViewDisplayMode:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower().replace("-", "").replace("_", "")
            for m in cls:
                if m.value.replace("_", "") == norm or m.name.lower().replace("_", "") == norm:
                    return m
        raise ValueError(f"Invalid SplitViewDisplayMode: {value!r}")


class SplitViewPanePlacement(str, Enum):
    """Side on which the SplitView pane appears."""

    LEFT = "left"
    RIGHT = "right"

    @classmethod
    def coerce(cls, value: SplitViewPanePlacement | str) -> SplitViewPanePlacement:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for m in cls:
                if m.value == norm or m.name.lower() == norm:
                    return m
        raise ValueError(f"Invalid SplitViewPanePlacement: {value!r}")


class SplitView(Panel):
    """Container with a collapsible navigation/secondary pane and primary content."""

    is_pane_open_property = DependencyProperty.register(
        "is_pane_open",
        bool,
        object,
        PropertyMetadata(
            default_value=True,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_pane_open_changed(a.new_value),
            affects_measure=True,
            affects_arrange=True,
            affects_render=True,
        ),
    )
    display_mode_property = DependencyProperty.register(
        "display_mode",
        SplitViewDisplayMode,
        object,
        PropertyMetadata(
            default_value=SplitViewDisplayMode.INLINE,
            coerce_value_callback=lambda _o, v: SplitViewDisplayMode.coerce(v),
            affects_measure=True,
            affects_arrange=True,
            affects_render=True,
        ),
    )
    pane_placement_property = DependencyProperty.register(
        "pane_placement",
        SplitViewPanePlacement,
        object,
        PropertyMetadata(
            default_value=SplitViewPanePlacement.LEFT,
            coerce_value_callback=lambda _o, v: SplitViewPanePlacement.coerce(v),
            affects_measure=True,
            affects_arrange=True,
            affects_render=True,
        ),
    )
    open_pane_length_property = DependencyProperty.register(
        "open_pane_length",
        float,
        object,
        PropertyMetadata(
            default_value=220.0,
            coerce_value_callback=lambda _o, v: coerce_float(v),
            validate_value_callback=validate_positive,
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    compact_pane_length_property = DependencyProperty.register(
        "compact_pane_length",
        float,
        object,
        PropertyMetadata(
            default_value=48.0,
            coerce_value_callback=lambda _o, v: coerce_float(v),
            validate_value_callback=validate_positive,
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    pane_background_property = DependencyProperty.register(
        "pane_background",
        Brush,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_brush(v),
            affects_render=True,
        ),
    )

    is_pane_open: bool = is_pane_open_property  # type: ignore[assignment]
    display_mode: SplitViewDisplayMode = display_mode_property  # type: ignore[assignment]
    pane_placement: SplitViewPanePlacement = pane_placement_property  # type: ignore[assignment]
    open_pane_length: float = open_pane_length_property  # type: ignore[assignment]
    compact_pane_length: float = compact_pane_length_property  # type: ignore[assignment]
    pane_background: Brush | None = pane_background_property  # type: ignore[assignment]

    pane_opened: Event[EventArgs] = Event()
    pane_closing: Event[CancelEventArgs] = Event()
    pane_closed: Event[EventArgs] = Event()

    def __init__(
        self,
        pane: FrameworkElement | None = None,
        content: FrameworkElement | None = None,
        **kwargs: Any,
    ) -> None:
        self._pane: FrameworkElement | None = pane
        self._content_el: FrameworkElement | None = content
        super().__init__(**kwargs)
        self._sync_children()

    @property
    def pane(self) -> FrameworkElement | None:
        return self._pane

    @pane.setter
    def pane(self, value: FrameworkElement | None) -> None:
        if self._pane is value:
            return
        self._pane = value
        self._sync_children()

    @property
    def content(self) -> FrameworkElement | None:
        return self._content_el

    @content.setter
    def content(self, value: FrameworkElement | None) -> None:
        if self._content_el is value:
            return
        self._content_el = value
        self._sync_children()

    def _sync_children(self) -> None:
        self.clear_children()
        if self._content_el is not None:
            self.add_child(self._content_el)
        if self._pane is not None:
            self.add_child(self._pane)
        self.invalidate_measure()
        self.invalidate_arrange()

    def _on_pane_open_changed(self, is_open: bool) -> None:
        if is_open:
            self.pane_opened(EventArgs())
        else:
            args = CancelEventArgs()
            self.pane_closing(args)
            if args.cancel:
                self.is_pane_open = True
                return
            self.pane_closed(EventArgs())

    def _pane_layout_widths(self) -> tuple[float, float]:
        """Return (reserved_content_inset, actual_pane_width)."""
        mode = self.display_mode
        if self.is_pane_open:
            if mode in {SplitViewDisplayMode.INLINE, SplitViewDisplayMode.COMPACT_INLINE}:
                return self.open_pane_length, self.open_pane_length
            if mode == SplitViewDisplayMode.COMPACT_OVERLAY:
                return self.compact_pane_length, self.open_pane_length
            return 0.0, self.open_pane_length
        if mode in {SplitViewDisplayMode.COMPACT_INLINE, SplitViewDisplayMode.COMPACT_OVERLAY}:
            return self.compact_pane_length, self.compact_pane_length
        return 0.0, 0.0

    def measure_override(self, available_size: Size) -> Size:
        reserved, pane_w = self._pane_layout_widths()
        inner_w = max(0.0, available_size.width - reserved)
        content_sz = Size(0.0, 0.0)
        pane_sz = Size(0.0, 0.0)
        if self._content_el is not None:
            content_sz = self._content_el.measure(Size(inner_w, available_size.height))
        if self._pane is not None and pane_w > 0:
            pane_sz = self._pane.measure(Size(pane_w, available_size.height))
        return Size(reserved + content_sz.width, max(content_sz.height, pane_sz.height, 120.0))

    def arrange_override(self, final_size: Size) -> Size:
        reserved, pane_w = self._pane_layout_widths()
        is_right = self.pane_placement == SplitViewPanePlacement.RIGHT

        if self._content_el is not None:
            cx = 0.0 if is_right else reserved
            cw = max(0.0, final_size.width - reserved)
            self._content_el.arrange(Rect(cx, 0.0, cw, final_size.height), ignore_explicit_size=True)

        if self._pane is not None:
            if pane_w <= 0:
                self._pane.visibility = Visibility.COLLAPSED
            else:
                self._pane.visibility = Visibility.VISIBLE
                px = max(0.0, final_size.width - pane_w) if is_right else 0.0
                self._pane.arrange(Rect(px, 0.0, pane_w, final_size.height), ignore_explicit_size=True)
                pane_host = getattr(self._pane, "_host", None)
                if pane_host is not None and hasattr(pane_host.native, "lift"):
                    try:
                        pane_host.native.lift()
                    except Exception:
                        pass
        return final_size

    def render_control(self, backend: Any, host: Any) -> None:
        super().render_control(backend, host)
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = ThemeManager.instance().palette
        _, pane_w = self._pane_layout_widths()
        if pane_w > 0 and self.actual_width > 0 and self.actual_height > 0:
            pane_bg = resolve_brush_color(self.pane_background, palette.nav_background)
            is_right = self.pane_placement == SplitViewPanePlacement.RIGHT
            px = max(0.0, self.actual_width - pane_w) if is_right else 0.0
            canvas.create_rectangle(px, 0.0, px + pane_w, self.actual_height, fill=pane_bg, outline="", tags=("fluent",))
            div_x = px if is_right else px + pane_w - 1.0
            canvas.create_line(div_x, 0.0, div_x, self.actual_height, fill=palette.divider, width=1.0, tags=("fluent",))


for _attr_val in SplitView.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = SplitView
        DependencyProperty._registry[(SplitView, _attr_val.name)] = _attr_val
