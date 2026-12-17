"""Fluent HyperlinkButton control with optional URI navigation."""

from __future__ import annotations

import webbrowser
from typing import Any

from pyfluentui.controls._helpers import ButtonBase, resolve_parent_background
from pyfluentui.core.control import VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import make_tk_font


class HyperlinkButton(ButtonBase):
    """Fluent link-styled button supporting NavigateUri and Command."""

    navigate_uri_property = DependencyProperty.register(
        "navigate_uri",
        str,
        object,
        PropertyMetadata(default_value=None),
    )

    navigate_uri: str | None = navigate_uri_property  # type: ignore[assignment]

    def __init__(self, content: Any = "", navigate_uri: str | None = None, **kwargs: Any) -> None:
        geom = GeometryResolver.resolve("hyperlink_button")
        kwargs.setdefault("padding", geom.padding)
        kwargs.setdefault("corner_radius", geom.corner_radius)
        kwargs.setdefault("border_thickness", geom.border_thickness)
        if navigate_uri is not None:
            kwargs["navigate_uri"] = navigate_uri
        super().__init__(content=content, **kwargs)

    def on_click(self) -> None:
        if self.navigate_uri:
            try:
                webbrowser.open(self.navigate_uri)
            except Exception:
                pass

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        palette = self.theme_palette
        state = self.current_visual_state
        parent_bg = resolve_parent_background(self)

        if state == VisualState.POINTER_OVER:
            fill = palette.subtle_fill_hover
            fg = resolve_brush_color(self.foreground, palette.accent_hover)
        elif state == VisualState.PRESSED:
            fill = palette.subtle_fill_pressed
            fg = resolve_brush_color(self.foreground, palette.accent_pressed)
        elif state == VisualState.DISABLED:
            fill = parent_bg
            fg = palette.text_disabled
        else:
            fill = resolve_brush_color(self.background, parent_bg)
            fg = resolve_brush_color(self.foreground, palette.accent)

        renderer.draw_fluent_surface(
            host.native,
            width=self.actual_width,
            height=self.actual_height,
            fill=fill,
            border_color=fill,
            corner_radius=self.corner_radius,
            border_thickness=0.0,
            focus_stroke_color=palette.focus_stroke,
            is_focused=self.is_focused,
            bg_color=parent_bg,
        )
        text = "" if self.content is None else str(self.content)
        pad = self.padding
        font_tuple = make_tk_font(self.font_family, self.font_size, self.font_weight)
        if state in {VisualState.POINTER_OVER, VisualState.PRESSED}:
            font_tuple = (font_tuple[0], font_tuple[1], f"{font_tuple[2]} underline")
        renderer.draw_text_aligned(
            host.native,
            text=text,
            x=pad.left,
            y=pad.top,
            width=max(0.0, self.actual_width - pad.horizontal),
            height=max(0.0, self.actual_height - pad.vertical),
            color=fg,
            font=font_tuple,  # type: ignore[arg-type]
            h_align=self.horizontal_content_alignment,
            v_align=self.vertical_content_alignment,
        )


for _attr_val in HyperlinkButton.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = HyperlinkButton
        DependencyProperty._registry[(HyperlinkButton, _attr_val.name)] = _attr_val
