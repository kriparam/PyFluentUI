"""Shared control rendering helpers and ButtonBase abstraction."""

from __future__ import annotations

from typing import Any

from pyfluentui.core.control import Control, VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.commands import ICommand
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.events.routed_event import RoutedEvent, RoutingStrategy
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import CornerRadius, HorizontalAlignment, Size, Thickness
from pyfluentui.utilities.helpers import adjust_luminance
from pyfluentui.utilities.validation import coerce_bool


def resolve_parent_background(element: Any) -> str:
    """Walk parent chain to find the nearest explicit background color or theme background."""
    palette = ThemeManager.instance().palette
    current = getattr(element, "parent", None)
    visited: set[int] = set()
    while current is not None and id(current) not in visited:
        visited.add(id(current))
        bg = getattr(current, "background", None)
        if bg is not None:
            resolved = resolve_brush_color(bg, "")
            if resolved and resolved != "transparent":
                return resolved
        current = getattr(current, "parent", None)
    return palette.background


def measure_text_with_backend(
    element: Any,
    text: str,
    font_family: str,
    font_size: float,
    font_weight: str,
    max_width: float | None = None,
) -> Size:
    """Measure text using active backend or deterministic fallback."""
    backend = getattr(element, "_backend", None)
    if backend is not None:
        return backend.measure_text(text, font_family, font_size, font_weight, max_width=max_width)
    if not text:
        return Size(0.0, round(font_size * 1.4, 2))
    import math

    char_w = font_size * (0.58 if font_weight in {"bold", "semibold"} else 0.54)
    line_h = font_size * 1.4
    lines = text.splitlines() or [text]
    if max_width is not None and not math.isinf(max_width) and max_width > 0:
        wrapped_lines = 0
        max_w = 0.0
        for line in lines:
            lw = len(line) * char_w
            if lw <= max_width:
                wrapped_lines += 1
                max_w = max(max_w, lw)
            else:
                cols = max(1, int(max_width // char_w))
                wrapped_lines += max(1, math.ceil(len(line) / cols))
                max_w = max(max_w, min(max_width, lw))
        return Size(round(max_w, 2), round(wrapped_lines * line_h, 2))
    longest = max(len(line) for line in lines)
    return Size(round(longest * char_w, 2), round(len(lines) * line_h, 2))


def resolve_interactive_colors(
    control: Control,
    accent_style: bool = False,
    checked: bool = False,
    variant: str = "default",
) -> tuple[str, str, str, str | None]:
    """Resolve (fill, border, text_color, elevation_border) for current VisualState."""
    palette = ThemeManager.instance().palette
    state = control.current_visual_state
    use_accent = accent_style or checked or variant == "accent"
    parent_bg = resolve_parent_background(control)

    if state == VisualState.DISABLED:
        if variant == "subtle":
            return parent_bg, parent_bg, palette.text_disabled, None
        fill = palette.accent_disabled if use_accent else palette.control_fill_disabled
        border = palette.border
        fg = palette.text_disabled
        return fill, border, fg, None

    if use_accent:
        base_fill = resolve_brush_color(control.background, palette.accent)
        if state == VisualState.PRESSED:
            fill = palette.accent_pressed if control.background is None else adjust_luminance(base_fill, -0.15)
        elif state == VisualState.POINTER_OVER:
            fill = palette.accent_hover if control.background is None else adjust_luminance(base_fill, 0.1)
        else:
            fill = base_fill
        fg = resolve_brush_color(control.foreground, palette.text_on_accent)
        border = resolve_brush_color(control.border_brush, fill)
        return fill, border, fg, None

    if variant in {"subtle", "text"}:
        if state == VisualState.PRESSED:
            fill = palette.subtle_fill_pressed
        elif state == VisualState.POINTER_OVER:
            fill = palette.subtle_fill_hover
        else:
            fill = resolve_brush_color(control.background, parent_bg)
        border = resolve_brush_color(control.border_brush, fill)
        fg = resolve_brush_color(control.foreground, palette.text_primary)
        return fill, border, fg, None

    if variant == "outline":
        if state == VisualState.PRESSED:
            fill = palette.subtle_fill_pressed
        elif state == VisualState.POINTER_OVER:
            fill = palette.subtle_fill_hover
        else:
            fill = resolve_brush_color(control.background, parent_bg)
        border = resolve_brush_color(control.border_brush, palette.accent if state in {VisualState.POINTER_OVER, VisualState.PRESSED} else palette.control_border)
        fg = resolve_brush_color(control.foreground, palette.accent if state == VisualState.NORMAL else palette.text_primary)
        return fill, border, fg, None

    base_fill = resolve_brush_color(control.background, palette.control_fill)
    if state == VisualState.PRESSED:
        fill = palette.control_fill_tertiary if control.background is None else adjust_luminance(base_fill, -0.06)
        elev = None
    elif state == VisualState.POINTER_OVER:
        fill = palette.control_fill_secondary if control.background is None else adjust_luminance(base_fill, -0.03)
        elev = palette.control_elevation_border
    else:
        fill = base_fill
        elev = palette.control_elevation_border

    border = resolve_brush_color(control.border_brush, palette.control_border)
    fg = resolve_brush_color(control.foreground, palette.text_primary)
    return fill, border, fg, elev


def update_command_subscription(owner: Any, old_cmd: Any, new_cmd: Any) -> None:
    """Attach or detach CanExecuteChanged subscriptions when a control's command changes."""
    handler = getattr(owner, "_can_execute_handler", None)
    if handler is None:
        handler = lambda _s, _a: sync_command_can_execute(owner)
        owner._can_execute_handler = handler
    if old_cmd is not None and hasattr(old_cmd, "can_execute_changed"):
        old_cmd.can_execute_changed -= handler
    if new_cmd is not None and hasattr(new_cmd, "can_execute_changed"):
        new_cmd.can_execute_changed += handler
    sync_command_can_execute(owner)


def sync_command_can_execute(owner: Any) -> None:
    """Synchronize owner.is_enabled from owner.command.can_execute(command_parameter)."""
    cmd = getattr(owner, "command", None)
    if cmd is not None and hasattr(cmd, "can_execute"):
        owner.is_enabled = bool(cmd.can_execute(getattr(owner, "command_parameter", None)))


def execute_bound_command(owner: Any) -> None:
    """Invoke owner.command.execute(command_parameter) if executable."""
    cmd = getattr(owner, "command", None)
    param = getattr(owner, "command_parameter", None)
    if cmd is not None and hasattr(cmd, "can_execute") and cmd.can_execute(param):
        cmd.execute(param)


class ButtonBase(Control):
    """Shared base class for Button, RepeatButton, ToggleButton, and HyperlinkButton."""

    content_property = DependencyProperty.register(
        "content",
        Any,
        object,
        PropertyMetadata(default_value="", affects_measure=True, affects_render=True),
    )
    icon_property = DependencyProperty.register(
        "icon",
        Any,
        object,
        PropertyMetadata(default_value=None, affects_measure=True, affects_render=True),
    )
    variant_property = DependencyProperty.register(
        "variant",
        str,
        object,
        PropertyMetadata(default_value="default", affects_render=True),
    )
    command_property = DependencyProperty.register(
        "command",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, a: o._on_command_changed(a.old_value, a.new_value),
        ),
    )
    command_parameter_property = DependencyProperty.register(
        "command_parameter",
        Any,
        object,
        PropertyMetadata(default_value=None, property_changed_callback=lambda o, _a: o._sync_command_can_execute()),
    )
    accent_property = DependencyProperty.register(
        "accent",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )

    content: Any = content_property  # type: ignore[assignment]
    icon: Any = icon_property  # type: ignore[assignment]
    variant: str = variant_property  # type: ignore[assignment]
    command: ICommand | None = command_property  # type: ignore[assignment]
    command_parameter: Any = command_parameter_property  # type: ignore[assignment]
    accent: bool = accent_property  # type: ignore[assignment]

    click_event = RoutedEvent("click", RoutingStrategy.BUBBLE, RoutedEventArgs)
    click: Event[RoutedEventArgs] = Event()

    def __init__(self, content: Any = "", **kwargs: Any) -> None:
        geom = GeometryResolver.resolve("button")
        if "padding" not in kwargs:
            kwargs["padding"] = geom.padding
        if "corner_radius" not in kwargs:
            kwargs["corner_radius"] = geom.corner_radius
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._can_execute_handler = lambda _s, _a: self._sync_command_can_execute()
        super().__init__(content=content, **kwargs)

    def _on_command_changed(self, old_cmd: Any, new_cmd: Any) -> None:
        if old_cmd is not None and hasattr(old_cmd, "can_execute_changed"):
            old_cmd.can_execute_changed -= self._can_execute_handler
        if new_cmd is not None and hasattr(new_cmd, "can_execute_changed"):
            new_cmd.can_execute_changed += self._can_execute_handler
        self._sync_command_can_execute()

    def _sync_command_can_execute(self) -> None:
        if self.command is not None:
            self.is_enabled = bool(self.command.can_execute(self.command_parameter))

    def invoke_click(self) -> None:
        """Programmatically trigger click and execute bound command if enabled."""
        if not self.is_enabled:
            return
        self.on_click()
        self.click_event.raise_event(self, RoutedEventArgs())
        if self.command is not None and self.command.can_execute(self.command_parameter):
            self.command.execute(self.command_parameter)

    def on_click(self) -> None:
        """Hook for subclasses (e.g., ToggleButton) before click event fires."""

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self.invoke_click()

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not args.handled and self.is_enabled and args.key in {"Return", "space", "KP_Enter"}:
            args.handled = True
            self.invoke_click()

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("button")
        pad = self.padding
        text = "" if self.content is None else str(self.content)
        text_size = measure_text_with_backend(
            self, text, self.font_family, self.font_size, self.font_weight
        )
        icon_w = geom.icon_size if self.icon else 0.0
        icon_gap = geom.icon_spacing if (self.icon and text) else 0.0
        min_w = 64.0 if text else geom.min_width
        return Size(
            max(min_w, text_size.width + icon_w + icon_gap + pad.horizontal + 2.0),
            max(geom.default_height, max(geom.icon_size if self.icon else 0.0, text_size.height) + pad.vertical),
        )

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        geom = GeometryResolver.resolve("button")
        palette = self.theme_palette
        is_default_btn = bool(getattr(self, "is_default", False)) and self.variant == "default"
        fill, border, fg, elev = resolve_interactive_colors(
            self, accent_style=(self.accent or is_default_btn), variant=self.variant
        )
        parent_bg = resolve_parent_background(self)
        no_border = self.variant in {"subtle", "text"} and not self._is_pointer_over
        renderer.draw_fluent_surface(
            host.native,
            width=self.actual_width,
            height=self.actual_height,
            fill=fill,
            border_color=border,
            corner_radius=self.corner_radius,
            border_thickness=0.0 if no_border else self.border_thickness,
            elevation_bottom_color=elev,
            focus_stroke_color=palette.focus_stroke,
            is_focused=self.is_focused,
            bg_color=parent_bg,
        )
        text = "" if self.content is None else str(self.content)
        pad = self.padding
        inner_x = pad.left
        inner_w = max(0.0, self.actual_width - pad.horizontal)
        inner_y = pad.top
        inner_h = max(0.0, self.actual_height - pad.vertical)
        if self.icon:
            icon_size = geom.icon_size
            if text:
                tw = measure_text_with_backend(self, text, self.font_family, self.font_size, self.font_weight).width
                group_w = icon_size + geom.icon_spacing + tw
                start_x = pad.left + max(0.0, (inner_w - group_w) / 2.0)
                renderer.draw_vector_icon(host.native, self.icon, start_x, (self.actual_height - icon_size) / 2.0, icon_size, fg)
                renderer.draw_text_aligned(
                    host.native,
                    text=text,
                    x=start_x + icon_size + geom.icon_spacing,
                    y=inner_y,
                    width=max(0.0, tw + 4.0),
                    height=inner_h,
                    color=fg,
                    font=make_tk_font(self.font_family, self.font_size, self.font_weight),
                    h_align=HorizontalAlignment.LEFT,
                    v_align=self.vertical_content_alignment,
                )
            else:
                renderer.draw_vector_icon(
                    host.native,
                    self.icon,
                    (self.actual_width - icon_size) / 2.0,
                    (self.actual_height - icon_size) / 2.0,
                    icon_size,
                    fg,
                )
        else:
            renderer.draw_text_aligned(
                host.native,
                text=text,
                x=inner_x,
                y=inner_y,
                width=inner_w,
                height=inner_h,
                color=fg,
                font=make_tk_font(self.font_family, self.font_size, self.font_weight),
                h_align=self.horizontal_content_alignment,
                v_align=self.vertical_content_alignment,
            )


for _attr_val in ButtonBase.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ButtonBase
        DependencyProperty._registry[(ButtonBase, _attr_val.name)] = _attr_val
