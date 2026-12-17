"""Fluent RadioButton control with mutually exclusive GroupName coordination."""

from __future__ import annotations

from typing import Any, ClassVar
from weakref import WeakSet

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


class RadioButton(Control):
    """Fluent RadioButton with automatic mutual exclusion by GroupName or parent container."""

    _all_instances: ClassVar[WeakSet[RadioButton]] = WeakSet()

    content_property = DependencyProperty.register(
        "content", Any, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    group_name_property = DependencyProperty.register(
        "group_name", str, object, PropertyMetadata(default_value="")
    )
    is_checked_property = DependencyProperty.register(
        "is_checked",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_checked_changed(a.new_value),
            affects_render=True,
        ),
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
    group_name: str = group_name_property  # type: ignore[assignment]
    is_checked: bool = is_checked_property  # type: ignore[assignment]
    command: Any = command_property  # type: ignore[assignment]
    command_parameter: Any = command_parameter_property  # type: ignore[assignment]

    checked: Event[RoutedEventArgs] = Event()
    unchecked: Event[RoutedEventArgs] = Event()

    def __init__(
        self,
        content: Any = "",
        group_name: str = "",
        is_checked: bool = False,
        **kwargs: Any,
    ) -> None:
        if "padding" not in kwargs:
            kwargs["padding"] = Thickness(0.0, 4.0, 4.0, 4.0)
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        RadioButton._all_instances.add(self)
        super().__init__(content=content, group_name=group_name, is_checked=is_checked, **kwargs)

    def _on_checked_changed(self, new_val: bool) -> None:
        args = RoutedEventArgs(source=self, original_source=self)
        if new_val:
            self._uncheck_siblings()
            self.checked(args)
        else:
            self.unchecked(args)

    def _uncheck_siblings(self) -> None:
        for rb in list(RadioButton._all_instances):
            if rb is self or not rb.is_checked:
                continue
            if self.group_name:
                if rb.group_name == self.group_name:
                    rb.is_checked = False
            elif rb.parent is not None and rb.parent is self.parent and not rb.group_name:
                rb.is_checked = False

    def select(self) -> None:
        if self.is_enabled and not self.is_checked:
            self.is_checked = True
            execute_bound_command(self)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self.select()

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not args.handled and self.is_enabled and args.key in {"space", "Return"}:
            args.handled = True
            self.select()

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("radio_button")
        text = "" if self.content is None else str(self.content)
        pad = self.padding
        circle = geom.indicator_size
        if not text:
            return Size(circle + pad.horizontal, max(geom.default_height, circle + pad.vertical))
        ts = measure_text_with_backend(self, text, self.font_family, self.font_size, self.font_weight)
        return Size(circle + geom.icon_spacing + ts.width + pad.horizontal + 2.0, max(geom.default_height, ts.height + pad.vertical))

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

        geom = GeometryResolver.resolve("radio_button")
        state = self.current_visual_state
        r = geom.indicator_size / 2.0
        cx = 2.0 + r
        cy = self.actual_height / 2.0
        usable_w = max(1.0, self.actual_width - 1.0)
        usable_h = max(1.0, self.actual_height - 1.0)

        if not self.is_enabled:
            ring_fill = palette.accent_disabled if self.is_checked else palette.control_fill_disabled
            ring_outline = palette.border
            dot_fill = palette.text_on_accent
            text_fg = palette.text_disabled
        elif self.is_checked:
            ring_fill = palette.accent_pressed if state == VisualState.PRESSED else (
                palette.accent_hover if state == VisualState.POINTER_OVER else palette.accent
            )
            ring_outline = ring_fill
            dot_fill = palette.text_on_accent
            text_fg = resolve_brush_color(self.foreground, palette.text_primary)
        else:
            ring_fill = palette.control_fill_secondary if state == VisualState.POINTER_OVER else palette.control_fill
            ring_outline = palette.input_bottom_border
            dot_fill = ""
            text_fg = resolve_brush_color(self.foreground, palette.text_primary)

        if self.is_focused:
            renderer.draw_rounded_rect(
                canvas, 0.5, 0.5, usable_w - 1.0, usable_h - 1.0,
                radius=4.0, fill="", outline=palette.focus_stroke, outline_width=1.5,
            )

        canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=ring_fill, outline=ring_outline, width=1.0 if self.is_checked else geom.border_thickness.left, tags=("fluent",),
        )
        if self.is_checked and dot_fill:
            dr = 4.0 if state == VisualState.PRESSED else (6.0 if state == VisualState.POINTER_OVER else 5.0)
            canvas.create_oval(
                cx - dr, cy - dr, cx + dr, cy + dr,
                fill=dot_fill, outline="", tags=("fluent",),
            )

        text = "" if self.content is None else str(self.content)
        if text:
            renderer.draw_text_aligned(
                canvas,
                text=text,
                x=cx + r + geom.icon_spacing,
                y=0.0,
                width=max(0.0, usable_w - (cx + r + geom.icon_spacing + 2.0)),
                height=self.actual_height,
                color=text_fg,
                font=make_tk_font(self.font_family, self.font_size, self.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )


for _attr_val in RadioButton.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = RadioButton
        DependencyProperty._registry[(RadioButton, _attr_val.name)] = _attr_val
