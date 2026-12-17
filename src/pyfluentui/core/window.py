"""Window class managing native window lifecycle, layout passes, focus, and content."""

from __future__ import annotations

import math
from enum import Enum
from typing import Any

from pyfluentui.core.dependency_property import DependencyObject, DependencyProperty
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.core.visual_tree import VisualTreeHelper
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import CancelEventArgs, EventArgs
from pyfluentui.events.input_events import KeyEventArgs
from pyfluentui.styling.brushes import Brush, coerce_brush, resolve_brush_color
from pyfluentui.styling.resource_dictionary import ResourceDictionary
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.utilities.geometry import Rect, Size
from pyfluentui.utilities.helpers import to_snake_case
from pyfluentui.utilities.validation import coerce_bool, coerce_opacity, validate_non_negative


class WindowStartupLocation(str, Enum):
    """Initial window placement."""

    MANUAL = "manual"
    CENTER_SCREEN = "center_screen"


class ResizeMode(str, Enum):
    """Window resize policy."""

    NO_RESIZE = "no_resize"
    CAN_MINIMIZE = "can_minimize"
    CAN_RESIZE = "can_resize"


class Window(DependencyObject):
    """Top-level desktop window hosting a PyFluentUI FrameworkElement content tree."""

    title_property = DependencyProperty.register(
        "title", str, object, PropertyMetadata(default_value="PyFluentUI Window")
    )
    width_property = DependencyProperty.register(
        "width", float, object, PropertyMetadata(default_value=960.0, validate_value_callback=validate_non_negative)
    )
    height_property = DependencyProperty.register(
        "height", float, object, PropertyMetadata(default_value=640.0, validate_value_callback=validate_non_negative)
    )
    min_width_property = DependencyProperty.register(
        "min_width", float, object, PropertyMetadata(default_value=0.0, validate_value_callback=validate_non_negative)
    )
    min_height_property = DependencyProperty.register(
        "min_height", float, object, PropertyMetadata(default_value=0.0, validate_value_callback=validate_non_negative)
    )
    max_width_property = DependencyProperty.register(
        "max_width", float, object, PropertyMetadata(default_value=math.inf, validate_value_callback=validate_non_negative)
    )
    max_height_property = DependencyProperty.register(
        "max_height", float, object, PropertyMetadata(default_value=math.inf, validate_value_callback=validate_non_negative)
    )
    background_property = DependencyProperty.register(
        "background",
        Brush,
        object,
        PropertyMetadata(default_value=None, coerce_value_callback=lambda _o, v: coerce_brush(v)),
    )
    extends_content_into_title_bar_property = DependencyProperty.register(
        "extends_content_into_title_bar",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    topmost_property = DependencyProperty.register(
        "topmost",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v)),
    )
    transparency_property = DependencyProperty.register(
        "transparency",
        float,
        object,
        PropertyMetadata(default_value=1.0, coerce_value_callback=lambda _o, v: coerce_opacity(v)),
    )
    icon_property = DependencyProperty.register(
        "icon", str, object, PropertyMetadata(default_value=None)
    )
    data_context_property = FrameworkElement.data_context_property
    resources_property = DependencyProperty.register(
        "resources", ResourceDictionary, object, PropertyMetadata(default_factory=ResourceDictionary)
    )

    title: str = title_property  # type: ignore[assignment]
    width: float = width_property  # type: ignore[assignment]
    height: float = height_property  # type: ignore[assignment]
    min_width: float = min_width_property  # type: ignore[assignment]
    min_height: float = min_height_property  # type: ignore[assignment]
    max_width: float = max_width_property  # type: ignore[assignment]
    max_height: float = max_height_property  # type: ignore[assignment]
    background: Brush | None = background_property  # type: ignore[assignment]
    extends_content_into_title_bar: bool = extends_content_into_title_bar_property  # type: ignore[assignment]
    topmost: bool = topmost_property  # type: ignore[assignment]
    transparency: float = transparency_property  # type: ignore[assignment]
    icon: str | None = icon_property  # type: ignore[assignment]
    data_context: Any = data_context_property  # type: ignore[assignment]
    resources: ResourceDictionary = resources_property  # type: ignore[assignment]

    activated: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()
    closing: Event[CancelEventArgs] = Event()
    size_changed: Event[EventArgs] = Event()

    def __init__(
        self,
        title: str = "PyFluentUI Window",
        width: float = 960.0,
        height: float = 640.0,
        window_startup_location: WindowStartupLocation | str = WindowStartupLocation.CENTER_SCREEN,
        resize_mode: ResizeMode | str = ResizeMode.CAN_RESIZE,
        **kwargs: Any,
    ) -> None:
        super().__init__()
        self._content: FrameworkElement | None = None
        self._backend: Any = None
        self._window_handle: Any = None
        self._app: Any = None
        self._is_closed: bool = False
        self._layout_scheduled: bool = False
        self._render_queue: set[FrameworkElement] = set()
        self._render_scheduled: bool = False
        self._focused_element: Any = None
        self._client_width: float = float(width)
        self._client_height: float = float(height)
        self.window_startup_location = (
            window_startup_location
            if isinstance(window_startup_location, WindowStartupLocation)
            else WindowStartupLocation(window_startup_location)
        )
        self.resize_mode = (
            resize_mode if isinstance(resize_mode, ResizeMode) else ResizeMode(resize_mode)
        )

        self.title = title
        self.width = width
        self.height = height

        for key, value in kwargs.items():
            snake = to_snake_case(key)
            if snake.startswith("on_"):
                slot = getattr(self, snake[3:], None)
                if slot is not None and hasattr(slot, "add"):
                    slot.add(value)
                    continue
            if snake == "content":
                self.content = value
            else:
                self.set_property(snake, value)

    @property
    def content(self) -> FrameworkElement | None:
        return self._content

    @content.setter
    def content(self, value: FrameworkElement | None) -> None:
        if self._content is value:
            return
        if self._content is not None:
            self._content._detach_tree()
            self._content._parent = None
        self._content = value
        if value is not None:
            value._parent = self  # type: ignore[assignment]
            if self._backend is not None:
                value._attach_tree(self._backend, self)
                self.perform_layout()

    @property
    def is_closed(self) -> bool:
        return self._is_closed

    def find_name(self, name: str) -> Any:
        """Find a named element inside this Window's content tree."""
        if self._content is None:
            return None
        return self._content.find_name(name)

    def try_find_resource(self, key: str, default: Any = None) -> Any:
        """Resolve a resource from Window resources or active Application/Theme."""
        from pyfluentui.styling.resources import find_resource

        return find_resource(self, key, default)

    def _iter_inheritance_children(self) -> list[Any]:
        return [self._content] if self._content is not None else []

    def _attach_backend(self, backend: Any, app: Any = None, is_primary: bool = True) -> None:
        if self._window_handle is not None:
            return
        self._backend = backend
        self._app = app
        self._window_handle = backend.create_window(
            self,
            title=self.title,
            width=self.width,
            height=self.height,
            is_primary=is_primary,
        )
        self._sync_window_options()
        if self.window_startup_location == WindowStartupLocation.CENTER_SCREEN:
            self._center_on_screen()
        if self._content is not None:
            self._content._attach_tree(backend, self)
            self.perform_layout()

    def _center_on_screen(self) -> None:
        if self._window_handle is None:
            return
        native = self._window_handle.native
        if hasattr(native, "winfo_screenwidth"):
            try:
                sw = native.winfo_screenwidth()
                sh = native.winfo_screenheight()
                x = max(0, int((sw - self.width) / 2))
                y = max(0, int((sh - self.height) / 2))
                self.set_position(x, y)
            except Exception:
                pass

    def _sync_window_options(self) -> None:
        if self._backend is None or self._window_handle is None:
            return
        palette = ThemeManager.instance().palette
        bg = resolve_brush_color(self.background, palette.background)
        resizable = (True, True) if self.resize_mode == ResizeMode.CAN_RESIZE else (False, False)
        self._backend.configure_window(
            self._window_handle,
            title=self.title,
            background=bg,
            min_width=self.min_width,
            min_height=self.min_height,
            max_width=self.max_width,
            max_height=self.max_height,
            topmost=self.topmost,
            alpha=self.transparency,
            resizable=resizable,
            dark_titlebar=ThemeManager.instance().current_theme.is_dark,
            theme_refresh=True,
        )

    def _on_dependency_property_changed(self, dp: DependencyProperty[Any], old_value: Any, new_value: Any) -> None:
        super()._on_dependency_property_changed(dp, old_value, new_value)
        if self._window_handle is not None:
            self._sync_window_options()
            if dp.name in {"width", "height"}:
                self._backend.configure_window(
                    self._window_handle, width=self.width, height=self.height
                )
                self._client_width = self.width
                self._client_height = self.height
                self.perform_layout()

    def _on_native_resize(self, width: float, height: float) -> None:
        if abs(width - self._client_width) < 0.5 and abs(height - self._client_height) < 0.5:
            return
        self._client_width = max(1.0, width)
        self._client_height = max(1.0, height)
        self._set_readonly_or_silent_size(self._client_width, self._client_height)
        self.perform_layout()
        self.size_changed(EventArgs())

    def _set_readonly_or_silent_size(self, w: float, h: float) -> None:
        self._local_values[Window.width_property] = w
        self._local_values[Window.height_property] = h

    def schedule_layout(self) -> None:
        if self._backend is None or self._layout_scheduled or self._is_closed:
            return
        self._layout_scheduled = True
        self._backend.invoke_later(self._run_scheduled_layout)

    def _run_scheduled_layout(self) -> None:
        self._layout_scheduled = False
        if not self._is_closed:
            self.perform_layout()

    def schedule_render(self, element: FrameworkElement) -> None:
        if self._backend is None or self._is_closed:
            return
        self._render_queue.add(element)
        if not self._render_scheduled:
            self._render_scheduled = True
            self._backend.invoke_later(self._run_scheduled_renders)

    def _run_scheduled_renders(self) -> None:
        self._render_scheduled = False
        if self._is_closed:
            self._render_queue.clear()
            return
        pending = list(self._render_queue)
        self._render_queue.clear()
        for el in pending:
            if el.is_loaded:
                el.render()

    def perform_layout(self) -> None:
        """Execute two-pass Measure and Arrange across the window content tree."""
        if self._content is None:
            return
        w = max(1.0, self._client_width)
        h = max(1.0, self._client_height)
        self._content.measure(Size(w, h))
        self._content.arrange(Rect(0.0, 0.0, w, h))

    def _set_focused_element(self, element: Any, reason: str = "programmatic") -> bool:
        if self._focused_element is element:
            return True
        prev = self._focused_element
        self._focused_element = element
        if prev is not None and hasattr(prev, "_set_focus_state"):
            prev._set_focus_state(False, reason=reason)
        if element is not None and hasattr(element, "_set_focus_state"):
            element._set_focus_state(True, reason=reason)
        return True

    def move_focus(self, reverse: bool = False) -> bool:
        """Move keyboard focus to the next or previous tab stop."""
        if self._content is None:
            return False
        stops: list[Any] = []
        for el in [self._content, *VisualTreeHelper.iter_descendants(self._content)]:
            if getattr(el, "focusable", False) and getattr(el, "is_tab_stop", False) and getattr(el, "is_enabled", False):
                stops.append(el)
        if not stops:
            return False
        stops.sort(key=lambda e: getattr(e, "tab_index", 0))
        if self._focused_element not in stops:
            target = stops[-1] if reverse else stops[0]
        else:
            idx = stops.index(self._focused_element)
            step = -1 if reverse else 1
            target = stops[(idx + step) % len(stops)]
        return self._set_focused_element(target, reason="keyboard")

    def on_theme_changed(self) -> None:
        self._sync_window_options()
        if self._content is not None:
            self._content.on_theme_changed()
            self.perform_layout()

    def _handle_window_shortcut(self, keysym: str, _native_widget: Any = None) -> bool:
        """Route Return/Escape window shortcuts to default or cancel Button instances."""
        if self._content is None or self._is_closed:
            return False
        focused = self._focused_element
        if keysym in {"Return", "KP_Enter"}:
            from pyfluentui.controls._helpers import ButtonBase

            if isinstance(focused, ButtonBase) or getattr(focused, "accepts_return", False):
                return False
            attr = "is_default"
        elif keysym == "Escape":
            attr = "is_cancel"
        else:
            return False

        from pyfluentui.core.framework_element import Visibility

        for el in [self._content, *VisualTreeHelper.iter_descendants(self._content)]:
            if (
                getattr(el, attr, False)
                and getattr(el, "is_enabled", False)
                and getattr(el, "visibility", Visibility.VISIBLE) == Visibility.VISIBLE
                and hasattr(el, "invoke_click")
            ):
                el.invoke_click()
                return True
        return False

    def activate(self) -> None:
        """Show and bring this window to the foreground."""
        if self._backend is not None and self._window_handle is not None:
            self._backend.show_window(self._window_handle)
        self.activated(EventArgs())

    def close(self) -> None:
        """Close the window unless cancelled by a closing event handler."""
        if self._is_closed:
            return
        cancel_args = CancelEventArgs()
        self.closing(cancel_args)
        if cancel_args.cancel:
            return
        self._is_closed = True
        if self._content is not None:
            self._content._detach_tree()
        if self._backend is not None and self._window_handle is not None:
            self._backend.close_window(self._window_handle)
        self.closed(EventArgs())
        if self._app is not None and hasattr(self._app, "_on_window_closed"):
            self._app._on_window_closed(self)

    def minimize(self) -> None:
        if self._window_handle is not None and hasattr(self._window_handle.native, "iconify"):
            self._window_handle.native.iconify()

    def maximize(self) -> None:
        if self._window_handle is not None:
            native = self._window_handle.native
            try:
                native.state("zoomed")
            except Exception:
                try:
                    native.attributes("-zoomed", True)
                except Exception:
                    pass

    def restore(self) -> None:
        if self._window_handle is not None and hasattr(self._window_handle.native, "state"):
            try:
                self._window_handle.native.state("normal")
            except Exception:
                pass

    def set_position(self, x: int, y: int) -> None:
        if self._window_handle is not None and hasattr(self._window_handle.native, "geometry"):
            try:
                self._window_handle.native.geometry(
                    f"{int(round(self.width))}x{int(round(self.height))}+{int(x)}+{int(y)}"
                )
            except Exception:
                pass


for _attr_val in Window.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Window
        DependencyProperty._registry[(Window, _attr_val.name)] = _attr_val
