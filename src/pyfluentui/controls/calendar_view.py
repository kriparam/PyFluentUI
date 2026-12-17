"""Fluent CalendarView month calendar control."""

from __future__ import annotations

import calendar
import datetime
from dataclasses import dataclass
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment


@dataclass(slots=True)
class CalendarViewSelectedDatesChangedEventArgs(EventArgs):
    """Arguments emitted when selected dates change in CalendarView."""

    added_dates: list[datetime.date]
    removed_dates: list[datetime.date]


class CalendarView(Control):
    """Fluent interactive month calendar control."""

    selected_dates_changed: Event[CalendarViewSelectedDatesChangedEventArgs] = Event()

    def __init__(
        self,
        display_date: datetime.date | None = None,
        selected_date: datetime.date | None = None,
        **kwargs: Any,
    ) -> None:
        self.display_date: datetime.date = display_date or selected_date or datetime.date.today()
        self.selected_dates: list[datetime.date] = [selected_date] if selected_date else []
        self._prev_rect: Rect | None = None
        self._next_rect: Rect | None = None
        self._day_hits: list[tuple[Rect, datetime.date]] = []
        super().__init__(**kwargs)

    @property
    def selected_date(self) -> datetime.date | None:
        return self.selected_dates[0] if self.selected_dates else None

    @selected_date.setter
    def selected_date(self, d: datetime.date | None) -> None:
        old = list(self.selected_dates)
        self.selected_dates = [d] if d is not None else []
        if d is not None:
            self.display_date = d
        self.selected_dates_changed(CalendarViewSelectedDatesChangedEventArgs(self.selected_dates, old))
        self.invalidate_visual()

    def next_month(self) -> None:
        y, m = self.display_date.year, self.display_date.month
        self.display_date = datetime.date(y + (1 if m == 12 else 0), 1 if m == 12 else m + 1, 1)
        self.invalidate_visual()

    def prev_month(self) -> None:
        y, m = self.display_date.year, self.display_date.month
        self.display_date = datetime.date(y - (1 if m == 1 else 0), 12 if m == 1 else m - 1, 1)
        self.invalidate_visual()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        if self._prev_rect and self._prev_rect.contains(args.position):
            self.prev_month()
        elif self._next_rect and self._next_rect.contains(args.position):
            self.next_month()
        else:
            for rect, day in self._day_hits:
                if rect.contains(args.position):
                    self.selected_date = day
                    break

    def measure_override(self, available_size: Size) -> Size:
        return Size(296.0, 296.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        self._day_hits.clear()
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=8.0, fill=palette.layer_alt, outline=palette.border, outline_width=1.0,
        )
        month_title = self.display_date.strftime("%B %Y")
        renderer.draw_text_aligned(
            canvas, month_title, 16.0, 8.0, self.actual_width - 88.0, 32.0,
            color=palette.text_primary, font=make_tk_font(self.font_family, 14, "semibold"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
        )
        self._prev_rect = Rect(self.actual_width - 70.0, 8.0, 28.0, 32.0)
        self._next_rect = Rect(self.actual_width - 38.0, 8.0, 28.0, 32.0)
        renderer.draw_chevron(canvas, self._prev_rect.x + 14.0, 24.0, 8.0, palette.text_secondary, direction="up")
        renderer.draw_chevron(canvas, self._next_rect.x + 14.0, 24.0, 8.0, palette.text_secondary, direction="down")

        col_w = (self.actual_width - 20.0) / 7.0
        for i, wd in enumerate(["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"]):
            renderer.draw_text_aligned(
                canvas, wd, 10.0 + i * col_w, 46.0, col_w, 24.0,
                color=palette.text_secondary, font=make_tk_font(self.font_family, 11, "semibold"),
            )

        cal = calendar.Calendar(firstweekday=6)
        weeks = cal.monthdatescalendar(self.display_date.year, self.display_date.month)
        row_h = (self.actual_height - 78.0) / max(1, len(weeks))
        today = datetime.date.today()

        for r, week in enumerate(weeks):
            for c, d in enumerate(week):
                x = 10.0 + c * col_w
                y = 72.0 + r * row_h
                rect = Rect(x, y, col_w, row_h)
                self._day_hits.append((rect, d))
                is_sel = d in self.selected_dates
                is_today = d == today
                in_month = d.month == self.display_date.month
                if is_sel or is_today:
                    rad = min(col_w, row_h) * 0.42
                    cx, cy = x + col_w / 2.0, y + row_h / 2.0
                    canvas.create_oval(
                        cx - rad, cy - rad, cx + rad, cy + rad,
                        fill=palette.accent if is_sel else "",
                        outline=palette.accent,
                        width=1.5,
                        tags=("fluent",),
                    )
                fg = palette.text_on_accent if is_sel else (palette.text_primary if in_month else palette.text_disabled)
                renderer.draw_text_aligned(
                    canvas, str(d.day), x, y, col_w, row_h,
                    color=fg, font=make_tk_font(self.font_family, 12, "semibold" if (is_sel or is_today) else "normal"),
                )
