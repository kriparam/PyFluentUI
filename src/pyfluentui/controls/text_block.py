"""Fluent TextBlock control supporting wrapping, trimming, alignment, and typography."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import (
    HorizontalAlignment,
    Size,
    TextAlignment,
    TextTrimming,
    TextWrapping,
    VerticalAlignment,
)
from pyfluentui.utilities.validation import coerce_int, validate_non_negative


class TextBlock(Control):
    """Lightweight Fluent text display control."""

    text_property = DependencyProperty.register(
        "text",
        str,
        object,
        PropertyMetadata(
            default_value="",
            coerce_value_callback=lambda _o, v: "" if v is None else str(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
    text_alignment_property = DependencyProperty.register(
        "text_alignment",
        TextAlignment,
        object,
        PropertyMetadata(
            default_value=TextAlignment.LEFT,
            coerce_value_callback=lambda _o, v: TextAlignment.coerce(v),
            affects_render=True,
        ),
    )
    text_wrapping_property = DependencyProperty.register(
        "text_wrapping",
        TextWrapping,
        object,
        PropertyMetadata(
            default_value=TextWrapping.NO_WRAP,
            coerce_value_callback=lambda _o, v: TextWrapping.coerce(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
    text_trimming_property = DependencyProperty.register(
        "text_trimming",
        TextTrimming,
        object,
        PropertyMetadata(
            default_value=TextTrimming.NONE,
            coerce_value_callback=lambda _o, v: TextTrimming.coerce(v),
            affects_render=True,
        ),
    )
    line_height_property = DependencyProperty.register(
        "line_height",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            validate_value_callback=validate_non_negative,
            affects_measure=True,
            affects_render=True,
        ),
    )
    character_spacing_property = DependencyProperty.register(
        "character_spacing",
        int,
        object,
        PropertyMetadata(
            default_value=0,
            coerce_value_callback=lambda _o, v: coerce_int(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
    max_lines_property = DependencyProperty.register(
        "max_lines",
        int,
        object,
        PropertyMetadata(
            default_value=0,
            coerce_value_callback=lambda _o, v: max(0, coerce_int(v)),
            affects_measure=True,
            affects_render=True,
        ),
    )

    text: str = text_property  # type: ignore[assignment]
    text_alignment: TextAlignment = text_alignment_property  # type: ignore[assignment]
    text_wrapping: TextWrapping = text_wrapping_property  # type: ignore[assignment]
    text_trimming: TextTrimming = text_trimming_property  # type: ignore[assignment]
    line_height: float = line_height_property  # type: ignore[assignment]
    character_spacing: int = character_spacing_property  # type: ignore[assignment]
    max_lines: int = max_lines_property  # type: ignore[assignment]

    def __init__(self, text: str = "", **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        if "border_thickness" not in kwargs:
            kwargs["border_thickness"] = 0.0
        super().__init__(text=text, **kwargs)

    def _formatted_text(self) -> str:
        raw = self.text or ""
        if self.character_spacing > 0 and raw:
            spacer = " " * max(1, self.character_spacing // 100)
            if self.character_spacing >= 100:
                raw = spacer.join(raw)
        if self.max_lines > 0:
            lines = raw.splitlines()
            if len(lines) > self.max_lines:
                lines = lines[: self.max_lines]
                if self.text_trimming != TextTrimming.NONE and lines:
                    lines[-1] = lines[-1].rstrip() + "..."
                raw = "\n".join(lines)
        return raw

    def _trimmed_for_width(self, text: str, max_w: float) -> str:
        if self.text_trimming == TextTrimming.NONE or self.text_wrapping != TextWrapping.NO_WRAP:
            return text
        if max_w <= 0:
            return ""
        measured = measure_text_with_backend(self, text, self.font_family, self.font_size, self.font_weight)
        if measured.width <= max_w:
            return text
        ellipsis = "..."
        if self.text_trimming == TextTrimming.WORD_ELLIPSIS and " " in text:
            words = text.split(" ")
            while len(words) > 1:
                words.pop()
                cand = " ".join(words) + ellipsis
                if measure_text_with_backend(self, cand, self.font_family, self.font_size, self.font_weight).width <= max_w:
                    return cand
        trimmed = text
        while len(trimmed) > 1:
            trimmed = trimmed[:-1]
            cand = trimmed + ellipsis
            if measure_text_with_backend(self, cand, self.font_family, self.font_size, self.font_weight).width <= max_w:
                return cand
        return ellipsis

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        wrap_w = None
        if self.text_wrapping != TextWrapping.NO_WRAP and not math.isinf(available_size.width):
            wrap_w = max(1.0, available_size.width - pad.horizontal)
        size = measure_text_with_backend(
            self,
            self._formatted_text(),
            self.font_family,
            self.font_size,
            self.font_weight,
            max_width=wrap_w,
        )
        h = size.height
        if self.line_height > 0:
            line_count = max(1, len((self._formatted_text() or " ").splitlines()))
            h = max(h, line_count * self.line_height)
        return Size(size.width + pad.horizontal, h + pad.vertical)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        renderer.clear(canvas)
        palette = self.theme_palette
        parent_bg = resolve_parent_background(self)
        bg = resolve_brush_color(self.background, parent_bg)
        try:
            canvas.configure(bg=bg)
        except Exception:
            pass

        fg = palette.text_disabled if not self.is_enabled else resolve_brush_color(self.foreground, palette.text_primary)
        pad = self.padding
        inner_w = max(0.0, self.actual_width - pad.horizontal)
        inner_h = max(0.0, self.actual_height - pad.vertical)

        display_text = self._formatted_text()
        if self.text_trimming != TextTrimming.NONE and self.text_wrapping == TextWrapping.NO_WRAP:
            display_text = self._trimmed_for_width(display_text, inner_w)

        align_map = {
            TextAlignment.LEFT: HorizontalAlignment.LEFT,
            TextAlignment.CENTER: HorizontalAlignment.CENTER,
            TextAlignment.RIGHT: HorizontalAlignment.RIGHT,
            TextAlignment.JUSTIFY: HorizontalAlignment.LEFT,
        }
        wrap_width = inner_w if self.text_wrapping != TextWrapping.NO_WRAP else None
        renderer.draw_text_aligned(
            canvas,
            text=display_text,
            x=pad.left,
            y=pad.top,
            width=inner_w,
            height=inner_h,
            color=fg,
            font=make_tk_font(self.font_family, self.font_size, self.font_weight),
            h_align=align_map[self.text_alignment],
            v_align=VerticalAlignment.TOP if self.text_wrapping != TextWrapping.NO_WRAP else VerticalAlignment.CENTER,
            wrap_width=wrap_width,
        )


for _attr_val in TextBlock.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = TextBlock
        DependencyProperty._registry[(TextBlock, _attr_val.name)] = _attr_val
