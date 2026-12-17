"""Fluent ToggleButton control supporting two-state and three-state toggling."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import ButtonBase, resolve_interactive_colors, resolve_parent_background
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.validation import coerce_bool


class ToggleButton(ButtonBase):
    """Button that toggles between checked, unchecked, and optional indeterminate states."""

    is_checked_property = DependencyProperty.register(
        "is_checked",
        Any,
        object,
        PropertyMetadata(
            default_value=False,
            property_changed_callback=lambda o, a: o._on_checked_changed(a.old_value, a.new_value),
            affects_render=True,
        ),
    )
    is_three_state_property = DependencyProperty.register(
        "is_three_state",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )

    is_checked: bool | None = is_checked_property  # type: ignore[assignment]
    is_three_state: bool = is_three_state_property  # type: ignore[assignment]

    checked: Event[RoutedEventArgs] = Event()
    unchecked: Event[RoutedEventArgs] = Event()
    indeterminate: Event[RoutedEventArgs] = Event()

    def __init__(self, content: Any = "", **kwargs: Any) -> None:
        super().__init__(content=content, **kwargs)

    def on_click(self) -> None:
        if self.is_three_state:
            if self.is_checked is False:
                self.is_checked = True
            elif self.is_checked is True:
                self.is_checked = None
            else:
                self.is_checked = False
        else:
            self.is_checked = not bool(self.is_checked)

    def _on_checked_changed(self, _old: Any, new_val: Any) -> None:
        if new_val is True:
            self.checked(RoutedEventArgs(source=self, original_source=self))
        elif new_val is None:
            self.indeterminate(RoutedEventArgs(source=self, original_source=self))
        else:
            self.unchecked(RoutedEventArgs(source=self, original_source=self))

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        palette = self.theme_palette
        is_checked_visual = self.is_checked is True or self.is_checked is None
        fill, border, fg, elev = resolve_interactive_colors(
            self, accent_style=self.accent, checked=is_checked_visual
        )
        parent_bg = resolve_parent_background(self)
        renderer.draw_fluent_surface(
            host.native,
            width=self.actual_width,
            height=self.actual_height,
            fill=fill,
            border_color=border,
            corner_radius=self.corner_radius,
            border_thickness=self.border_thickness,
            elevation_bottom_color=elev,
            focus_stroke_color=palette.focus_stroke,
            is_focused=self.is_focused,
            bg_color=parent_bg,
        )
        text = "" if self.content is None else str(self.content)
        pad = self.padding
        renderer.draw_text_aligned(
            host.native,
            text=text,
            x=pad.left,
            y=pad.top,
            width=max(0.0, self.actual_width - pad.horizontal),
            height=max(0.0, self.actual_height - pad.vertical),
            color=fg,
            font=make_tk_font(self.font_family, self.font_size, self.font_weight),
            h_align=self.horizontal_content_alignment,
            v_align=self.vertical_content_alignment,
        )


for _attr_val in ToggleButton.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ToggleButton
        DependencyProperty._registry[(ToggleButton, _attr_val.name)] = _attr_val
