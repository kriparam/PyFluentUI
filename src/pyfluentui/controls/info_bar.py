"""Fluent InfoBar notification banner control."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, Thickness, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool


class InfoBarSeverity(str, Enum):
    """Severity levels for InfoBar."""

    INFORMATIONAL = "informational"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"

    @classmethod
    def coerce(cls, value: InfoBarSeverity | str) -> InfoBarSeverity:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for m in cls:
                if m.value == norm or m.name.lower() == norm:
                    return m
        raise ValueError(f"Invalid InfoBarSeverity: {value!r}")


class InfoBar(Control):
    """Fluent inline alert/status banner with severity badge and close button."""

    title_property = DependencyProperty.register(
        "title", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    message_property = DependencyProperty.register(
        "message", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    severity_property = DependencyProperty.register(
        "severity",
        InfoBarSeverity,
        object,
        PropertyMetadata(default_value=InfoBarSeverity.INFORMATIONAL, coerce_value_callback=lambda _o, v: InfoBarSeverity.coerce(v), affects_render=True),
    )
    is_open_property = DependencyProperty.register(
        "is_open",
        bool,
        object,
        PropertyMetadata(
            default_value=True,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, a: o._on_is_open_changed(a.new_value),
            affects_measure=True,
            affects_render=True,
        ),
    )
    is_closable_property = DependencyProperty.register(
        "is_closable",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )

    title: str = title_property  # type: ignore[assignment]
    message: str = message_property  # type: ignore[assignment]
    severity: InfoBarSeverity = severity_property  # type: ignore[assignment]
    is_open: bool = is_open_property  # type: ignore[assignment]
    is_closable: bool = is_closable_property  # type: ignore[assignment]

    close_button_click: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(
        self,
        title: str = "",
        message: str = "",
        severity: InfoBarSeverity | str = InfoBarSeverity.INFORMATIONAL,
        is_open: bool = True,
        **kwargs: Any,
    ) -> None:
        geom = GeometryResolver.resolve("info_bar")
        if "padding" not in kwargs:
            kwargs["padding"] = geom.padding
        if "corner_radius" not in kwargs:
            kwargs["corner_radius"] = geom.corner_radius
        super().__init__(title=title, message=message, severity=severity, is_open=is_open, **kwargs)

    def _on_is_open_changed(self, is_open: bool) -> None:
        if not is_open:
            self.closed(EventArgs())

    def close(self) -> None:
        self.close_button_click(EventArgs())
        self.is_open = False

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self.is_closable and args is not None and args.position.x >= self.actual_width - 36.0:
            self.close()

    def measure_override(self, available_size: Size) -> Size:
        if not self.is_open:
            return Size(0.0, 0.0)
        combined = f"{self.title} {self.message}".strip()
        ts = measure_text_with_backend(self, combined or "Info", self.font_family, self.font_size, self.font_weight)
        return Size(max(240.0, ts.width + 76.0), max(44.0, ts.height + self.padding.vertical))

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        if not self.is_open:
            return
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        sev_map = {
            InfoBarSeverity.INFORMATIONAL: (palette.info_background, palette.system_info, "info"),
            InfoBarSeverity.SUCCESS: (palette.success_background, palette.system_success, "accept"),
            InfoBarSeverity.WARNING: (palette.warning_background, palette.system_warning, "warning"),
            InfoBarSeverity.ERROR: (palette.error_background, palette.system_error, "cancel"),
        }
        usable_w = max(1.0, self.actual_width - 1.0)
        usable_h = max(1.0, self.actual_height - 1.0)
        title_tok = TypographyTokenResolver.resolve("info_bar_title", self.font_family)
        msg_tok = TypographyTokenResolver.resolve("info_bar_message", self.font_family)
        bg, badge_color, badge_icon = sev_map[self.severity]
        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, usable_w, usable_h,
            radius=self.corner_radius, fill=bg, outline=palette.border, outline_width=1.0,
        )

        bx, by = 22.0, self.actual_height / 2.0
        canvas.create_oval(bx - 9, by - 9, bx + 9, by + 9, fill=badge_color, outline="", tags=("fluent",))
        if self.severity == InfoBarSeverity.INFORMATIONAL:
            renderer.draw_text_aligned(canvas, "i", bx - 9, by - 9, 18, 18, color=palette.text_on_accent, font=make_tk_font(self.font_family, 11, "bold"))
        elif self.severity == InfoBarSeverity.WARNING:
            renderer.draw_text_aligned(canvas, "!", bx - 9, by - 9, 18, 18, color=palette.text_on_accent, font=make_tk_font(self.font_family, 11, "bold"))
        else:
            renderer.draw_vector_icon(canvas, badge_icon, bx - 5.5, by - 5.5, 11.0, palette.text_on_accent)

        text_x = 42.0
        right_pad = 36.0 if self.is_closable else 12.0
        title_w = 0.0
        if self.title:
            ts = measure_text_with_backend(self, self.title, title_tok.font_family or self.font_family, title_tok.font_size, title_tok.font_weight)
            title_w = ts.width + 10.0
            renderer.draw_text_aligned(
                canvas, self.title, text_x, 0.0, title_w, self.actual_height,
                color=palette.text_primary, font=make_tk_font(title_tok.font_family, title_tok.font_size, title_tok.font_weight),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )
        if self.message:
            renderer.draw_text_aligned(
                canvas, self.message, text_x + title_w, 0.0,
                max(0.0, usable_w - text_x - title_w - right_pad), self.actual_height,
                color=palette.text_primary, font=make_tk_font(msg_tok.font_family, msg_tok.font_size, msg_tok.font_weight),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )
        if self.is_closable:
            renderer.draw_vector_icon(canvas, "cancel", usable_w - 23.0, self.actual_height / 2.0 - 6.0, 12.0, palette.text_secondary)


for _attr_val in InfoBar.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = InfoBar
        DependencyProperty._registry[(InfoBar, _attr_val.name)] = _attr_val
