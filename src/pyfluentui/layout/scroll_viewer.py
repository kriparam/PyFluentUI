"""ScrollViewer container providing scrollable viewport and mousewheel support."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import ContentControl
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.utilities.geometry import Rect, ScrollBarVisibility, Size
from pyfluentui.utilities.validation import coerce_float


class ScrollViewer(ContentControl):
    """Scrollable viewport container for content exceeding available bounds."""

    horizontal_scroll_bar_visibility_property = DependencyProperty.register(
        "horizontal_scroll_bar_visibility",
        ScrollBarVisibility,
        object,
        PropertyMetadata(
            default_value=ScrollBarVisibility.DISABLED,
            coerce_value_callback=lambda _o, v: ScrollBarVisibility.coerce(v),
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    vertical_scroll_bar_visibility_property = DependencyProperty.register(
        "vertical_scroll_bar_visibility",
        ScrollBarVisibility,
        object,
        PropertyMetadata(
            default_value=ScrollBarVisibility.AUTO,
            coerce_value_callback=lambda _o, v: ScrollBarVisibility.coerce(v),
            affects_measure=True,
            affects_arrange=True,
        ),
    )
    horizontal_offset_property = DependencyProperty.register(
        "horizontal_offset",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            coerce_value_callback=lambda _o, v: max(0.0, coerce_float(v)),
            property_changed_callback=lambda o, _a: o._apply_scroll_position(),
            affects_render=True,
        ),
    )
    vertical_offset_property = DependencyProperty.register(
        "vertical_offset",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            coerce_value_callback=lambda _o, v: max(0.0, coerce_float(v)),
            property_changed_callback=lambda o, _a: o._apply_scroll_position(),
            affects_render=True,
        ),
    )
    zoom_mode_property = DependencyProperty.register(
        "zoom_mode", str, object, PropertyMetadata(default_value="disabled")
    )

    horizontal_scroll_bar_visibility: ScrollBarVisibility = horizontal_scroll_bar_visibility_property  # type: ignore[assignment]
    vertical_scroll_bar_visibility: ScrollBarVisibility = vertical_scroll_bar_visibility_property  # type: ignore[assignment]
    horizontal_offset: float = horizontal_offset_property  # type: ignore[assignment]
    vertical_offset: float = vertical_offset_property  # type: ignore[assignment]
    zoom_mode: str = zoom_mode_property  # type: ignore[assignment]

    def __init__(self, content: FrameworkElement | None = None, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        self._extent_width: float = 0.0
        self._extent_height: float = 0.0
        super().__init__(content=content, **kwargs)

    @property
    def scrollable_width(self) -> float:
        return max(0.0, self._extent_width - self.actual_width)

    @property
    def scrollable_height(self) -> float:
        return max(0.0, self._extent_height - self.actual_height)

    def scroll_to_vertical_offset(self, offset: float) -> None:
        self.vertical_offset = max(0.0, min(self.scrollable_height, float(offset)))

    def scroll_to_horizontal_offset(self, offset: float) -> None:
        self.horizontal_offset = max(0.0, min(self.scrollable_width, float(offset)))

    def _create_backend_host(self, backend: Any) -> Any:
        host = super()._create_backend_host(backend)
        if hasattr(host.native, "bind"):
            host.native.bind("<ButtonPress-1>", self._on_scrollbar_press, add="+")
            host.native.bind("<B1-Motion>", self._on_scrollbar_drag, add="+")
        return host

    def _handle_mouse_scroll(self, delta_units: float) -> bool:
        if self.scrollable_height <= 0:
            return False
        self.scroll_to_vertical_offset(self.vertical_offset + delta_units * 44.0)
        return True

    def _on_scrollbar_press(self, event: Any) -> None:
        if float(getattr(event, "x", 0)) >= self.actual_width - 14.0:
            self._jump_scrollbar_to(float(getattr(event, "y", 0)))

    def _on_scrollbar_drag(self, event: Any) -> None:
        if float(getattr(event, "x", 0)) >= self.actual_width - 28.0:
            self._jump_scrollbar_to(float(getattr(event, "y", 0)))

    def _jump_scrollbar_to(self, py: float) -> None:
        if self.scrollable_height <= 0 or self.actual_height <= 0:
            return
        ratio = max(0.0, min(1.0, py / max(1.0, self.actual_height)))
        self.scroll_to_vertical_offset(ratio * self.scrollable_height)

    def _apply_scroll_position(self) -> None:
        if self._backend is None or not isinstance(self.content, FrameworkElement) or self.content._host is None:
            return
        if self.actual_width <= 0 or self.actual_height <= 0:
            return
        can_h = self.horizontal_scroll_bar_visibility != ScrollBarVisibility.DISABLED
        can_v = self.vertical_scroll_bar_visibility != ScrollBarVisibility.DISABLED
        has_vbar = can_v and (
            self.vertical_scroll_bar_visibility == ScrollBarVisibility.VISIBLE
            or (self.vertical_scroll_bar_visibility == ScrollBarVisibility.AUTO and self._extent_height > self.actual_height)
        )
        avail_w = max(0.0, self.actual_width - (12.0 if has_vbar else 0.0))
        cw = max(avail_w, self._extent_width) if can_h else avail_w
        ch = max(self.actual_height, self._extent_height) if can_v else self.actual_height
        ox = min(self.horizontal_offset, max(0.0, cw - avail_w))
        oy = min(self.vertical_offset, max(0.0, ch - self.actual_height))
        rect = Rect(-ox, -oy, cw, ch)
        self.content._layout_rect = rect
        self._backend.set_bounds(self.content._host, rect)
        self.render()

    def measure_override(self, available_size: Size) -> Size:
        if isinstance(self.content, FrameworkElement):
            can_h = self.horizontal_scroll_bar_visibility != ScrollBarVisibility.DISABLED
            can_v = self.vertical_scroll_bar_visibility != ScrollBarVisibility.DISABLED
            cw = math.inf if can_h else available_size.width
            ch = math.inf if can_v else available_size.height
            desired = self.content.measure(Size(cw, ch))
            self._extent_width = desired.width
            self._extent_height = desired.height
            return Size(
                min(desired.width, available_size.width) if not math.isinf(available_size.width) else desired.width,
                min(desired.height, available_size.height) if not math.isinf(available_size.height) else desired.height,
            )
        return Size(0.0, 0.0)

    def arrange_override(self, final_size: Size) -> Size:
        if isinstance(self.content, FrameworkElement):
            can_h = self.horizontal_scroll_bar_visibility != ScrollBarVisibility.DISABLED
            can_v = self.vertical_scroll_bar_visibility != ScrollBarVisibility.DISABLED
            has_vbar = can_v and (
                self.vertical_scroll_bar_visibility == ScrollBarVisibility.VISIBLE
                or (self.vertical_scroll_bar_visibility == ScrollBarVisibility.AUTO and self._extent_height > final_size.height)
            )
            avail_w = max(0.0, final_size.width - (12.0 if has_vbar else 0.0))
            cw = max(avail_w, self._extent_width) if can_h else avail_w
            ch = max(final_size.height, self._extent_height) if can_v else final_size.height
            max_vx = max(0.0, cw - avail_w)
            max_vy = max(0.0, ch - final_size.height)
            ox = min(self.horizontal_offset, max_vx)
            oy = min(self.vertical_offset, max_vy)
            self.content.arrange(Rect(-ox, -oy, cw, ch))
        return final_size

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        parent_bg = resolve_parent_background(self)
        renderer.clear(canvas)
        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        # Draw overlay Fluent scrollbar thumb when content overflows vertically
        v_vis = self.vertical_scroll_bar_visibility
        if v_vis in {ScrollBarVisibility.AUTO, ScrollBarVisibility.VISIBLE} and self._extent_height > self.actual_height > 0:
            ratio = self.actual_height / self._extent_height
            thumb_h = max(28.0, self.actual_height * ratio)
            max_scroll = max(1.0, self._extent_height - self.actual_height)
            pos = (self.vertical_offset / max_scroll) * (self.actual_height - thumb_h)
            renderer.draw_rounded_rect(
                canvas,
                max(0.0, self.actual_width - 9.0),
                pos,
                6.0,
                thumb_h,
                radius=3.0,
                fill=palette.text_secondary,
                outline="",
            )


for _attr_val in ScrollViewer.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ScrollViewer
        DependencyProperty._registry[(ScrollViewer, _attr_val.name)] = _attr_val
