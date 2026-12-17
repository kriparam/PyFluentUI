"""FrameworkElement base class implementing layout sizing, lifecycle, styling, and resources."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.logical_tree import LogicalTreeHelper
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs
from pyfluentui.styling.resource_dictionary import ResourceDictionary
from pyfluentui.styling.resources import find_resource
from pyfluentui.styling.styles import Style
from pyfluentui.utilities.geometry import (
    HorizontalAlignment,
    Rect,
    Size,
    Thickness,
    VerticalAlignment,
    Visibility,
)
from pyfluentui.utilities.helpers import invoke_callback, to_snake_case
from pyfluentui.utilities.validation import coerce_bool, coerce_opacity, coerce_optional_float, validate_non_negative


def _on_style_changed(element: FrameworkElement, args: Any) -> None:
    if isinstance(args.new_value, Style):
        args.new_value.apply(element)


class FrameworkElement(DependencyObject):
    """Base class for all layout-participating UI elements in PyFluentUI."""

    name_property = DependencyProperty.register(
        "name",
        str,
        object,  # finalized after class body if needed; owner_type updated below
        PropertyMetadata(default_value=None),
    )
    width_property = DependencyProperty.register(
        "width",
        float,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_optional_float(v),
            affects_measure=True,
        ),
    )
    height_property = DependencyProperty.register(
        "height",
        float,
        object,
        PropertyMetadata(
            default_value=None,
            coerce_value_callback=lambda _o, v: coerce_optional_float(v),
            affects_measure=True,
        ),
    )
    min_width_property = DependencyProperty.register(
        "min_width",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            validate_value_callback=validate_non_negative,
            affects_measure=True,
        ),
    )
    min_height_property = DependencyProperty.register(
        "min_height",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            validate_value_callback=validate_non_negative,
            affects_measure=True,
        ),
    )
    max_width_property = DependencyProperty.register(
        "max_width",
        float,
        object,
        PropertyMetadata(
            default_value=math.inf,
            validate_value_callback=validate_non_negative,
            affects_measure=True,
        ),
    )
    max_height_property = DependencyProperty.register(
        "max_height",
        float,
        object,
        PropertyMetadata(
            default_value=math.inf,
            validate_value_callback=validate_non_negative,
            affects_measure=True,
        ),
    )
    margin_property = DependencyProperty.register(
        "margin",
        Thickness,
        object,
        PropertyMetadata(
            default_factory=lambda: Thickness(0.0),
            coerce_value_callback=lambda _o, v: Thickness.coerce(v),
            affects_measure=True,
        ),
    )
    horizontal_alignment_property = DependencyProperty.register(
        "horizontal_alignment",
        HorizontalAlignment,
        object,
        PropertyMetadata(
            default_value=HorizontalAlignment.STRETCH,
            coerce_value_callback=lambda _o, v: HorizontalAlignment.coerce(v),
            affects_arrange=True,
        ),
    )
    vertical_alignment_property = DependencyProperty.register(
        "vertical_alignment",
        VerticalAlignment,
        object,
        PropertyMetadata(
            default_value=VerticalAlignment.STRETCH,
            coerce_value_callback=lambda _o, v: VerticalAlignment.coerce(v),
            affects_arrange=True,
        ),
    )
    visibility_property = DependencyProperty.register(
        "visibility",
        Visibility,
        object,
        PropertyMetadata(
            default_value=Visibility.VISIBLE,
            coerce_value_callback=lambda _o, v: Visibility.coerce(v),
            affects_measure=True,
            affects_arrange=True,
            affects_render=True,
        ),
    )
    is_enabled_property = DependencyProperty.register(
        "is_enabled",
        bool,
        object,
        PropertyMetadata(
            default_value=True,
            coerce_value_callback=lambda _o, v: coerce_bool(v),
            inherits=True,
            affects_render=True,
        ),
    )
    opacity_property = DependencyProperty.register(
        "opacity",
        float,
        object,
        PropertyMetadata(
            default_value=1.0,
            coerce_value_callback=lambda _o, v: coerce_opacity(v),
            affects_render=True,
        ),
    )
    tag_property = DependencyProperty.register(
        "tag",
        Any,
        object,
        PropertyMetadata(default_value=None, affects_render=False),
    )
    style_property = DependencyProperty.register(
        "style",
        Style,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=_on_style_changed,
            affects_measure=True,
            affects_render=True,
        ),
    )
    resources_property = DependencyProperty.register(
        "resources",
        ResourceDictionary,
        object,
        PropertyMetadata(default_factory=ResourceDictionary, affects_render=True),
    )
    data_context_property = DependencyProperty.register(
        "data_context",
        Any,
        object,
        PropertyMetadata(default_value=None, inherits=True, affects_render=False),
    )
    actual_width_property = DependencyProperty.register(
        "actual_width",
        float,
        object,
        PropertyMetadata(default_value=0.0, read_only=True, affects_render=False),
    )
    actual_height_property = DependencyProperty.register(
        "actual_height",
        float,
        object,
        PropertyMetadata(default_value=0.0, read_only=True, affects_render=False),
    )

    name: str | None = name_property  # type: ignore[assignment]
    width: float | None = width_property  # type: ignore[assignment]
    height: float | None = height_property  # type: ignore[assignment]
    min_width: float = min_width_property  # type: ignore[assignment]
    min_height: float = min_height_property  # type: ignore[assignment]
    max_width: float = max_width_property  # type: ignore[assignment]
    max_height: float = max_height_property  # type: ignore[assignment]
    margin: Thickness = margin_property  # type: ignore[assignment]
    horizontal_alignment: HorizontalAlignment = horizontal_alignment_property  # type: ignore[assignment]
    vertical_alignment: VerticalAlignment = vertical_alignment_property  # type: ignore[assignment]
    visibility: Visibility = visibility_property  # type: ignore[assignment]
    is_enabled: bool = is_enabled_property  # type: ignore[assignment]
    opacity: float = opacity_property  # type: ignore[assignment]
    tag: Any = tag_property  # type: ignore[assignment]
    style: Style | None = style_property  # type: ignore[assignment]
    resources: ResourceDictionary = resources_property  # type: ignore[assignment]
    data_context: Any = data_context_property  # type: ignore[assignment]
    actual_width: float = actual_width_property  # type: ignore[assignment]
    actual_height: float = actual_height_property  # type: ignore[assignment]

    loaded: Event[EventArgs] = Event()
    unloaded: Event[EventArgs] = Event()
    size_changed: Event[EventArgs] = Event()

    def __init__(self, **kwargs: Any) -> None:
        super().__init__()
        self._parent: FrameworkElement | None = None
        self._window: Any = None
        self._backend: Any = None
        self._host: Any = None
        self._is_loaded: bool = False
        self._desired_size: Size = Size(0.0, 0.0)
        self._layout_rect: Rect = Rect(0.0, 0.0, 0.0, 0.0)
        self._measure_dirty: bool = True
        self._arrange_dirty: bool = True
        self._visual_dirty: bool = True
        self._attached_values: dict[str, Any] = {}

        # Apply constructor keyword properties and event callbacks
        for key, value in kwargs.items():
            if value is None and key not in {"width", "height", "name", "tag", "data_context", "style", "is_checked"}:
                continue
            snake = to_snake_case(key)
            if snake.startswith("on_"):
                event_name = snake[3:]
                slot = getattr(self, event_name, None)
                if slot is not None and hasattr(slot, "add"):
                    slot.add(value)
                    continue
            self.set_property(snake, value)

    @property
    def parent(self) -> FrameworkElement | None:
        return self._parent

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    @property
    def desired_size(self) -> Size:
        return self._desired_size

    @property
    def layout_rect(self) -> Rect:
        return self._layout_rect

    def set_parent(self, parent: FrameworkElement | None) -> None:
        """Set logical/visual parent and propagate Window/Backend attachment."""
        if self._parent is parent:
            return
        old_dc = self.data_context
        old_parent = self._parent
        self._parent = parent
        if parent is not None and parent._backend is not None:
            self._attach_tree(parent._backend, parent._window)
        elif parent is None and old_parent is not None and self._backend is not None:
            self._detach_tree()
        new_dc = self.data_context
        if old_dc is not new_dc and FrameworkElement.data_context_property not in self._local_values:
            self._on_dependency_property_changed(FrameworkElement.data_context_property, old_dc, new_dc)
        if parent is not None:
            self.invalidate_measure()

    def find_name(self, name: str) -> Any:
        """Find a named element in this subtree."""
        return LogicalTreeHelper.find_by_name(self, name)

    def try_find_resource(self, key: str, default: Any = None) -> Any:
        """Look up a resource up the element tree and active theme."""
        return find_resource(self, key, default)

    def get_attached_value(self, qualified_name: str, default: Any = None) -> Any:
        return self._attached_values.get(qualified_name, default)

    def set_attached_value(self, qualified_name: str, value: Any) -> None:
        self._attached_values[qualified_name] = value
        if self._parent is not None:
            self._parent.invalidate_measure()

    def invalidate_measure(self) -> None:
        self._measure_dirty = True
        self._arrange_dirty = True
        if self._window is not None and hasattr(self._window, "schedule_layout"):
            self._window.schedule_layout()
        elif self._parent is not None:
            self._parent.invalidate_measure()

    def invalidate_arrange(self) -> None:
        self._arrange_dirty = True
        if self._window is not None and hasattr(self._window, "schedule_layout"):
            self._window.schedule_layout()
        elif self._parent is not None:
            self._parent.invalidate_arrange()

    def invalidate_visual(self) -> None:
        self._visual_dirty = True
        if self._backend is not None and self._host is not None:
            self._schedule_render()

    def _schedule_render(self) -> None:
        if self._window is not None and hasattr(self._window, "schedule_render"):
            self._window.schedule_render(self)
        else:
            self.render()

    def _handle_invalidation_flags(self, dp: DependencyProperty[Any]) -> None:
        if dp.metadata.affects_measure:
            self.invalidate_measure()
        elif dp.metadata.affects_arrange:
            self.invalidate_arrange()
        if dp.metadata.affects_render:
            self.invalidate_visual()

    def measure(self, available_size: Size) -> Size:
        """Two-pass layout step 1: compute desired_size including margin."""
        if self.visibility == Visibility.COLLAPSED:
            self._desired_size = Size(0.0, 0.0)
            self._measure_dirty = False
            return self._desired_size

        margin = self.margin
        avail_w = max(0.0, available_size.width - margin.horizontal) if not math.isinf(available_size.width) else math.inf
        avail_h = max(0.0, available_size.height - margin.vertical) if not math.isinf(available_size.height) else math.inf

        explicit_w = self.width
        explicit_h = self.height
        inner_avail_w = explicit_w if explicit_w is not None else avail_w
        inner_avail_h = explicit_h if explicit_h is not None else avail_h

        inner_avail_w = max(self.min_width, min(inner_avail_w, self.max_width))
        inner_avail_h = max(self.min_height, min(inner_avail_h, self.max_height))

        measured = self.measure_override(Size(inner_avail_w, inner_avail_h))

        final_w = explicit_w if explicit_w is not None else measured.width
        final_h = explicit_h if explicit_h is not None else measured.height
        final_w = max(self.min_width, min(final_w, self.max_width))
        final_h = max(self.min_height, min(final_h, self.max_height))

        self._desired_size = Size(final_w + margin.horizontal, final_h + margin.vertical)
        self._measure_dirty = False
        return self._desired_size

    def measure_override(self, available_size: Size) -> Size:
        """Override in subclasses to return natural content size."""
        return Size(0.0, 0.0)

    def arrange(self, final_rect: Rect, *, ignore_explicit_size: bool = False) -> None:
        """Two-pass layout step 2: resolve aligned bounds and apply to backend host."""
        if self.visibility == Visibility.COLLAPSED:
            self._layout_rect = Rect(final_rect.x, final_rect.y, 0.0, 0.0)
            self._set_readonly_value(FrameworkElement.actual_width_property, 0.0)
            self._set_readonly_value(FrameworkElement.actual_height_property, 0.0)
            if self._backend is not None and self._host is not None:
                self._backend.set_visible(self._host, False)
            self._arrange_dirty = False
            return

        margin = self.margin
        slot_w = max(0.0, final_rect.width - margin.horizontal)
        slot_h = max(0.0, final_rect.height - margin.vertical)
        slot_x = final_rect.x + margin.left
        slot_y = final_rect.y + margin.top

        desired_w = max(0.0, self._desired_size.width - margin.horizontal)
        desired_h = max(0.0, self._desired_size.height - margin.vertical)

        target_w = (
            slot_w
            if ignore_explicit_size
            else (
                self.width
                if self.width is not None
                else (slot_w if self.horizontal_alignment == HorizontalAlignment.STRETCH else min(desired_w, slot_w))
            )
        )
        target_h = (
            slot_h
            if ignore_explicit_size
            else (
                self.height
                if self.height is not None
                else (slot_h if self.vertical_alignment == VerticalAlignment.STRETCH else min(desired_h, slot_h))
            )
        )

        if not ignore_explicit_size:
            target_w = max(self.min_width, min(target_w, self.max_width, slot_w if self.width is None else target_w))
            target_h = max(self.min_height, min(target_h, self.max_height, slot_h if self.height is None else target_h))

        # Horizontal alignment offset
        if self.horizontal_alignment == HorizontalAlignment.CENTER:
            x = slot_x + (slot_w - target_w) / 2.0
        elif self.horizontal_alignment == HorizontalAlignment.RIGHT:
            x = slot_x + (slot_w - target_w)
        elif self.horizontal_alignment == HorizontalAlignment.STRETCH and self.width is not None:
            x = slot_x + (slot_w - target_w) / 2.0
        else:
            x = slot_x

        # Vertical alignment offset
        if self.vertical_alignment == VerticalAlignment.CENTER:
            y = slot_y + (slot_h - target_h) / 2.0
        elif self.vertical_alignment == VerticalAlignment.BOTTOM:
            y = slot_y + (slot_h - target_h)
        elif self.vertical_alignment == VerticalAlignment.STRETCH and self.height is not None:
            y = slot_y + (slot_h - target_h) / 2.0
        else:
            y = slot_y

        prev_rect = self._layout_rect
        self._layout_rect = Rect(x, y, target_w, target_h)
        arranged = self.arrange_override(Size(target_w, target_h))
        new_rect = Rect(x, y, max(0.0, arranged.width), max(0.0, arranged.height))
        size_changed = new_rect.width != prev_rect.width or new_rect.height != prev_rect.height
        self._layout_rect = new_rect
        self._set_readonly_value(FrameworkElement.actual_width_property, new_rect.width)
        self._set_readonly_value(FrameworkElement.actual_height_property, new_rect.height)

        if self._backend is not None and self._host is not None:
            self._backend.set_visible(self._host, self.visibility == Visibility.VISIBLE)
            self._backend.set_bounds(self._host, new_rect)
            self.render()

        self._arrange_dirty = False
        if size_changed:
            self.size_changed(EventArgs())

    def arrange_override(self, final_size: Size) -> Size:
        """Override in subclasses to arrange child elements."""
        return final_size

    def _attach_tree(self, backend: Any, window: Any) -> None:
        if self._backend is backend and self._host is not None:
            return
        self._backend = backend
        self._window = window
        if self._host is None:
            self._host = self._create_backend_host(backend)
        for child in self._iter_child_elements():
            if isinstance(child, FrameworkElement):
                child._attach_tree(backend, window)
        if not self._is_loaded:
            self._is_loaded = True
            self.on_loaded()
            self.loaded(EventArgs())

    def _detach_tree(self) -> None:
        for child in self._iter_child_elements():
            if isinstance(child, FrameworkElement):
                child._detach_tree()
        if self._is_loaded:
            self._is_loaded = False
            self.on_unloaded()
            self.unloaded(EventArgs())
        if self._backend is not None and self._host is not None:
            self._backend.destroy_widget(self._host)
        self._host = None
        self._backend = None
        self._window = None

    def _create_backend_host(self, backend: Any) -> Any:
        return backend.create_widget("canvas", self)

    def _iter_child_elements(self) -> list[Any]:
        return []

    def _iter_inheritance_children(self) -> list[Any]:
        return self._iter_child_elements()

    def on_loaded(self) -> None:
        """Lifecycle hook called when element enters an active Window tree."""

    def on_unloaded(self) -> None:
        """Lifecycle hook called when element leaves a Window tree."""

    def on_theme_changed(self) -> None:
        """Called when active application theme changes."""
        self.invalidate_visual()
        for child in self._iter_child_elements():
            if isinstance(child, FrameworkElement):
                child.on_theme_changed()

    def render(self) -> None:
        """Render visual state onto the backend host."""
        self._visual_dirty = False

    def dispatch_ui(self, fn: Any, *args: Any, **kwargs: Any) -> None:
        """Schedule a callback safely on the UI thread."""
        if self._backend is not None:
            self._backend.invoke_later(lambda: fn(*args, **kwargs))
        else:
            invoke_callback(fn, self, None)


# Rebind owner_type on FrameworkElement's DependencyProperties
for _attr_val in FrameworkElement.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = FrameworkElement
        DependencyProperty._registry[(FrameworkElement, _attr_val.name)] = _attr_val
