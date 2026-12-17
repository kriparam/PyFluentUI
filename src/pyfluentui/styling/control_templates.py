"""ControlTemplate, VisualStateManager, StyleResolver, and ControlRenderer architecture."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.colors import ColorPalette
from pyfluentui.styling.geometry_tokens import ControlGeometrySpec, GeometryResolver
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import TypographyToken, TypographyTokenResolver


@dataclass(slots=True)
class ControlStyle:
    """Resolved visual style snapshot combining palette, geometry, typography, and state."""

    control_key: str
    geometry: ControlGeometrySpec
    typography: TypographyToken
    palette: ColorPalette
    visual_state: str
    extra: dict[str, Any] = field(default_factory=dict)


class ThemeResourceResolver:
    """Resolves semantic colors cleanly from active ColorPalette or element ResourceDictionary."""

    @staticmethod
    def resolve_color(element: Any, token_name: str, explicit_brush: Any = None) -> str:
        palette = ThemeManager.instance().palette
        fallback = getattr(palette, token_name, palette.text_primary)
        if explicit_brush is not None:
            return resolve_brush_color(explicit_brush, fallback)
        if element is not None and hasattr(element, "try_find_resource"):
            found = element.try_find_resource(token_name)
            if isinstance(found, str) and found:
                return found
        return fallback


class VisualStateManager:
    """Coordinates named VisualState transitions independently of control behavior."""

    STATE_GROUPS: dict[str, tuple[str, ...]] = {
        "button": ("Normal", "PointerOver", "Pressed", "Focused", "Disabled"),
        "text_box": ("Normal", "PointerOver", "Focused", "ReadOnly", "Error", "Disabled"),
        "selection": ("Normal", "PointerOver", "Pressed", "Checked", "Indeterminate", "Focused", "Disabled"),
        "navigation": ("Normal", "PointerOver", "Pressed", "Selected", "Disabled"),
    }

    @classmethod
    def get_active_states(cls, control: Any) -> list[str]:
        states: list[str] = [str(getattr(control, "current_visual_state", "Normal").value if hasattr(getattr(control, "current_visual_state", None), "value") else getattr(control, "current_visual_state", "Normal"))]
        if getattr(control, "is_focused", False):
            states.append("Focused")
        if getattr(control, "is_read_only", False):
            states.append("ReadOnly")
        if getattr(control, "is_checked", None) is True or getattr(control, "is_on", False) is True:
            states.append("Checked")
        elif getattr(control, "is_checked", False) is None:
            states.append("Indeterminate")
        vstate = str(getattr(control, "validation_state", "normal")).lower()
        if vstate in {"error", "warning", "valid"}:
            states.append(vstate.capitalize())
        return states


class StyleResolver:
    """Combines ThemeResourceResolver, GeometryResolver, and TypographyTokenResolver."""

    @classmethod
    def resolve(cls, control: Any, control_key: str) -> ControlStyle:
        palette = ThemeManager.instance().palette
        geom = GeometryResolver.resolve(control_key)
        typo = TypographyTokenResolver.resolve(
            control_key, getattr(control, "font_family", None)
        )
        vs = VisualStateManager.get_active_states(control)[0]
        return ControlStyle(
            control_key=control_key,
            geometry=geom,
            typography=typo,
            palette=palette,
            visual_state=vs,
        )


class ControlRenderer:
    """Base strategy for control-family Fluent rendering delegating to CanvasRenderer."""

    def __init__(self, control_key: str) -> None:
        self.control_key = control_key

    def resolve_style(self, control: Any) -> ControlStyle:
        return StyleResolver.resolve(control, self.control_key)

    def render(self, control: Any, backend: Any, host: Any) -> None:
        raise NotImplementedError


class ControlTemplate:
    """Allows replacing or customizing a Control's visual rendering pipeline."""

    def __init__(
        self,
        target_type: type[Any],
        build_fn: Callable[[Any, Any], None],
    ) -> None:
        self.target_type = target_type
        self.build_fn = build_fn

    def render(self, control: Any, renderer: Any) -> None:
        self.build_fn(control, renderer)


__all__ = [
    "ControlRenderer",
    "ControlStyle",
    "ControlTemplate",
    "StyleResolver",
    "ThemeResourceResolver",
    "VisualStateManager",
]
