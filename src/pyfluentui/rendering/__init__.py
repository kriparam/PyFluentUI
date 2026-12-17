"""Rendering engine abstractions: RenderTarget, DrawingContext, RenderNode, Caching, and AnimationManager."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any, Callable

from pyfluentui.platforms import get_platform
from pyfluentui.styling.animations import PropertyAnimation, ease_out_cubic
from pyfluentui.styling.resources import find_resource
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import CornerRadius, HorizontalAlignment, Size, Thickness, VerticalAlignment


@dataclass(slots=True)
class RenderTarget:
    """Represents a surface capable of receiving drawing commands."""

    native: Any
    width: float
    height: float
    dpi_scale: float = 1.0


@dataclass(slots=True)
class RenderNode:
    """Declarative draw operation stored in a retained render tree."""

    op: str
    params: dict[str, Any] = field(default_factory=dict)


class DrawingContext:
    """Immediate/retained drawing command facade delegating to an underlying Renderer."""

    def __init__(self, target: RenderTarget, renderer: Any) -> None:
        self.target = target
        self.renderer = renderer
        self.nodes: list[RenderNode] = []
        self._clip_rect: tuple[float, float, float, float] | None = None

    def push_clip(self, x: float, y: float, w: float, h: float) -> None:
        self._clip_rect = (x, y, w, h)

    def pop_clip(self) -> None:
        self._clip_rect = None

    def draw_rounded_rectangle(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        radius: CornerRadius | float = 4.0,
        fill: str = "",
        outline: str = "",
        outline_width: float = 1.0,
    ) -> None:
        self.nodes.append(
            RenderNode(
                "rounded_rect",
                {"x": x, "y": y, "width": width, "height": height, "radius": radius, "fill": fill, "outline": outline, "outline_width": outline_width},
            )
        )
        if self.renderer is not None:
            self.renderer.draw_rounded_rect(
                self.target.native, x, y, width, height,
                radius=radius, fill=fill, outline=outline, outline_width=outline_width,
            )

    def draw_shadow(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        radius: CornerRadius | float = 6.0,
        shadow_color: str = "#dcdcdc",
        layers: int = 2,
    ) -> None:
        self.nodes.append(RenderNode("shadow", {"x": x, "y": y, "width": width, "height": height}))
        if self.renderer is not None and hasattr(self.renderer, "draw_elevation_shadow"):
            self.renderer.draw_elevation_shadow(
                self.target.native, x, y, width, height, radius=radius, shadow_color=shadow_color, layers=layers
            )

    def draw_text(
        self,
        text: str,
        x: float,
        y: float,
        width: float,
        height: float,
        color: str,
        font_family: str | None = None,
        font_size: float = 14.0,
        font_weight: str = "normal",
        h_align: HorizontalAlignment = HorizontalAlignment.LEFT,
        v_align: VerticalAlignment = VerticalAlignment.CENTER,
        wrap_width: float | None = None,
    ) -> None:
        self.nodes.append(RenderNode("text", {"text": text, "x": x, "y": y}))
        if self.renderer is not None:
            self.renderer.draw_text_aligned(
                self.target.native,
                text=text,
                x=x,
                y=y,
                width=width,
                height=height,
                color=color,
                font=make_tk_font(font_family, font_size, font_weight),
                h_align=h_align,
                v_align=v_align,
                wrap_width=wrap_width,
            )

    def draw_icon(self, symbol_or_source: Any, x: float, y: float, size: float, color: str) -> None:
        self.nodes.append(RenderNode("icon", {"icon": symbol_or_source, "x": x, "y": y, "size": size}))
        if self.renderer is not None and hasattr(self.renderer, "draw_vector_icon"):
            self.renderer.draw_vector_icon(self.target.native, symbol_or_source, x, y, size, color)


class Renderer:
    """Coordinates render caching (dirty signature checks) and DrawingContext execution."""

    def __init__(self, canvas_renderer: Any = None) -> None:
        self.canvas_renderer = canvas_renderer
        self._render_signatures: dict[int, tuple[Any, ...]] = {}

    def should_redraw(self, element: Any, signature: tuple[Any, ...]) -> bool:
        eid = id(element)
        prev = self._render_signatures.get(eid)
        if prev == signature:
            return False
        self._render_signatures[eid] = signature
        return True

    def invalidate(self, element: Any) -> None:
        self._render_signatures.pop(id(element), None)

    def begin(self, native: Any, width: float, height: float) -> DrawingContext:
        if self.canvas_renderer is not None:
            self.canvas_renderer.clear(native)
        return DrawingContext(RenderTarget(native, width, height), self.canvas_renderer)


class TextRenderer:
    """Cross-platform text measurement and Tk font wrapper."""

    @staticmethod
    def measure(
        backend: Any,
        text: str,
        font_family: str | None,
        font_size: float,
        font_weight: str = "normal",
        max_width: float | None = None,
    ) -> Size:
        if backend is not None:
            return backend.measure_text(text, font_family or "", font_size, font_weight, max_width=max_width)
        char_w = font_size * 0.54
        return Size(len(text) * char_w, font_size * 1.35)


class ImageRenderer:
    """LRU cache for resized images to avoid recreating Tk PhotoImages every frame."""

    def __init__(self, capacity: int = 64) -> None:
        self._capacity = capacity
        self._cache: OrderedDict[tuple[Any, ...], Any] = OrderedDict()

    def get_or_put(self, key: tuple[Any, ...], factory: Callable[[], Any]) -> Any:
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        val = factory()
        self._cache[key] = val
        if len(self._cache) > self._capacity:
            self._cache.popitem(last=False)
        return val

    def clear(self) -> None:
        self._cache.clear()


class ThemeResolver:
    """Centralized theme color & token resolver."""

    @staticmethod
    def palette():
        return ThemeManager.instance().palette

    @staticmethod
    def tokens():
        return ThemeManager.instance().tokens


class ResourceResolver:
    """Centralized resource dictionary lookup."""

    @staticmethod
    def resolve(element: Any, key: str, default: Any = None) -> Any:
        return find_resource(element, key, default)


class AnimationManager:
    """Coordinates active cancellable animations while honoring reduced-motion preferences."""

    def __init__(self) -> None:
        self._active: dict[str, PropertyAnimation] = {}

    @property
    def reduced_motion(self) -> bool:
        return get_platform().capabilities.reduced_motion

    def start(
        self,
        key: str,
        duration_ms: int,
        on_frame: Callable[[float], None],
        scheduler: Callable[[int, Callable[[], None]], object] | None = None,
        on_complete: Callable[[], None] | None = None,
        easing: Callable[[float], float] = ease_out_cubic,
    ) -> PropertyAnimation:
        self.cancel(key)
        effective_ms = 1 if self.reduced_motion else duration_ms
        eff_scheduler = None if self.reduced_motion else scheduler
        anim = PropertyAnimation(
            duration_ms=effective_ms,
            on_frame=on_frame,
            scheduler=eff_scheduler,
            on_complete=on_complete,
            easing=easing,
        )
        self._active[key] = anim
        anim.start()
        return anim

    def cancel(self, key: str) -> None:
        anim = self._active.pop(key, None)
        if anim is not None:
            anim.cancel()

    def cancel_all(self) -> None:
        for anim in list(self._active.values()):
            anim.cancel()
        self._active.clear()


from pyfluentui.rendering.control_renderers import (  # noqa: E402
    CheckBoxRenderer,
    ProgressRingRenderer,
    RadioButtonRenderer,
    clear_indicator_cache,
    draw_fluent_focus_ring,
)


__all__ = [
    "AnimationManager",
    "CheckBoxRenderer",
    "DrawingContext",
    "ImageRenderer",
    "ProgressRingRenderer",
    "RadioButtonRenderer",
    "RenderNode",
    "RenderTarget",
    "Renderer",
    "ResourceResolver",
    "TextRenderer",
    "ThemeResolver",
    "clear_indicator_cache",
    "draw_fluent_focus_ring",
]
