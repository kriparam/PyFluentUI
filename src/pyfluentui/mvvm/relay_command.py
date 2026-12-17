"""RelayCommand implementation for MVVM ViewModels."""

from __future__ import annotations

from typing import Any, Callable

from pyfluentui.events.commands import DelegateCommand


class RelayCommand(DelegateCommand):
    """WinUI/MVVM RelayCommand wrapping an execute callback and optional can_execute predicate."""

    def __init__(
        self,
        execute: Callable[..., Any],
        can_execute: Callable[..., bool] | None = None,
    ) -> None:
        super().__init__(execute_fn=execute, can_execute_fn=can_execute)

    def notify_can_execute_changed(self) -> None:
        """Notify bound controls that CanExecute status changed."""
        self.raise_can_execute_changed()
