"""PyFluentUI — A Python desktop UI framework inspired by Microsoft WinUI 3."""

from pyfluentui.core.application import Application
from pyfluentui.core.control import ContentControl, Control, VisualState
from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.core.ui_element import UIElement
from pyfluentui.core.window import ResizeMode, Window, WindowStartupLocation
from pyfluentui.styling import Theme, ThemeManager, ThemeMode
from pyfluentui.utilities import (
    CornerRadius,
    Dock,
    HorizontalAlignment,
    Orientation,
    Point,
    Rect,
    ScrollBarVisibility,
    Size,
    Stretch,
    StretchDirection,
    TextAlignment,
    TextTrimming,
    TextWrapping,
    Thickness,
    VerticalAlignment,
    Visibility,
)
from pyfluentui.version import __version__

__all__ = [
    "Application",
    "ContentControl",
    "Control",
    "CornerRadius",
    "DependencyObject",
    "DependencyProperty",
    "Dock",
    "FrameworkElement",
    "HorizontalAlignment",
    "Orientation",
    "Point",
    "PropertyMetadata",
    "Rect",
    "ResizeMode",
    "ScrollBarVisibility",
    "Size",
    "Stretch",
    "StretchDirection",
    "TextAlignment",
    "TextTrimming",
    "TextWrapping",
    "Theme",
    "ThemeManager",
    "ThemeMode",
    "Thickness",
    "UIElement",
    "VerticalAlignment",
    "Visibility",
    "VisualState",
    "Window",
    "WindowStartupLocation",
    "__version__",
]
