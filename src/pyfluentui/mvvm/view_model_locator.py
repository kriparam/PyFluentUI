"""ViewModelLocator registry for wiring Views/Pages to their ViewModels."""

from __future__ import annotations

from typing import Any, Callable


class ViewModelLocator:
    """Maps view classes or route keys to ViewModel factories and wires DataContext."""

    def __init__(self) -> None:
        self._factories: dict[type[Any] | str, Callable[[], Any]] = {}

    def register(self, view_or_key: type[Any] | str, factory: Callable[[], Any]) -> None:
        self._factories[view_or_key] = factory

    def resolve(self, view_or_key: Any) -> Any:
        key = view_or_key if isinstance(view_or_key, (type, str)) else type(view_or_key)
        factory = self._factories.get(key)
        if factory is None and not isinstance(view_or_key, str):
            factory = self._factories.get(key.__name__)
        return factory() if factory is not None else None

    def wire(self, view: Any) -> Any:
        """Instantiate and assign DataContext on view if a matching factory is registered."""
        vm = self.resolve(view)
        if vm is not None and hasattr(view, "data_context"):
            view.data_context = vm
        return vm
