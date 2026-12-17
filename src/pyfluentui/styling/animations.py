"""Lightweight UI-thread animation helpers for Fluent transitions."""

from __future__ import annotations

from typing import Callable

from pyfluentui.utilities.helpers import parse_hex_color, format_hex_color


def lerp(start: float, end: float, t: float) -> float:
    """Linear interpolation clamped to [0, 1]."""
    t = max(0.0, min(1.0, t))
    return start + (end - start) * t


def ease_out_cubic(t: float) -> float:
    """Fluent-style deceleration easing curve."""
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def interpolate_color(start_hex: str, end_hex: str, t: float) -> str:
    """Interpolate smoothly between two hex colors."""
    try:
        r1, g1, b1, _ = parse_hex_color(start_hex)
        r2, g2, b2, _ = parse_hex_color(end_hex)
    except ValueError:
        return end_hex if t >= 0.5 else start_hex
    return format_hex_color(
        int(round(lerp(r1, r2, t))),
        int(round(lerp(g1, g2, t))),
        int(round(lerp(b1, b2, t))),
    )


class PropertyAnimation:
    """Frame-stepped animation driven by a scheduler (e.g., Dispatcher.invoke_after)."""

    def __init__(
        self,
        duration_ms: int,
        on_frame: Callable[[float], None],
        scheduler: Callable[[int, Callable[[], None]], object] | None = None,
        on_complete: Callable[[], None] | None = None,
        easing: Callable[[float], float] = ease_out_cubic,
        fps: int = 60,
    ) -> None:
        self.duration_ms = max(1, duration_ms)
        self.on_frame = on_frame
        self.scheduler = scheduler
        self.on_complete = on_complete
        self.easing = easing
        self.step_ms = max(12, int(1000 / fps))
        self._elapsed = 0
        self._cancelled = False

    def start(self) -> None:
        if self.scheduler is None:
            self.on_frame(1.0)
            if self.on_complete:
                self.on_complete()
            return
        self._tick()

    def cancel(self) -> None:
        self._cancelled = True

    def _tick(self) -> None:
        if self._cancelled:
            return
        progress = min(1.0, self._elapsed / self.duration_ms)
        self.on_frame(self.easing(progress))
        if progress >= 1.0:
            if self.on_complete:
                self.on_complete()
            return
        self._elapsed += self.step_ms
        if self.scheduler is not None:
            self.scheduler(self.step_ms, self._tick)
