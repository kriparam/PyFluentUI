"""Fluent MediaPlayer control with transport bar and playback state machine."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_float


class MediaPlayer(Control):
    """Fluent media viewport and transport bar control (Play/Pause/Stop/Seek/Volume)."""

    source_property = DependencyProperty.register(
        "source", str, object, PropertyMetadata(default_value="", affects_render=True)
    )
    is_playing_property = DependencyProperty.register(
        "is_playing", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True)
    )
    volume_property = DependencyProperty.register(
        "volume", float, object, PropertyMetadata(default_value=1.0, coerce_value_callback=lambda _o, v: max(0.0, min(1.0, coerce_float(v))), affects_render=True)
    )
    is_muted_property = DependencyProperty.register(
        "is_muted", bool, object, PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True)
    )
    position_property = DependencyProperty.register(
        "position", float, object, PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: max(0.0, coerce_float(v)), affects_render=True)
    )
    duration_property = DependencyProperty.register(
        "duration", float, object, PropertyMetadata(default_value=100.0, coerce_value_callback=lambda _o, v: max(1.0, coerce_float(v)), affects_render=True)
    )

    source: str = source_property  # type: ignore[assignment]
    is_playing: bool = is_playing_property  # type: ignore[assignment]
    volume: float = volume_property  # type: ignore[assignment]
    is_muted: bool = is_muted_property  # type: ignore[assignment]
    position: float = position_property  # type: ignore[assignment]
    duration: float = duration_property  # type: ignore[assignment]

    media_opened: Event[EventArgs] = Event()
    media_ended: Event[EventArgs] = Event()
    playback_state_changed: Event[EventArgs] = Event()

    def __init__(self, source: str = "", **kwargs: Any) -> None:
        self._play_rect: Rect | None = None
        self._mute_rect: Rect | None = None
        self._seek_rect: Rect | None = None
        super().__init__(source=source, **kwargs)

    def play(self) -> None:
        if not self.is_playing:
            self.is_playing = True
            self.playback_state_changed(EventArgs())

    def pause(self) -> None:
        if self.is_playing:
            self.is_playing = False
            self.playback_state_changed(EventArgs())

    def stop(self) -> None:
        self.is_playing = False
        self.position = 0.0
        self.playback_state_changed(EventArgs())

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if not (was_pressed and args is not None and self.is_enabled):
            return
        if self._play_rect and self._play_rect.contains(args.position):
            self.pause() if self.is_playing else self.play()
        elif self._mute_rect and self._mute_rect.contains(args.position):
            self.is_muted = not self.is_muted
        elif self._seek_rect and self._seek_rect.contains(args.position):
            ratio = (args.position.x - self._seek_rect.x) / max(1.0, self._seek_rect.width)
            self.position = max(0.0, min(self.duration, ratio * self.duration))

    def measure_override(self, available_size: Size) -> Size:
        return Size(420.0, 240.0)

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

        bar_h = 44.0
        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=6.0, fill="#111111", outline=palette.border, outline_width=1.0,
        )
        renderer.draw_text_aligned(
            canvas, self.source or "No media source", 12.0, 0.0, max(0.0, self.actual_width - 24.0), max(24.0, self.actual_height - bar_h),
            color="#cccccc", font=make_tk_font(self.font_family, 13, "normal"),
        )

        by = max(0.0, self.actual_height - bar_h)
        canvas.create_rectangle(1.0, by, max(2.0, self.actual_width - 1.0), self.actual_height - 1.0, fill=palette.layer, outline="", tags=("fluent",))
        self._play_rect = Rect(8.0, by + 6.0, 32.0, 32.0)
        renderer.draw_text_aligned(
            canvas, "⏸" if self.is_playing else "▶", 8.0, by + 6.0, 32.0, 32.0,
            color=palette.text_primary, font=make_tk_font(self.font_family, 13, "normal"),
        )

        self._mute_rect = Rect(max(44.0, self.actual_width - 42.0), by + 6.0, 32.0, 32.0)
        renderer.draw_text_aligned(
            canvas, "🔇" if self.is_muted else "🔊", self._mute_rect.x, self._mute_rect.y, 32.0, 32.0,
            color=palette.text_primary, font=make_tk_font(self.font_family, 13, "normal"),
        )

        sx = 48.0
        sw = max(40.0, self._mute_rect.x - sx - 12.0)
        sy = by + bar_h / 2.0 - 2.0
        self._seek_rect = Rect(sx, by + 8.0, sw, 28.0)
        renderer.draw_rounded_rect(canvas, sx, sy, sw, 4.0, radius=2.0, fill=palette.control_border, outline="")
        ratio = max(0.0, min(1.0, self.position / max(1.0, self.duration)))
        if ratio > 0:
            renderer.draw_rounded_rect(canvas, sx, sy, sw * ratio, 4.0, radius=2.0, fill=palette.accent, outline="")


for _attr_val in MediaPlayer.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = MediaPlayer
        DependencyProperty._registry[(MediaPlayer, _attr_val.name)] = _attr_val
