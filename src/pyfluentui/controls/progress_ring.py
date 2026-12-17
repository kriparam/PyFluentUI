"""Fluent ProgressRing circular loading indicator control."""

from __future__ import annotations

import time
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.platforms import get_platform
from pyfluentui.rendering.control_renderers import ProgressRingRenderer
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.utilities.geometry import Size, Visibility
from pyfluentui.utilities.validation import coerce_bool, coerce_float


class ProgressRing(Control):
    """WinUI 3 ProgressRing supporting animated indeterminate and determinate modes."""

    _RENDERER = ProgressRingRenderer()
    _CYCLE_SEC = 2.0
    _FRAME_MS = 25

    is_active_property = DependencyProperty.register(
        "is_active",
        bool,
        object,
        PropertyMetadata(
            default_value=True,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, _a: o._sync_animation_state(),
            affects_render=True,
        ),
    )
    is_indeterminate_property = DependencyProperty.register(
        "is_indeterminate",
        bool,
        object,
        PropertyMetadata(
            default_value=True,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            property_changed_callback=lambda o, _a: o._on_mode_changed(),
            affects_render=True,
        ),
    )
    minimum_property = DependencyProperty.register(
        "minimum",
        float,
        object,
        PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True),
    )
    maximum_property = DependencyProperty.register(
        "maximum",
        float,
        object,
        PropertyMetadata(default_value=100.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True),
    )
    value_property = DependencyProperty.register(
        "value",
        float,
        object,
        PropertyMetadata(default_value=0.0, coerce_value_callback=lambda _o, v: coerce_float(v), affects_render=True),
    )

    is_active: bool = is_active_property  # type: ignore[assignment]
    is_indeterminate: bool = is_indeterminate_property  # type: ignore[assignment]
    minimum: float = minimum_property  # type: ignore[assignment]
    maximum: float = maximum_property  # type: ignore[assignment]
    value: float = value_property  # type: ignore[assignment]

    def __init__(self, is_active: bool = True, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        if "width" not in kwargs:
            kwargs["width"] = 32.0
        if "height" not in kwargs:
            kwargs["height"] = 32.0
        self._phase: float = 0.2
        self._last_tick_ts: float | None = None
        self._anim_token: Any = None
        self._ring_track_id: Any = None
        self._ring_arc_id: Any = None
        self._ring_canvas_id: Any = None
        super().__init__(is_active=is_active, **kwargs)

    @property
    def is_animating(self) -> bool:
        return self._anim_token is not None

    def _on_mode_changed(self) -> None:
        self._RENDERER.reset_items(self)
        self._sync_animation_state()

    def _on_dependency_property_changed(self, dp: DependencyProperty[Any], old_value: Any, new_value: Any) -> None:
        super()._on_dependency_property_changed(dp, old_value, new_value)
        if dp.name in {"visibility", "is_enabled"}:
            self._sync_animation_state()

    def _should_animate(self) -> bool:
        if not (self.is_active and self.is_indeterminate and self.is_enabled and self.is_loaded):
            return False
        if self.visibility != Visibility.VISIBLE:
            return False
        if self._backend is None or self._host is None:
            return False
        try:
            if get_platform().capabilities.reduced_motion:
                self._phase = 0.25
                return False
        except Exception:
            pass
        return True

    def _sync_animation_state(self) -> None:
        if self._should_animate():
            self._start_anim()
        else:
            self._stop_anim()
            if self._backend is not None and self._host is not None:
                self.invalidate_visual()

    def _attach_tree(self, backend: Any, window: Any) -> None:
        super()._attach_tree(backend, window)
        native = getattr(self._host, "native", None)
        if native is not None and hasattr(native, "bind"):
            try:
                native.bind("<Destroy>", lambda _ev: self._stop_anim(), add="+")
            except Exception:
                pass

    def _detach_tree(self) -> None:
        self._stop_anim()
        self._RENDERER.reset_items(self)
        super()._detach_tree()

    def on_loaded(self) -> None:
        self._sync_animation_state()

    def on_unloaded(self) -> None:
        self._stop_anim()
        self._RENDERER.reset_items(self)

    def on_theme_changed(self) -> None:
        self._RENDERER.reset_items(self)
        super().on_theme_changed()

    def _start_anim(self) -> None:
        if self._anim_token is not None or not self._should_animate():
            return
        self._last_tick_ts = time.monotonic()
        self._anim_token = self._backend.invoke_after(self._FRAME_MS, self._tick)

    def _tick(self) -> None:
        self._anim_token = None
        if not self._should_animate():
            self._last_tick_ts = None
            return
        native = getattr(self._host, "native", None)
        if native is not None and hasattr(native, "winfo_exists"):
            try:
                if not native.winfo_exists():
                    self._stop_anim()
                    return
            except Exception:
                self._stop_anim()
                return

        now = time.monotonic()
        prev = self._last_tick_ts if self._last_tick_ts is not None else now
        raw_dt = now - prev
        dt = (self._FRAME_MS / 1000.0) if raw_dt < 0.004 else min(0.15, raw_dt)
        self._last_tick_ts = now
        self._phase = (self._phase + dt / self._CYCLE_SEC) % 1.0
        self.render()
        if self._should_animate():
            self._anim_token = self._backend.invoke_after(self._FRAME_MS, self._tick)

    def _stop_anim(self) -> None:
        token = self._anim_token
        self._anim_token = None
        self._last_tick_ts = None
        if token is not None and self._backend is not None:
            self._backend.cancel_scheduled(token)

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("progress_ring")
        w = self.width if self.width is not None else geom.default_height
        h = self.height if self.height is not None else geom.default_height
        return Size(max(12.0, w), max(12.0, h))

    def render_control(self, backend: Any, host: Any) -> None:
        parent_bg = resolve_parent_background(self)
        self._RENDERER.render(self, backend, host, parent_bg)


for _attr_val in ProgressRing.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = ProgressRing
        DependencyProperty._registry[(ProgressRing, _attr_val.name)] = _attr_val
