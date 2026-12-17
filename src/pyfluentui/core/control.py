"""Control and ContentControl base classes with visual states and Fluent appearance properties."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.core.ui_element import UIElement
from pyfluentui.styling.brushes import Brush, coerce_brush
from pyfluentui.styling.control_templates import ControlTemplate
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.utilities.dpi import get_system_font_family
from pyfluentui.utilities.geometry import CornerRadius, HorizontalAlignment, Size, Thickness, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_int, validate_positive


class VisualState(str, Enum):
    """Standard Fluent visual states for controls."""

    NORMAL = "Normal"
    POINTER_OVER = "PointerOver"
    PRESSED = "Pressed"
    DISABLED = "Disabled"
    FOCUSED = "Focused"


def _on_template_changed(control: Control, _args: Any) -> None:
    control.invalidate_visual()


class Control(UIElement):
    """Base class for themed, focusable, templatable WinUI-inspired controls."""

    background_property = DependencyProperty.register(
        "background",
        Brush,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_brush(v),
            affects_render=True,
        ),
    )
    foreground_property = DependencyProperty.register(
        "foreground",
        Brush,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_brush(v),
            inherits=True,
            affects_render=True,
        ),
    )
    border_brush_property = DependencyProperty.register(
        "border_brush",
        Brush,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_brush(v),
            affects_render=True,
        ),
    )
    border_thickness_property = DependencyProperty.register(
        "border_thickness",
        Thickness,
        object,
        PropertyMetadata(
            default_factory=lambda: Thickness(1.0),
            coerce_value_callback=lambda _o, v: Thickness.coerce(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
    padding_property = DependencyProperty.register(
        "padding",
        Thickness,
        object,
        PropertyMetadata(
            default_factory=lambda: Thickness(0.0),
            coerce_value_callback=lambda _o, v: Thickness.coerce(v),
            affects_measure=True,
            affects_render=True,
        ),
    )
    font_family_property = DependencyProperty.register(
        "font_family",
        str,
        object,
        PropertyMetadata(
            default_factory=get_system_font_family,
            inherits=True,
            affects_measure=True,
            affects_render=True,
        ),
    )
    font_size_property = DependencyProperty.register(
        "font_size",
        float,
        object,
        PropertyMetadata(
            default_value=14.0,
            validate_value_callback=validate_positive,
            inherits=True,
            affects_measure=True,
            affects_render=True,
        ),
    )
    font_weight_property = DependencyProperty.register(
        "font_weight",
        str,
        object,
        PropertyMetadata(
            default_value="normal",
            affects_measure=True,
            affects_render=True,
        ),
    )
    corner_radius_property = DependencyProperty.register(
        "corner_radius",
        CornerRadius,
        object,
        PropertyMetadata(
            default_factory=lambda: CornerRadius(4.0),
            coerce_value_callback=lambda _o, v: CornerRadius.coerce(v),
            affects_render=True,
        ),
    )
    horizontal_content_alignment_property = DependencyProperty.register(
        "horizontal_content_alignment",
        HorizontalAlignment,
        object,
        PropertyMetadata(
            default_value=HorizontalAlignment.CENTER,
            coerce_value_callback=lambda _o, v: HorizontalAlignment.coerce(v),
            affects_arrange=True,
            affects_render=True,
        ),
    )
    vertical_content_alignment_property = DependencyProperty.register(
        "vertical_content_alignment",
        VerticalAlignment,
        object,
        PropertyMetadata(
            default_value=VerticalAlignment.CENTER,
            coerce_value_callback=lambda _o, v: VerticalAlignment.coerce(v),
            affects_arrange=True,
            affects_render=True,
        ),
    )
    tab_index_property = DependencyProperty.register(
        "tab_index",
        int,
        object,
        PropertyMetadata(default_value=0, coerce_value_callback=lambda _o, v: coerce_int(v)),
    )
    is_tab_stop_property = DependencyProperty.register(
        "is_tab_stop",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    template_property = DependencyProperty.register(
        "template",
        ControlTemplate,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=_on_template_changed,
            affects_render=True,
        ),
    )

    background: Brush | None = background_property  # type: ignore[assignment]
    foreground: Brush | None = foreground_property  # type: ignore[assignment]
    border_brush: Brush | None = border_brush_property  # type: ignore[assignment]
    border_thickness: Thickness = border_thickness_property  # type: ignore[assignment]
    padding: Thickness = padding_property  # type: ignore[assignment]
    font_family: str = font_family_property  # type: ignore[assignment]
    font_size: float = font_size_property  # type: ignore[assignment]
    font_weight: str = font_weight_property  # type: ignore[assignment]
    corner_radius: CornerRadius = corner_radius_property  # type: ignore[assignment]
    horizontal_content_alignment: HorizontalAlignment = horizontal_content_alignment_property  # type: ignore[assignment]
    vertical_content_alignment: VerticalAlignment = vertical_content_alignment_property  # type: ignore[assignment]
    tab_index: int = tab_index_property  # type: ignore[assignment]
    is_tab_stop: bool = is_tab_stop_property  # type: ignore[assignment]
    template: ControlTemplate | None = template_property  # type: ignore[assignment]

    @property
    def current_visual_state(self) -> VisualState:
        """Compute active Fluent visual state from enabled/pointer/focus flags."""
        forced = getattr(self, "_preview_visual_state", None)
        if isinstance(forced, VisualState):
            return forced
        if not self.is_enabled:
            return VisualState.DISABLED
        if self._is_pressed:
            return VisualState.PRESSED
        if self._is_pointer_over:
            return VisualState.POINTER_OVER
        if self.is_focused:
            return VisualState.FOCUSED
        return VisualState.NORMAL

    @property
    def theme_palette(self):
        return ThemeManager.instance().palette

    def render(self) -> None:
        if self._backend is None or self._host is None:
            return
        if self.template is not None:
            self.template.render(self, self._backend.renderer)
        else:
            self.render_control(self._backend, self._host)
        self._visual_dirty = False

    def render_control(self, backend: Any, host: Any) -> None:
        """Override in subclasses to render Fluent visuals via backend/CanvasRenderer."""
        return None


class ContentControl(Control):
    """Control that hosts arbitrary string or FrameworkElement content."""

    content_property = DependencyProperty.register(
        "content",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, a: o._on_content_changed(a.old_value, a.new_value),
            affects_measure=True,
            affects_render=True,
        ),
    )

    content: Any = content_property  # type: ignore[assignment]

    def _on_content_changed(self, old_value: Any, new_value: Any) -> None:
        if isinstance(old_value, FrameworkElement):
            old_value.set_parent(None)
        if isinstance(new_value, FrameworkElement):
            new_value.set_parent(self)

    def _iter_child_elements(self) -> list[Any]:
        if isinstance(self.content, FrameworkElement):
            return [self.content]
        return []

    def measure_override(self, available_size: Size) -> Size:
        pad = self.padding
        if isinstance(self.content, FrameworkElement):
            inner = self.content.measure(
                Size(
                    max(0.0, available_size.width - pad.horizontal),
                    max(0.0, available_size.height - pad.vertical),
                )
            )
            return Size(inner.width + pad.horizontal, inner.height + pad.vertical)
        return Size(pad.horizontal, pad.vertical)

    def arrange_override(self, final_size: Size) -> Size:
        if isinstance(self.content, FrameworkElement):
            from pyfluentui.utilities.geometry import Rect

            pad = self.padding
            inner_rect = Rect(
                pad.left,
                pad.top,
                max(0.0, final_size.width - pad.horizontal),
                max(0.0, final_size.height - pad.vertical),
            )
            self.content.arrange(inner_rect)
        return final_size


for _cls in (Control, ContentControl):
    for _attr_val in _cls.__dict__.values():
        if isinstance(_attr_val, DependencyProperty):
            _attr_val.owner_type = _cls
            DependencyProperty._registry[(_cls, _attr_val.name)] = _attr_val
