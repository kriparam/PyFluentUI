"""Page base class and navigation event args for PyFluentUI navigation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.core.control import ContentControl
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event_args import EventArgs


@dataclass(slots=True)
class NavigationEventArgs(EventArgs):
    """Arguments passed to Page.on_navigated_to / on_navigated_from and Frame.navigated."""

    content: Any = None
    parameter: Any = None
    source_page_type: type[Any] | None = None
    navigation_mode: str = "new"  # new, back, forward


class Page(ContentControl):
    """Navigable page container with lifecycle hooks."""

    title_property = DependencyProperty.register(
        "title", str, object, PropertyMetadata(default_value="")
    )
    title: str = title_property  # type: ignore[assignment]

    def __init__(self, title: str = "", content: Any = None, **kwargs: Any) -> None:
        super().__init__(title=title, content=content, **kwargs)

    def on_navigated_to(self, args: NavigationEventArgs) -> None:
        """Called when this page becomes active inside a NavigationFrame."""
        vm = getattr(self, "data_context", None)
        if vm is not None and hasattr(vm, "on_navigated_to"):
            vm.on_navigated_to(args.parameter)

    def on_navigated_from(self, args: NavigationEventArgs) -> None:
        """Called before navigating away from this page."""
        vm = getattr(self, "data_context", None)
        if vm is not None and hasattr(vm, "on_navigated_from"):
            vm.on_navigated_from()


for _attr_val in Page.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Page
        DependencyProperty._registry[(Page, _attr_val.name)] = _attr_val
