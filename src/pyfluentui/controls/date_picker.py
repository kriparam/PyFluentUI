"""Fluent DatePicker control with CalendarView flyout."""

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
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Size, VerticalAlignment


class DatePicker(Control):
    """Fluent date selector displaying Day / Month / Year segments and opening CalendarView."""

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
    header_property = DependencyProperty.register(
        "header", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )

    date: datetime.date | None = date_property  # type: ignore[assignment]
    header: str = header_property  # type: ignore[assignment]

    date_changed: Event[EventArgs] = Event()

    def __init__(self, date: datetime.date | None = None, header: str = "", **kwargs: Any) -> None:
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._flyout: Flyout | None = None
        super().__init__(date=date, header=header, **kwargs)

    def _on_date_changed(self, _new_date: Any) -> None:
        self.date_changed(EventArgs())

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self._open_picker()

    def _open_picker(self) -> None:
        cal = CalendarView(selected_date=self.date or datetime.date.today())
        flyout = Flyout(content=cal)

        def _on_sel(_s: Any, e: Any) -> None:
            if e.added_dates:
                self.date = e.added_dates[0]
            flyout.hide()

        cal.selected_dates_changed += _on_sel
        self._flyout = flyout
        flyout.show_at(self)

    def measure_override(self, available_size: Size) -> Size:
        hdr_h = 22.0 if self.header else 0.0
        return Size(260.0, hdr_h + 32.0)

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
                canvas, self.header, 0.0, 0.0, self.actual_width, hdr_h - 2,
                color=palette.text_primary, font=make_tk_font(self.font_family, 12, "normal"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )

        fill, border, fg, elev = resolve_interactive_colors(self)
        renderer.draw_rounded_rect(canvas, 0.0, hdr_h, self.actual_width, box_h, radius=4.0, fill=fill, outline=border, outline_width=1.0)
        if elev:
            canvas.create_line(4.0, hdr_h + box_h - 1.0, self.actual_width - 4.0, hdr_h + box_h - 1.0, fill=elev, tags=("fluent",))

        d = self.date
        parts = [d.strftime("%B"), str(d.day), str(d.year)] if d else ["Month", "Day", "Year"]
        col_w = self.actual_width / 3.0
        for idx, p in enumerate(parts):
            renderer.draw_text_aligned(
                canvas, p, idx * col_w + 8.0, hdr_h, max(0.0, col_w - 12.0), box_h,
                color=fg if d else palette.text_secondary,
                font=make_tk_font(self.font_family, self.font_size, "normal"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )
            if idx < 2:
                canvas.create_line((idx + 1) * col_w, hdr_h + 4.0, (idx + 1) * col_w, hdr_h + box_h - 4.0, fill=palette.divider, tags=("fluent",))


for _attr_val in DatePicker.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = DatePicker
        DependencyProperty._registry[(DatePicker, _attr_val.name)] = _attr_val
