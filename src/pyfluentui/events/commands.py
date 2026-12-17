"""Command protocol and base implementation for controls and MVVM."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable

from pyfluentui.events.event import Event
from pyfluentui.events.event_args import EventArgs


class ICommand(ABC):
    """WinUI/MVVM command interface with CanExecute and CanExecuteChanged."""

    can_execute_changed: Event[EventArgs] = Event()

    @abstractmethod
    def can_execute(self, parameter: Any = None) -> bool:
        """Return True if the command can currently execute."""

    @abstractmethod
    def execute(self, parameter: Any = None) -> None:
        """Execute the command action."""


class CommandBase(ICommand):
    """Reusable base implementation of ICommand."""

    can_execute_changed: Event[EventArgs] = Event()

    def raise_can_execute_changed(self) -> None:
        """Notify bound controls that can_execute status may have changed."""
        self.can_execute_changed(EventArgs())

    def can_execute(self, parameter: Any = None) -> bool:
        return True

    def execute(self, parameter: Any = None) -> None:
        raise NotImplementedError


class DelegateCommand(CommandBase):
    """Simple delegate-based ICommand implementation."""

    def __init__(
        self,
        execute_fn: Callable[..., Any],
        can_execute_fn: Callable[..., bool] | None = None,
    ) -> None:
        if not callable(execute_fn):
            raise TypeError("execute_fn must be callable")
        self._execute_fn = execute_fn
        self._can_execute_fn = can_execute_fn

    def can_execute(self, parameter: Any = None) -> bool:
        if self._can_execute_fn is None:
            return True
        from pyfluentui.utilities.helpers import invoke_callback

        return bool(invoke_callback(self._can_execute_fn, self, parameter))

    def execute(self, parameter: Any = None) -> None:
        if not self.can_execute(parameter):
            return
        from pyfluentui.utilities.helpers import invoke_callback

        invoke_callback(self._execute_fn, self, parameter)
