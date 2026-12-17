"""Unit tests for DependencyProperty, FrameworkElement, UIElement, Control, Window, and Application."""

from __future__ import annotations

import math
import pytest

from pyfluentui.backend.backend import MockBackend
from pyfluentui.core import (
    Application,
    ContentControl,
    Control,
    DependencyObject,
    DependencyProperty,
    DependencyPropertyError,
    FrameworkElement,
    PropertyMetadata,
    UIElement,
    VisualState,
    Window,
)
from pyfluentui.styling import Style, ThemeMode
from pyfluentui.utilities import (
    CornerRadius,
    HorizontalAlignment,
    Rect,
    Size,
    Thickness,
    VerticalAlignment,
    Visibility,
)


def test_inheritance_hierarchy() -> None:
    ctrl = Control()
    assert isinstance(ctrl, Control)
    assert isinstance(ctrl, UIElement)
    assert isinstance(ctrl, FrameworkElement)
    assert isinstance(ctrl, DependencyObject)


def test_dependency_property_validation_coercion_and_callbacks() -> None:
    changes: list[tuple[str, object, object]] = []

    el = FrameworkElement(width=100, margin=8, opacity=1.5)
    el.dependency_property_changed += lambda _s, e: changes.append(
        (e.property_name, e.old_value, e.new_value)
    )

    assert el.width == 100.0
    assert el.margin == Thickness(8.0, 8.0, 8.0, 8.0)
    assert el.opacity == 1.0  # clamped

    el.height = 50
    assert el.height == 50.0
    assert ("height", None, 50.0) in changes

    with pytest.raises(DependencyPropertyError):
        el.min_width = -10.0

    with pytest.raises(DependencyPropertyError):
        el.actual_width = 99.0  # read-only


def test_dependency_property_precedence_and_inheritance() -> None:
    parent = Control(font_size=18.0, is_enabled=False)
    child = Control()
    child.set_parent(parent)

    # Inherited from parent
    assert child.font_size == 18.0
    assert child.is_enabled is False

    # Style overrides inherited/default
    style = Style(Control, {"FontSize": 22.0})
    child.style = style
    assert child.font_size == 22.0

    # Local overrides style
    child.font_size = 26.0
    assert child.font_size == 26.0

    # Clearing local falls back to style
    child.clear_value(Control.font_size_property)
    assert child.font_size == 22.0


def test_pascal_case_property_compatibility() -> None:
    btn_like = Control()
    btn_like.set_property("IsEnabled", False)
    assert btn_like.is_enabled is False
    assert btn_like.get_property("IsEnabled") is False


def test_measure_and_arrange_alignment() -> None:
    el = FrameworkElement(
        width=120,
        height=40,
        margin=(10, 5),
        horizontal_alignment=HorizontalAlignment.CENTER,
        vertical_alignment=VerticalAlignment.BOTTOM,
    )
    desired = el.measure(Size(400, 300))
    assert desired == Size(140, 50)

    el.arrange(Rect(0, 0, 400, 300))
    # Centered horizontally inside [10..390] -> x = 10 + (380 - 120)/2 = 140
    # Bottom aligned inside [5..295] -> y = 5 + (290 - 40) = 255
    assert el.layout_rect == Rect(140.0, 255.0, 120.0, 40.0)
    assert el.actual_width == 120.0
    assert el.actual_height == 40.0


def test_visibility_collapsed_takes_zero_space() -> None:
    el = FrameworkElement(width=100, height=50, visibility=Visibility.COLLAPSED)
    assert el.measure(Size(500, 500)) == Size(0.0, 0.0)
    el.arrange(Rect(0, 0, 500, 500))
    assert el.actual_width == 0.0
    assert el.actual_height == 0.0


def test_control_visual_states() -> None:
    ctrl = Control()
    assert ctrl.current_visual_state == VisualState.NORMAL

    ctrl._handle_pointer_enter()
    assert ctrl.current_visual_state == VisualState.POINTER_OVER

    ctrl._handle_pointer_press()
    assert ctrl.current_visual_state == VisualState.PRESSED

    ctrl._handle_pointer_release()
    assert ctrl.current_visual_state == VisualState.POINTER_OVER

    ctrl._handle_pointer_exit()
    assert ctrl.current_visual_state == VisualState.FOCUSED  # press gave focus

    ctrl.is_enabled = False
    assert ctrl.current_visual_state == VisualState.DISABLED


def test_application_and_window_lifecycle_with_mock_backend() -> None:
    backend = MockBackend()
    app = Application(theme_mode=ThemeMode.DARK, backend=backend)

    events: list[str] = []
    app.startup += lambda: events.append("startup")
    app.exit += lambda: events.append("exit")

    win = Window(title="Test Win", width=800, height=600)
    content = ContentControl(name="root_ctrl")
    content.loaded += lambda: events.append("loaded")
    win.content = content

    app.run(win)

    assert "startup" in events
    assert "loaded" in events
    assert "exit" in events
    assert win.find_name("root_ctrl") is None or content.find_name("root_ctrl") is content
    assert content.actual_width == 800.0
    assert content.actual_height == 600.0
    assert app.theme_manager.current_theme.is_dark is True
