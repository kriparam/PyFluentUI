"""Fluent CheckBox control supporting two-state and three-state selection."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import (
    execute_bound_command,
    measure_text_with_backend,
    resolve_parent_background,
    sync_command_can_execute,
    update_command_subscription,
)
from pyfluentui.core.control import Control, VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, Thickness, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool


class CheckBox(Control):
    """Fluent CheckBox control with checked, unchecked, and indeterminate states."""

    content_property = DependencyProperty.register(
        "content", Any, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    is_checked_property = DependencyProperty.register(
        "is_checked",
        Any,
        object,
        PropertyMetadata(
            default_value=False,
            property_changed_callback=lambda o, a: o._on_checked_changed(a.new_value),
            affects_render=True,
        ),
    )
    is_three_state_property = DependencyProperty.register(
        "is_three_state",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    command_property = DependencyProperty.register(
        "command",
        Any,
        object,
        PropertyMetadata(default_value=None, property_changed_callback=lambda o, a: update_command_subscription(o, a.old_value, a.new_value)),
    )
    command_parameter_property = DependencyProperty.register(
        "command_parameter",
        Any,
        object,
        PropertyMetadata(default_value=None, property_changed_callback=lambda o, _a: sync_command_can_execute(o)),
    )

    content: Any = content_property  # type: ignore[assignment]
    is_checked: bool | None = is_checked_property  # type: ignore[assignment]
    is_three_state: bool = is_three_state_property  # type: ignore[assignment]
    command: Any = command_property  # type: ignore[assignment]
    command_parameter: Any = command_parameter_property  # type: ignore[assignment]

    checked: Event[RoutedEventArgs] = Event()
    unchecked: Event[RoutedEventArgs] = Event()
    indeterminate: Event[RoutedEventArgs] = Event()
    click: Event[RoutedEventArgs] = Event()

    def __init__(self, content: Any = "", is_checked: bool | None = False, **kwargs: Any) -> None:
        if "padding" not in kwargs:
            kwargs["padding"] = Thickness(0.0, 4.0, 4.0, 4.0)
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        super().__init__(content=content, is_checked=is_checked, **kwargs)

    def _on_checked_changed(self, new_val: Any) -> None:
        args = RoutedEventArgs(source=self, original_source=self)
        if new_val is True:
            self.checked(args)
        elif new_val is None:
            self.indeterminate(args)
        else:
            self.unchecked(args)

    def toggle(self) -> None:
        if not self.is_enabled:
            return
        if self.is_three_state:
            if self.is_checked is False:
                self.is_checked = True
            elif self.is_checked is True:
                self.is_checked = None
            else:
                self.is_checked = False
        else:
            self.is_checked = not bool(self.is_checked)
        self.click(RoutedEventArgs(source=self, original_source=self))
        execute_bound_command(self)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self.toggle()

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not args.handled and self.is_enabled and args.key in {"space", "Return"}:
            args.handled = True
            self.toggle()

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("check_box")
        text = "" if self.content is None else str(self.content)
        pad = self.padding
        box_size = geom.indicator_size
        if not text:
            return Size(box_size + pad.horizontal, max(geom.default_height, box_size + pad.vertical))
        ts = measure_text_with_backend(self, text, self.font_family, self.font_size, self.font_weight)
        return Size(box_size + geom.icon_spacing + ts.width + pad.horizontal + 2.0, max(geom.default_height, ts.height + pad.vertical))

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

        geom = GeometryResolver.resolve("check_box")
        state = self.current_visual_state
        box = geom.indicator_size
        bx = 2.0
        by = max(2.0, (self.actual_height - box) / 2.0)
        active = self.is_checked is True or self.is_checked is None
        usable_w = max(1.0, self.actual_width - 1.0)
        usable_h = max(1.0, self.actual_height - 1.0)

        if not self.is_enabled:
            box_fill = palette.accent_disabled if active else palette.control_fill_disabled
            box_border = palette.border
            glyph_color = palette.text_on_accent
            text_fg = palette.text_disabled
        elif active:
            if state == VisualState.PRESSED:
                box_fill = palette.accent_pressed
            elif state == VisualState.POINTER_OVER:
                box_fill = palette.accent_hover
            else:
                box_fill = palette.accent
            box_border = box_fill
            glyph_color = palette.text_on_accent
            text_fg = resolve_brush_color(self.foreground, palette.text_primary)
        else:
            if state == VisualState.PRESSED:
                box_fill = palette.control_fill_tertiary
            elif state == VisualState.POINTER_OVER:
                box_fill = palette.control_fill_secondary
            else:
                box_fill = palette.control_fill
            box_border = palette.input_bottom_border
            glyph_color = palette.text_on_accent
            text_fg = resolve_brush_color(self.foreground, palette.text_primary)

        if self.is_focused:
            renderer.draw_rounded_rect(
                canvas, 0.5, 0.5, usable_w - 1.0, usable_h - 1.0,
                radius=4.0, fill="", outline=palette.focus_stroke, outline_width=1.5,
            )

        renderer.draw_rounded_rect(
            canvas, bx, by, box, box,
            radius=geom.corner_radius,
            fill=box_fill,
            outline=box_border,
            outline_width=1.0 if active else geom.border_thickness.left,
        )

        if self.is_checked is True:
            renderer.draw_checkmark(canvas, bx + box / 2.0, by + box / 2.0, box * 0.68, glyph_color, width=2.0)
        elif self.is_checked is None:
            canvas.create_line(
                bx + 5.0, by + box / 2.0, bx + box - 5.0, by + box / 2.0,
                fill=glyph_color, width=2.0, capstyle="round", tags=("fluent",),
            )

        text = "" if self.content is None else str(self.content)
        if text:
            renderer.draw_text_aligned(
                canvas,
                text=text,
                x=bx + box + geom.icon_spacing,
                y=0.0,
                width=max(0.0, usable_w - (bx + box + geom.icon_spacing + 2.0)),
                height=self.actual_height,
                color=text_fg,
                font=make_tk_font(self.font_family, self.font_size, self.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )


for _attr_val in CheckBox.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = CheckBox
        DependencyProperty._registry[(CheckBox, _attr_val.name)] = _attr_val
