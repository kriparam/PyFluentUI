"""NavigationFrame container with back/forward stack and page lifecycle."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pyfluentui.core.control import ContentControl
from pyfluentui.core.exceptions import NavigationError
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.event import Event
from pyfluentui.navigation.page import NavigationEventArgs, Page


@dataclass(slots=True)
class PageStackEntry:
    """History entry stored in NavigationFrame back/forward stacks."""

    page_type: type[Any]
    parameter: Any = None
    instance: FrameworkElement | None = None


class NavigationFrame(ContentControl):
    """WinUI-inspired Frame supporting Navigate, GoBack, GoForward, and history stacks."""

    navigated: Event[NavigationEventArgs] = Event()

    def __init__(self, **kwargs: Any) -> None:
        self._back_stack: list[PageStackEntry] = []
        self._forward_stack: list[PageStackEntry] = []
        self._current_entry: PageStackEntry | None = None
        super().__init__(**kwargs)

    @property
    def can_go_back(self) -> bool:
        return len(self._back_stack) > 0

    @property
    def can_go_forward(self) -> bool:
        return len(self._forward_stack) > 0

    @property
    def back_stack(self) -> list[PageStackEntry]:
        return list(self._back_stack)

    @property
    def forward_stack(self) -> list[PageStackEntry]:
        return list(self._forward_stack)

    def navigate(self, page_type_or_instance: Any, parameter: Any = None) -> bool:
        """Navigate to a Page class, factory callable, or instance, pushing current entry to back_stack."""
        if isinstance(page_type_or_instance, FrameworkElement):
            new_page = page_type_or_instance
            page_cls = type(new_page)
        elif isinstance(page_type_or_instance, type):
            page_cls = page_type_or_instance
            new_page = page_cls()
        elif callable(page_type_or_instance):
            new_page = page_type_or_instance()
            page_cls = type(new_page)
        else:
            raise NavigationError(f"Cannot navigate to {page_type_or_instance!r}")

        if self._current_entry is not None:
            self._notify_from(self._current_entry.instance, "new")
            self._back_stack.append(self._current_entry)
        self._forward_stack.clear()

        entry = PageStackEntry(page_type=page_cls, parameter=parameter, instance=new_page)
        self._activate_entry(entry, mode="new")
        return True

    def go_back(self) -> bool:
        if not self.can_go_back:
            return False
        if self._current_entry is not None:
            self._notify_from(self._current_entry.instance, "back")
            self._forward_stack.append(self._current_entry)
        entry = self._back_stack.pop()
        self._activate_entry(entry, mode="back")
        return True

    def go_forward(self) -> bool:
        if not self.can_go_forward:
            return False
        if self._current_entry is not None:
            self._notify_from(self._current_entry.instance, "forward")
            self._back_stack.append(self._current_entry)
        entry = self._forward_stack.pop()
        self._activate_entry(entry, mode="forward")
        return True

    def _notify_from(self, page: Any, mode: str) -> None:
        if isinstance(page, Page):
            page.on_navigated_from(
                NavigationEventArgs(content=page, source_page_type=type(page), navigation_mode=mode)
            )

    def _activate_entry(self, entry: PageStackEntry, mode: str) -> None:
        self._current_entry = entry
        if entry.instance is None:
            entry.instance = entry.page_type()
        self.content = entry.instance
        args = NavigationEventArgs(
            content=entry.instance,
            parameter=entry.parameter,
            source_page_type=entry.page_type,
            navigation_mode=mode,
        )
        if isinstance(entry.instance, Page):
            entry.instance.on_navigated_to(args)
        self.navigated(args)
