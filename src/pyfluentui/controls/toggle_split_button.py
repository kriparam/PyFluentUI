"""Fluent ToggleSplitButton combining toggleable primary button and flyout chevron."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_interactive_colors, resolve_parent_background
from pyfluentui.controls.split_button import SplitButton
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.validation import coerce_bool


class ToggleSplitButton(SplitButton):
    """SplitButton whose primary region toggles between checked and unchecked states."""

    is_checked_property = DependencyProperty.register(
        "is_checked",
        bool,
        object,
        PropertyMetadata(
            default_value=False,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o.is_checked_changed(
                RoutedEventArgs(source=o, original_source=o)
            ),
            affects_render=True,
        ),
    )

    is_checked: bool = is_checked_property  # type: ignore[assignment]
    is_checked_changed: Event[RoutedEventArgs] = Event()

    def on_click(self) -> None:
        self.is_checked = not self.is_checked

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        fill, border, fg, elev = resolve_interactive_colors(self, accent_style=self.accent, checked=self.is_checked)
        renderer.draw_fluent_surface(
            canvas,
            width=self.actual_width,
            height=self.actual_height,
            fill=fill,
            border_color=border,
            corner_radius=self.corner_radius,
            border_thickness=self.border_thickness,
            elevation_bottom_color=elev,
            focus_stroke_color=palette.focus_stroke,
            is_focused=self.is_focused,
            bg_color=resolve_parent_background(self),
        )
        div_x = max(10.0, self.actual_width - self.CHEVRON_WIDTH)
        canvas.create_line(div_x, 4.0, div_x, max(6.0, self.actual_height - 4.0), fill=border, tags=("fluent",))
        renderer.draw_text_aligned(
            canvas,
            text="" if self.content is None else str(self.content),
            x=self.padding.left,
            y=self.padding.top,
            width=max(0.0, div_x - self.padding.left - 4.0),
            height=max(0.0, self.actual_height - self.padding.vertical),
            color=fg,
            font=make_tk_font(self.font_family, self.font_size, self.font_weight),
            h_align=self.horizontal_content_alignment,
            v_align=self.vertical_content_alignment,
        )
        renderer.draw_chevron(canvas, div_x + self.CHEVRON_WIDTH / 2.0, self.actual_height / 2.0, 10.0, fg, direction="down")


for _attr_val in ToggleSplitButton.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ToggleSplitButton
        DependencyProperty._registry[(ToggleSplitButton, _attr_val.name)] = _attr_val
