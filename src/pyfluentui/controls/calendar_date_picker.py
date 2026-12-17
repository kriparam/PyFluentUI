"""Fluent CalendarDatePicker control combining a compact input box with CalendarView flyout."""

from __future__ import annotations

import datetime
from typing import Any

from pyfluentui.controls._helpers import resolve_interactive_colors, resolve_parent_background
from pyfluentui.controls.calendar_view import CalendarView
from pyfluentui.controls.flyout import Flyout
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, VerticalAlignment


class CalendarDatePicker(Control):
    """Fluent date picker displaying formatted selected date and opening a CalendarView popup."""

    date_property = DependencyProperty.register(
        "date",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, a: o._on_date_changed(a.new_value),
            affects_render=True,
        ),
    )
    placeholder_text_property = DependencyProperty.register(
        "placeholder_text",
        str,
        object,
        PropertyMetadata(default_value="Pick a date", affects_measure=True, affects_render=True),
    )
    header_property = DependencyProperty.register(
        "header",
        str,
        object,
        PropertyMetadata(default_value="", affects_measure=True, affects_render=True),
    )
    date_format_property = DependencyProperty.register(
        "date_format",
        str,
        object,
        PropertyMetadata(default_value="%b %d, %Y", affects_render=True),
    )

    date: datetime.date | None = date_property  # type: ignore[assignment]
    placeholder_text: str = placeholder_text_property  # type: ignore[assignment]
    header: str = header_property  # type: ignore[assignment]
    date_format: str = date_format_property  # type: ignore[assignment]

    date_changed: Event[EventArgs] = Event()
    opened: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(
        self,
        date: datetime.date | None = None,
        placeholder_text: str = "Pick a date",
        header: str = "",
        **kwargs: Any,
    ) -> None:
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._flyout: Flyout | None = None
        super().__init__(date=date, placeholder_text=placeholder_text, header=header, **kwargs)

    def _on_date_changed(self, _new_date: Any) -> None:
        self.date_changed(EventArgs())

    def _open_calendar(self) -> None:
        cal = CalendarView(selected_date=self.date or datetime.date.today())
        flyout = Flyout(content=cal)

        def _on_sel(_s: Any, e: Any) -> None:
            if e.added_dates:
                self.date = e.added_dates[0]
            flyout.hide()
            self.closed(EventArgs())

        cal.selected_dates_changed += _on_sel
        self._flyout = flyout
        self.opened(EventArgs())
        flyout.show_at(self)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self._open_calendar()

    def _handle_key_down(self, args: KeyEventArgs) -> None:
        super()._handle_key_down(args)
        if not args.handled and self.is_enabled and args.key in {"Return", "space"}:
            args.handled = True
            self._open_calendar()

    def measure_override(self, available_size: Size) -> Size:
        hdr_h = 22.0 if self.header else 0.0
        return Size(210.0, hdr_h + 32.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        hdr_h = 22.0 if self.header else 0.0
        box_h = max(24.0, self.actual_height - hdr_h)
        if self.header:
            renderer.draw_text_aligned(
                canvas,
                self.header,
                0.0,
                0.0,
                self.actual_width,
                hdr_h - 2,
                color=palette.text_primary if self.is_enabled else palette.text_disabled,
                font=make_tk_font(self.font_family, 12, "normal"),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

        fill, border, fg, elev = resolve_interactive_colors(self)
        if self.is_focused:
            renderer.draw_rounded_rect(
                canvas, 0.5, hdr_h + 0.5, self.actual_width - 1.0, box_h - 1.0,
                radius=4.0, fill="", outline=palette.focus_stroke, outline_width=2.0,
            )
            pad = 2.0
        else:
            pad = 0.0
        renderer.draw_rounded_rect(
            canvas,
            pad,
            hdr_h + pad,
            max(1.0, self.actual_width - pad * 2),
            max(1.0, box_h - pad * 2),
            radius=4.0,
            fill=fill,
            outline=border,
            outline_width=1.0,
        )
        if elev and not self.is_focused:
            canvas.create_line(
                4.0, hdr_h + box_h - 1.0, max(5.0, self.actual_width - 4.0), hdr_h + box_h - 1.0,
                fill=elev, width=1.0, tags=("fluent",),
            )

        text = self.date.strftime(self.date_format) if isinstance(self.date, datetime.date) else self.placeholder_text
        text_color = fg if isinstance(self.date, datetime.date) else palette.text_secondary
        renderer.draw_text_aligned(
            canvas,
            text,
            12.0,
            hdr_h,
            max(0.0, self.actual_width - 42.0),
            box_h,
            color=text_color,
            font=make_tk_font(self.font_family, self.font_size, "normal"),
            h_align=HorizontalAlignment.LEFT,
            v_align=VerticalAlignment.CENTER,
        )
        renderer.draw_vector_icon(
            canvas,
            "calendar",
            max(0.0, self.actual_width - 26.0),
            hdr_h + (box_h - 16.0) / 2.0,
            16.0,
            palette.text_secondary if self.is_enabled else palette.text_disabled,
        )


for _attr_val in CalendarDatePicker.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = CalendarDatePicker
        DependencyProperty._registry[(CalendarDatePicker, _attr_val.name)] = _attr_val
