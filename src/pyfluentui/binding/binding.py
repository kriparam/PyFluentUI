"""Data binding specification and live BindingExpression engine."""

from __future__ import annotations

from typing import Any

from pyfluentui.binding.binding_mode import BindingMode
from pyfluentui.binding.converters import IValueConverter
from pyfluentui.utilities.helpers import to_snake_case

_MISSING = object()


class Binding:
    """Describes a data binding between a source object path and a target DependencyProperty."""

    def __init__(
        self,
        path: str = "",
        mode: BindingMode | str = BindingMode.ONE_WAY,
        source: Any = None,
        converter: IValueConverter | None = None,
        converter_parameter: Any = None,
        fallback_value: Any = _MISSING,
        target_null_value: Any = _MISSING,
    ) -> None:
        self.path = path
        self.mode = BindingMode.coerce(mode)
        self.source = source
        self.converter = converter
        self.converter_parameter = converter_parameter
        self.fallback_value = fallback_value
        self.target_null_value = target_null_value

    def create_expression(self) -> BindingExpression:
        return BindingExpression(self)


def _resolve_path(root: Any, path: str) -> Any:
    if root is None:
        return _MISSING
    if not path:
        return root
    current = root
    for segment in path.split("."):
        if current is None:
            return _MISSING
        if isinstance(current, dict):
            if segment in current:
                current = current[segment]
            else:
                return _MISSING
        else:
            snake = to_snake_case(segment)
            if hasattr(current, segment):
                current = getattr(current, segment)
            elif hasattr(current, snake):
                current = getattr(current, snake)
            else:
                return _MISSING
    return current


def _assign_path(root: Any, path: str, value: Any) -> bool:
    if root is None or not path:
        return False
    parts = path.split(".")
    parent = _resolve_path(root, ".".join(parts[:-1])) if len(parts) > 1 else root
    if parent is _MISSING or parent is None:
        return False
    leaf = parts[-1]
    if isinstance(parent, dict):
        parent[leaf] = value
        return True
    snake = to_snake_case(leaf)
    if hasattr(parent, leaf):
        setattr(parent, leaf, value)
        return True
    if hasattr(parent, snake):
        setattr(parent, snake, value)
        return True
    return False


class BindingExpression:
    """Active runtime connection synchronizing a Binding between source and target."""

    def __init__(self, binding: Binding) -> None:
        self.binding = binding
        self._target: Any = None
        self._target_property: str = ""
        self._current_source: Any = None
        self._updating_target = False
        self._updating_source = False

        self._source_prop_handler = lambda _s, e: self._on_source_property_changed(e.property_name)
        self._target_dp_handler = lambda _s, e: self._on_target_property_changed(e.property_name)
        self._data_context_handler = lambda _s, e: self._on_data_context_changed(e.property_name)

    def attach(self, target: Any, target_property: str) -> None:
        self._target = target
        self._target_property = to_snake_case(target_property)

        if self.binding.source is None and hasattr(target, "add_property_observer"):
            target.add_property_observer("data_context", self._data_context_handler)

        if self.binding.mode in {BindingMode.TWO_WAY, BindingMode.ONE_WAY_TO_SOURCE}:
            if hasattr(target, "add_property_observer"):
                target.add_property_observer(self._target_property, self._target_dp_handler)

        self._rebind_source()
        if self.binding.mode == BindingMode.ONE_WAY_TO_SOURCE:
            self.update_source()
        else:
            self.update_target()

    def detach(self) -> None:
        self._unwire_source()
        if self._target is not None and hasattr(self._target, "remove_property_observer"):
            self._target.remove_property_observer("data_context", self._data_context_handler)
            self._target.remove_property_observer(self._target_property, self._target_dp_handler)
        self._target = None

    def _effective_source(self) -> Any:
        if self.binding.source is not None:
            return self.binding.source
        return getattr(self._target, "data_context", None)

    def _rebind_source(self) -> None:
        new_src = self._effective_source()
        if new_src is self._current_source:
            return
        self._unwire_source()
        self._current_source = new_src
        if (
            self._current_source is not None
            and self.binding.mode in {BindingMode.ONE_WAY, BindingMode.TWO_WAY}
            and hasattr(self._current_source, "property_changed")
        ):
            self._current_source.property_changed += self._source_prop_handler

    def _unwire_source(self) -> None:
        if self._current_source is not None and hasattr(self._current_source, "property_changed"):
            try:
                self._current_source.property_changed -= self._source_prop_handler
            except Exception:
                pass
        self._current_source = None

    def _on_data_context_changed(self, prop_name: str) -> None:
        if prop_name == "data_context":
            self._rebind_source()
            if self.binding.mode != BindingMode.ONE_WAY_TO_SOURCE:
                self.update_target()

    def _on_source_property_changed(self, prop_name: str) -> None:
        if self._updating_source or self.binding.mode == BindingMode.ONE_TIME:
            return
        root_seg = self.binding.path.split(".", 1)[0] if self.binding.path else ""
        if not prop_name or prop_name == root_seg or to_snake_case(prop_name) == to_snake_case(root_seg):
            self.update_target()

    def _on_target_property_changed(self, prop_name: str) -> None:
        if self._updating_target or self.binding.mode not in {BindingMode.TWO_WAY, BindingMode.ONE_WAY_TO_SOURCE}:
            return
        if prop_name == self._target_property:
            self.update_source()

    def update_target(self) -> None:
        if self._target is None:
            return
        src = self._effective_source()
        raw = _resolve_path(src, self.binding.path)
        if raw is _MISSING:
            if self.binding.fallback_value is not _MISSING:
                val = self.binding.fallback_value
            else:
                return
        elif raw is None and self.binding.target_null_value is not _MISSING:
            val = self.binding.target_null_value
        else:
            val = raw
            if self.binding.converter is not None:
                val = self.binding.converter.convert(val, parameter=self.binding.converter_parameter)

        self._updating_target = True
        try:
            self._target.set_property(self._target_property, val)
        finally:
            self._updating_target = False

    def update_source(self) -> None:
        if self._target is None:
            return
        src = self._effective_source()
        if src is None:
            return
        val = self._target.get_property(self._target_property)
        if self.binding.converter is not None:
            val = self.binding.converter.convert_back(val, parameter=self.binding.converter_parameter)
        self._updating_source = True
        try:
            _assign_path(src, self.binding.path, val)
        finally:
            self._updating_source = False
