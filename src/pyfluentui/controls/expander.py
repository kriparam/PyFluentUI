"""Fluent Expander collapsible card container control."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import ContentControl, VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import CornerRadius, HorizontalAlignment, Rect, Size, Thickness, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool


class Expander(ContentControl):
    """Fluent collapsible card with header toggle and expandable content."""

    header_property = DependencyProperty.register(
        "header", Any, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    is_expanded_property = DependencyProperty.register(
        "is_expanded",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_expanded_changed(a.new_value),
            affects_measure=True,
            affects_arrange=True,
            affects_render=True,
        ),
    )

    header: Any = header_property  # type: ignore[assignment]
    is_expanded: bool = is_expanded_property  # type: ignore[assignment]

    expanding: Event[EventArgs] = Event()
    collapsed: Event[EventArgs] = Event()

    HEADER_HEIGHT = 44.0

    def __init__(self, header: Any = "", content: Any = None, is_expanded: bool = False, **kwargs: Any) -> None:
        if "padding" not in kwargs:
            kwargs["padding"] = Thickness(12.0, 10.0, 12.0, 12.0)
        if "corner_radius" not in kwargs:
            kwargs["corner_radius"] = CornerRadius(4.0)
        super().__init__(header=header, content=content, is_expanded=is_expanded, **kwargs)

    def _on_expanded_changed(self, expanded: bool) -> None:
        if expanded:
            self.expanding(EventArgs())
        else:
            self.collapsed(EventArgs())

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            if args is None or args.position.y <= self.HEADER_HEIGHT:
                self.is_expanded = not self.is_expanded

    def measure_override(self, available_size: Size) -> Size:
        if not self.is_expanded or not isinstance(self.content, FrameworkElement):
            return Size(260.0, self.HEADER_HEIGHT)
        pad = self.padding
        inner = self.content.measure(
            Size(max(0.0, available_size.width - pad.horizontal), max(0.0, available_size.height - self.HEADER_HEIGHT - pad.vertical))
        )
        return Size(max(260.0, inner.width + pad.horizontal), self.HEADER_HEIGHT + inner.height + pad.vertical)

    def arrange_override(self, final_size: Size) -> Size:
        if isinstance(self.content, FrameworkElement):
            if self.is_expanded:
                pad = self.padding
                self.content.arrange(
                    Rect(
                        pad.left,
                        self.HEADER_HEIGHT + pad.top,
                        max(0.0, final_size.width - pad.horizontal),
                        max(0.0, final_size.height - self.HEADER_HEIGHT - pad.vertical),
                    )
                )
            else:
                self.content.arrange(Rect(0.0, 0.0, 0.0, 0.0))
                if self._backend is not None and self.content._host is not None:
                    self._backend.set_visible(self.content._host, False)
        return final_size

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        hdr_fill = palette.card_background
        if self.current_visual_state == VisualState.POINTER_OVER:
            hdr_fill = palette.control_fill_secondary

        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=self.corner_radius, fill=palette.layer if self.is_expanded else hdr_fill,
            outline=palette.card_border, outline_width=1.0,
        )
        if self.is_expanded:
            renderer.draw_rounded_rect(
                canvas, 0.0, 0.0, self.actual_width, self.HEADER_HEIGHT,
                radius=self.corner_radius, fill=hdr_fill, outline=palette.card_border, outline_width=1.0,
            )

        renderer.draw_text_aligned(
            canvas,
            text="" if self.header is None else str(self.header),
            x=14.0,
            y=0.0,
            width=max(0.0, self.actual_width - 48.0),
            height=self.HEADER_HEIGHT,
            color=palette.text_primary if self.is_enabled else palette.text_disabled,
            font=make_tk_font(self.font_family, self.font_size, "semibold"),
            h_align=HorizontalAlignment.LEFT,
            v_align=VerticalAlignment.CENTER,
        )
        renderer.draw_chevron(
            canvas,
            cx=self.actual_width - 20.0,
            cy=self.HEADER_HEIGHT / 2.0,
            size=10.0,
            color=palette.text_secondary,
            direction="up" if self.is_expanded else "down",
        )


for _attr_val in Expander.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Expander
        DependencyProperty._registry[(Expander, _attr_val.name)] = _attr_val
