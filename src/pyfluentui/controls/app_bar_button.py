"""Fluent AppBarButton, AppBarToggleButton, and AppBarSeparator controls."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import ButtonBase, resolve_parent_background
from pyfluentui.core.control import VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.icons.icon_registry import IconRegistry
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, Thickness, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool


class AppBarSeparator:
    """Visual divider inside CommandBar."""

    def __init__(self) -> None:
        self.width = 9.0


class AppBarButton(ButtonBase):
    """Fluent toolbar button displaying an icon above a compact label."""

    icon_property = DependencyProperty.register(
        "icon", Any, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    label_property = DependencyProperty.register(
        "label", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    is_compact_property = DependencyProperty.register(
        "is_compact", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_measure=True, affects_render=True)
    )

    icon: Any = icon_property  # type: ignore[assignment]
    label: str = label_property  # type: ignore[assignment]
    is_compact: bool = is_compact_property  # type: ignore[assignment]

    def __init__(self, icon: Any = "", label: str = "", **kwargs: Any) -> None:
        kwargs.setdefault("padding", Thickness(8.0, 6.0, 8.0, 6.0))
        super().__init__(content=label, icon=icon, label=label, **kwargs)

    def _glyph(self) -> str:
        if not self.icon:
            return ""
        if isinstance(self.icon, str):
            return IconRegistry.instance().get_glyph(self.icon, self.icon)
        sym = getattr(self.icon, "symbol", None)
        return IconRegistry.instance().get_glyph(sym) if sym else str(self.icon)

    def measure_override(self, available_size: Size) -> Size:
        if self.is_compact or not self.label:
            return Size(44.0, 44.0)
        return Size(max(56.0, len(self.label) * 7.5 + 18.0), 56.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        in_cbar = type(self.parent).__name__ == "CommandBar"
        base_bg = palette.layer if in_cbar else resolve_parent_background(self)
        try:
            canvas.configure(bg=base_bg)
        except Exception:
            pass
        state = self.current_visual_state
        fill = (
            palette.subtle_fill_pressed
            if state == VisualState.PRESSED
            else (palette.subtle_fill_hover if state == VisualState.POINTER_OVER else base_bg)
        )
        fg = palette.text_disabled if not self.is_enabled else palette.text_primary
        renderer.draw_rounded_rect(canvas, 2.0, 2.0, max(1.0, self.actual_width - 4.0), max(1.0, self.actual_height - 4.0), radius=4.0, fill=fill, outline="")
        if self.is_compact or not self.label:
            if self.icon:
                renderer.draw_vector_icon(canvas, self.icon, (self.actual_width - 18.0) / 2.0, (self.actual_height - 18.0) / 2.0, 18.0, fg)
            else:
                renderer.draw_text_aligned(
                    canvas, self.label, 0.0, 0.0, self.actual_width, self.actual_height,
                    color=fg, font=make_tk_font(self.font_family, 14, "normal"),
                )
        else:
            if self.icon:
                renderer.draw_vector_icon(canvas, self.icon, (self.actual_width - 16.0) / 2.0, 8.0, 16.0, fg)
            renderer.draw_text_aligned(
                canvas, self.label, 2.0, 28.0, self.actual_width - 4.0, 22.0,
                color=fg, font=make_tk_font(self.font_family, 11, "normal"),
                h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
            )


class AppBarToggleButton(AppBarButton):
    """Toggleable AppBarButton."""

    is_checked_property = DependencyProperty.register(
        "is_checked", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True)
    )
    is_checked: bool = is_checked_property  # type: ignore[assignment]

    checked: Event[RoutedEventArgs] = Event()
    unchecked: Event[RoutedEventArgs] = Event()

    def on_click(self) -> None:
        self.is_checked = not self.is_checked
        args = RoutedEventArgs(source=self, original_source=self)
        (self.checked if self.is_checked else self.unchecked)(args)


for _cls in (AppBarButton, AppBarToggleButton):
    for _attr_val in _cls.__dict__.values():
        if isinstance(_attr_val, DependencyProperty):
            _attr_val.owner_type = _cls
            DependencyProperty._registry[(_cls, _attr_val.name)] = _attr_val
