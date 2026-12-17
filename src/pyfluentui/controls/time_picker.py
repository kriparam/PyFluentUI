"""Fluent TimePicker control supporting 12-hour and 24-hour selection."""

from __future__ import annotations

import datetime
from typing import Any

from pyfluentui.controls._helpers import resolve_interactive_colors, resolve_parent_background
from pyfluentui.controls.combo_box import ComboBox
from pyfluentui.controls.flyout import Flyout
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.layout.stack_panel import StackPanel
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Orientation, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_int


class TimePicker(Control):
    """Fluent time selector with Hour / Minute / Period segments."""

    time_property = DependencyProperty.register(
        "time",
        Any,
        object,
        PropertyMetadata(
            default_factory=lambda: datetime.time(9, 0),
            property_changed_callback=lambda o, _a: o.time_changed(EventArgs()),
            affects_render=True,
        ),
    )
    clock_identifier_property = DependencyProperty.register(
        "clock_identifier", str, object, PropertyMetadata(default_value="12HourClock", affects_render=True)
    )
    minute_increment_property = DependencyProperty.register(
        "minute_increment", int, object, PropertyMetadata(default_value=1, coerce_value_callback=lambda _o, v: max(1, coerce_int(v)))
    )
    header_property = DependencyProperty.register(
        "header", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )

    time: datetime.time = time_property  # type: ignore[assignment]
    clock_identifier: str = clock_identifier_property  # type: ignore[assignment]
    minute_increment: int = minute_increment_property  # type: ignore[assignment]
    header: str = header_property  # type: ignore[assignment]

    time_changed: Event[EventArgs] = Event()

    def __init__(self, time: datetime.time | None = None, header: str = "", **kwargs: Any) -> None:
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand"
        self._flyout: Flyout | None = None
        super().__init__(time=time or datetime.time(9, 0), header=header, **kwargs)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self._open_picker()

    def _open_picker(self) -> None:
        is_24 = self.clock_identifier == "24HourClock"
        hours = [f"{h:02d}" for h in range(24)] if is_24 else [f"{h:02d}" for h in range(1, 13)]
        mins = [f"{m:02d}" for m in range(0, 60, max(1, self.minute_increment))]

        row = StackPanel(orientation=Orientation.HORIZONTAL, spacing=8)
        cur_h = self.time.hour if is_24 else (self.time.hour % 12 or 12)
        h_box = ComboBox(items=hours, selected_index=hours.index(f"{cur_h:02d}") if f"{cur_h:02d}" in hours else 0, width=72)
        m_str = f"{self.time.minute:02d}"
        m_box = ComboBox(items=mins, selected_index=mins.index(m_str) if m_str in mins else 0, width=72)
        row.add_child(h_box)
        row.add_child(m_box)

        p_box: ComboBox | None = None
        if not is_24:
            p_box = ComboBox(items=["AM", "PM"], selected_index=0 if self.time.hour < 12 else 1, width=72)
            row.add_child(p_box)

        def _apply(_s: Any = None, _e: Any = None) -> None:
            hh = int(h_box.selected_item or 0)
            mm = int(m_box.selected_item or 0)
            if not is_24 and p_box is not None:
                is_pm = (p_box.selected_item == "PM")
                if hh == 12:
                    hh = 12 if is_pm else 0
                elif is_pm:
                    hh += 12
            self.time = datetime.time(hh % 24, mm % 60)

        h_box.selection_changed += _apply
        m_box.selection_changed += _apply
        if p_box is not None:
            p_box.selection_changed += _apply

        self._flyout = Flyout(content=row)
        self._flyout.show_at(self)

    def measure_override(self, available_size: Size) -> Size:
        hdr_h = 22.0 if self.header else 0.0
        return Size(220.0, hdr_h + 32.0)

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

        t = self.time
        if self.clock_identifier == "24HourClock":
            segs = [f"{t.hour:02d}", f"{t.minute:02d}"]
        else:
            h12 = t.hour % 12 or 12
            segs = [f"{h12:02d}", f"{t.minute:02d}", "PM" if t.hour >= 12 else "AM"]

        col_w = self.actual_width / len(segs)
        for idx, s in enumerate(segs):
            renderer.draw_text_aligned(
                canvas, s, idx * col_w, hdr_h, col_w, box_h,
                color=fg, font=make_tk_font(self.font_family, self.font_size, "normal"),
            )
            if idx < len(segs) - 1:
                canvas.create_line((idx + 1) * col_w, hdr_h + 4.0, (idx + 1) * col_w, hdr_h + box_h - 4.0, fill=palette.divider, tags=("fluent",))


for _attr_val in TimePicker.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = TimePicker
        DependencyProperty._registry[(TimePicker, _attr_val.name)] = _attr_val
