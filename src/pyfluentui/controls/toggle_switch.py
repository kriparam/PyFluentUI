"""Fluent ToggleSwitch control with pill track, animated knob, header, and state labels."""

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
from pyfluentui.rendering import AnimationManager
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool


class ToggleSwitch(Control):
    """Fluent ToggleSwitch control with On/Off states and header support."""

    header_property = DependencyProperty.register(
        "header", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    on_content_property = DependencyProperty.register(
        "on_content", Any, object, PropertyMetadata(default_value="On", affects_measure=True, affects_render=True)
    )
    off_content_property = DependencyProperty.register(
        "off_content", Any, object, PropertyMetadata(default_value="Off", affects_measure=True, affects_render=True)
    )
    is_on_property = DependencyProperty.register(
        "is_on",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_is_on_changed(a.new_value),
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

    header: str = header_property  # type: ignore[assignment]
    on_content: Any = on_content_property  # type: ignore[assignment]
    off_content: Any = off_content_property  # type: ignore[assignment]
    is_on: bool = is_on_property  # type: ignore[assignment]
    command: Any = command_property  # type: ignore[assignment]
    command_parameter: Any = command_parameter_property  # type: ignore[assignment]

    toggled: Event[RoutedEventArgs] = Event()

    def __init__(
        self,
        header: str = "",
        is_on: bool = False,
        on_content: Any = "On",
        off_content: Any = "Off",
        **kwargs: Any,
    ) -> None:
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._knob_pos: float = 1.0 if is_on else 0.0
        self._anim_mgr = AnimationManager()
        super().__init__(
            header=header,
            is_on=is_on,
            on_content=on_content,
            off_content=off_content,
            **kwargs,
        )

    def _on_is_on_changed(self, new_val: bool) -> None:
        target = 1.0 if new_val else 0.0
        if self._backend is not None and self._host is not None:
            start = self._knob_pos
            self._anim_mgr.start(
                "knob",
                duration_ms=120,
                on_frame=lambda p: self._update_knob(start + (target - start) * p),
                scheduler=self._backend.invoke_after,
            )
        else:
            self._knob_pos = target
        self.toggled(RoutedEventArgs(source=self, original_source=self))

    def _update_knob(self, pos: float) -> None:
        self._knob_pos = pos
        if self._backend is not None and self._host is not None:
            self.render()

    def toggle(self) -> None:
        if self.is_enabled:
            self.is_on = not self.is_on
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
        geom = GeometryResolver.resolve("toggle_switch")
        header_h = 22.0 if self.header else 0.0
        label = str(self.on_content if self.is_on else self.off_content)
        max_lbl_w = max(
            measure_text_with_backend(self, str(self.on_content), self.font_family, self.font_size, self.font_weight).width,
            measure_text_with_backend(self, str(self.off_content), self.font_family, self.font_size, self.font_weight).width,
        )
        hdr_w = (
            measure_text_with_backend(self, self.header, self.font_family, self.font_size, self.font_weight).width
            if self.header
            else 0.0
        )
        w = max(geom.indicator_size + (geom.icon_spacing + max_lbl_w if label else 0.0), hdr_w)
        return Size(w + 6.0, header_h + geom.default_height)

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

        geom = GeometryResolver.resolve("toggle_switch")
        header_h = 22.0 if self.header else 0.0
        usable_w = max(1.0, self.actual_width - 1.0)
        if self.header:
            hdr_tok = TypographyTokenResolver.resolve("toggle_switch", self.font_family)
            renderer.draw_text_aligned(
                canvas,
                text=self.header,
                x=0,
                y=0,
                width=usable_w,
                height=header_h - 2,
                color=palette.text_primary if self.is_enabled else palette.text_disabled,
                font=make_tk_font(hdr_tok.font_family, hdr_tok.font_size, hdr_tok.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

        pill_w = geom.indicator_size
        pill_h = geom.track_height
        px = 2.0
        py = header_h + max(2.0, (self.actual_height - header_h - pill_h) / 2.0)
        state = self.current_visual_state

        if not self.is_enabled:
            track_fill = palette.accent_disabled if self.is_on else palette.control_fill_disabled
            track_border = palette.border
            knob_fill = palette.text_on_accent if self.is_on else palette.text_disabled
            text_fg = palette.text_disabled
        elif self.is_on:
            track_fill = palette.accent_pressed if state == VisualState.PRESSED else (
                palette.accent_hover if state == VisualState.POINTER_OVER else palette.accent
            )
            track_border = track_fill
            knob_fill = palette.text_on_accent
            text_fg = resolve_brush_color(self.foreground, palette.text_primary)
        else:
            track_fill = palette.control_fill_tertiary if state == VisualState.PRESSED else (
                palette.control_fill_secondary if state == VisualState.POINTER_OVER else palette.control_fill
            )
            track_border = palette.input_bottom_border
            knob_fill = palette.text_secondary
            text_fg = resolve_brush_color(self.foreground, palette.text_primary)

        if self.is_focused:
            renderer.draw_rounded_rect(
                canvas, 0.5, header_h + 0.5, usable_w - 1.0, max(20.0, self.actual_height - header_h - 2.0),
                radius=4.0, fill="", outline=palette.focus_stroke, outline_width=1.5,
            )

        renderer.draw_pill(
            canvas, px, py, pill_w, pill_h, fill=track_fill, outline=track_border, outline_width=1.0
        )

        # WinUI 3 thumb morphing: Normal 12x12, Hover 14x14, Pressed 17x12 pill
        knob_h = 14.0 if state == VisualState.POINTER_OVER else 12.0
        knob_w = 17.0 if state == VisualState.PRESSED else knob_h
        min_x = px + 4.0
        max_x = px + pill_w - 4.0 - knob_w
        kx = min_x + (max_x - min_x) * self._knob_pos
        ky = py + (pill_h - knob_h) / 2.0
        renderer.draw_pill(canvas, kx, ky, knob_w, knob_h, fill=knob_fill, outline="")

        lbl = self.on_content if self.is_on else self.off_content
        if lbl is not None and str(lbl):
            renderer.draw_text_aligned(
                canvas,
                text=str(lbl),
                x=px + pill_w + geom.icon_spacing,
                y=header_h,
                width=max(0.0, usable_w - (px + pill_w + geom.icon_spacing + 2.0)),
                height=max(0.0, self.actual_height - header_h),
                color=text_fg,
                font=make_tk_font(self.font_family, self.font_size, self.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )


for _attr_val in ToggleSwitch.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ToggleSwitch
        DependencyProperty._registry[(ToggleSwitch, _attr_val.name)] = _attr_val
