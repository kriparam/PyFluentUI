"""WinUI-inspired DependencyProperty and DependencyObject implementation."""

from __future__ import annotations

from typing import Any, Callable, ClassVar, Generic, TypeVar, get_origin

from pyfluentui.core.exceptions import DependencyPropertyError
from pyfluentui.core.property_metadata import UNSET_VALUE, PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import DependencyPropertyChangedEventArgs
from pyfluentui.utilities.helpers import to_snake_case

T = TypeVar("T")


class DependencyProperty(Generic[T]):
    """Descriptor and metadata token for a PyFluentUI dependency property."""

    _registry: ClassVar[dict[tuple[type[Any], str], DependencyProperty[Any]]] = {}
    _attached_registry: ClassVar[dict[str, DependencyProperty[Any]]] = {}

    def __init__(
        self,
        name: str,
        property_type: Any,
        owner_type: type[Any],
        metadata: PropertyMetadata | None = None,
        is_attached: bool = False,
    ) -> None:
        self.name = name
        self.property_type = property_type
        self.owner_type = owner_type
        self.metadata = metadata or PropertyMetadata()
        self.is_attached = is_attached

    @classmethod
    def register(
        cls,
        name: str,
        property_type: Any,
        owner_type: type[Any],
        metadata: PropertyMetadata | None = None,
    ) -> DependencyProperty[Any]:
        """Register a standard dependency property on an owner class."""
        dp = cls(name=name, property_type=property_type, owner_type=owner_type, metadata=metadata)
        cls._registry[(owner_type, name)] = dp
        return dp

    @classmethod
    def register_attached(
        cls,
        name: str,
        property_type: Any,
        owner_type: type[Any],
        metadata: PropertyMetadata | None = None,
    ) -> DependencyProperty[Any]:
        """Register an attached dependency property (e.g., Grid.row, Canvas.left)."""
        dp = cls(
            name=name,
            property_type=property_type,
            owner_type=owner_type,
            metadata=metadata,
            is_attached=True,
        )
        key = f"{owner_type.__name__}.{name}"
        cls._attached_registry[key] = dp
        cls._attached_registry[name] = dp
        return dp

    @classmethod
    def find(cls, owner_type: type[Any], name: str) -> DependencyProperty[Any] | None:
        """Find a dependency property by class MRO and snake_case or PascalCase name."""
        snake = to_snake_case(name)
        for klass in owner_type.__mro__:
            dp = cls._registry.get((klass, name)) or cls._registry.get((klass, snake))
            if dp is not None:
                return dp
        return None

    @classmethod
    def find_attached(cls, qualified_name: str) -> DependencyProperty[Any] | None:
        """Find an attached dependency property by 'Owner.prop' or 'Owner.Prop'."""
        if qualified_name in cls._attached_registry:
            return cls._attached_registry[qualified_name]
        if "." in qualified_name:
            owner, prop = qualified_name.split(".", 1)
            snake = f"{owner}.{to_snake_case(prop)}"
            return cls._attached_registry.get(snake)
        return None

    def coerce_and_validate(self, instance: Any, value: Any) -> Any:
        """Coerce and validate a candidate value against property metadata and type."""
        if self.metadata.coerce_value_callback is not None:
            value = self.metadata.coerce_value_callback(instance, value)

        if value is not None and self.property_type is not Any:
            expected = get_origin(self.property_type) or self.property_type
            if isinstance(expected, type):
                # Allow int where float is expected (standard Python numeric promotion)
                if expected is float and isinstance(value, int) and not isinstance(value, bool):
                    value = float(value)
                elif not isinstance(value, expected):
                    raise DependencyPropertyError(
                        f"Property '{self.owner_type.__name__}.{self.name}' expects "
                        f"{expected.__name__}, got {type(value).__name__} ({value!r})"
                    )

        if self.metadata.validate_value_callback is not None:
            if not self.metadata.validate_value_callback(value):
                raise DependencyPropertyError(
                    f"Validation failed for '{self.owner_type.__name__}.{self.name}' with value {value!r}"
                )
        return value

    def __get__(self, instance: Any, owner: type[Any] | None = None) -> Any:
        if instance is None:
            return self
        return instance.get_value(self)

    def __set__(self, instance: Any, value: Any) -> None:
        if self.metadata.read_only:
            raise DependencyPropertyError(
                f"Property '{self.owner_type.__name__}.{self.name}' is read-only"
            )
        instance.set_value(self, value)

    def __repr__(self) -> str:
        return f"<DependencyProperty {self.owner_type.__name__}.{self.name}>"


class DependencyObject:
    """Base object supporting dependency properties, precedence, bindings, and change events."""

    dependency_property_changed: Event[DependencyPropertyChangedEventArgs] = Event()

    def __init__(self) -> None:
        self._local_values: dict[DependencyProperty[Any], Any] = {}
        self._style_values: dict[DependencyProperty[Any], Any] = {}
        self._default_cache: dict[DependencyProperty[Any], Any] = {}
        self._property_observers: dict[str, list[Callable[[Any, DependencyPropertyChangedEventArgs], None]]] = {}
        self._bindings: dict[str, Any] = {}

    def get_value(self, dp: DependencyProperty[Any]) -> Any:
        """Resolve effective value: Local > Style > Inherited > Default."""
        if dp in self._local_values:
            return self._local_values[dp]
        if dp in self._style_values:
            return self._style_values[dp]
        if dp.metadata.inherits:
            parent = getattr(self, "parent", None)
            if isinstance(parent, DependencyObject):
                return parent.get_value(dp)
        if dp not in self._default_cache:
            if dp.metadata.default_factory is not None:
                self._default_cache[dp] = dp.metadata.create_default()
            else:
                return dp.metadata.default_value
        return self._default_cache[dp]

    def set_value(self, dp: DependencyProperty[Any], value: Any) -> None:
        """Set local value for a dependency property, triggering coercion and notifications."""
        old_effective = self.get_value(dp)
        if value is UNSET_VALUE:
            self._local_values.pop(dp, None)
        else:
            coerced = dp.coerce_and_validate(self, value)
            self._local_values[dp] = coerced
        new_effective = self.get_value(dp)
        if old_effective != new_effective or type(old_effective) is not type(new_effective):
            self._on_dependency_property_changed(dp, old_effective, new_effective)

    def set_style_value(self, dp: DependencyProperty[Any], value: Any) -> None:
        """Apply a style-tier value without overwriting explicit local values."""
        old_effective = self.get_value(dp)
        if value is UNSET_VALUE:
            self._style_values.pop(dp, None)
        else:
            self._style_values[dp] = dp.coerce_and_validate(self, value)
        new_effective = self.get_value(dp)
        if old_effective != new_effective:
            self._on_dependency_property_changed(dp, old_effective, new_effective)

    def clear_value(self, dp: DependencyProperty[Any]) -> None:
        """Clear local value so precedence falls back to Style/Inherited/Default."""
        self.set_value(dp, UNSET_VALUE)

    def _set_readonly_value(self, dp: DependencyProperty[Any], value: Any) -> None:
        """Internal setter for read-only dependency properties like ActualWidth."""
        old_effective = self.get_value(dp)
        self._local_values[dp] = value
        if old_effective != value:
            self._on_dependency_property_changed(dp, old_effective, value)

    def get_property(self, name: str) -> Any:
        """Get a dependency property by Python snake_case or WinUI PascalCase name."""
        dp = DependencyProperty.find(type(self), name)
        if dp is not None:
            return self.get_value(dp)
        snake = to_snake_case(name)
        if hasattr(self, snake):
            return getattr(self, snake)
        raise DependencyPropertyError(f"Unknown property '{name}' on {type(self).__name__}")

    def set_property(self, name: str, value: Any) -> None:
        """Set a dependency property by Python snake_case or WinUI PascalCase name."""
        dp = DependencyProperty.find(type(self), name)
        if dp is not None:
            if dp.metadata.read_only:
                raise DependencyPropertyError(f"Property '{name}' is read-only")
            self.set_value(dp, value)
            return
        snake = to_snake_case(name)
        if hasattr(self, snake):
            setattr(self, snake, value)
            return
        raise DependencyPropertyError(f"Unknown property '{name}' on {type(self).__name__}")

    def add_property_observer(
        self, property_name: str, callback: Callable[[Any, DependencyPropertyChangedEventArgs], None]
    ) -> None:
        """Register an observer for a specific dependency property name."""
        observers = self._property_observers.setdefault(property_name, [])
        if callback not in observers:
            observers.append(callback)

    def remove_property_observer(
        self, property_name: str, callback: Callable[[Any, DependencyPropertyChangedEventArgs], None]
    ) -> None:
        """Unregister a property observer."""
        observers = self._property_observers.get(property_name)
        if observers and callback in observers:
            observers.remove(callback)

    def set_binding(self, target_property: str, binding_or_expr: Any) -> None:
        """Attach a Binding or active BindingExpression to target_property."""
        old = self._bindings.get(target_property)
        if old is not None and hasattr(old, "detach"):
            old.detach()
        expr = binding_or_expr.create_expression() if hasattr(binding_or_expr, "create_expression") else binding_or_expr
        self._bindings[target_property] = expr
        if hasattr(expr, "attach"):
            expr.attach(self, target_property)

    def bind(self, target_property: str, binding: Any) -> Any:
        """Convenience alias for set_binding returning self for fluent chaining."""
        self.set_binding(target_property, binding)
        return self

    def clear_binding(self, target_property: str) -> None:
        """Detach and remove a binding from target_property."""
        expr = self._bindings.pop(target_property, None)
        if expr is not None and hasattr(expr, "detach"):
            expr.detach()

    def _on_dependency_property_changed(
        self, dp: DependencyProperty[Any], old_value: Any, new_value: Any
    ) -> None:
        args = DependencyPropertyChangedEventArgs(
            property_name=dp.name, old_value=old_value, new_value=new_value
        )
        if dp.metadata.property_changed_callback is not None:
            dp.metadata.property_changed_callback(self, args)

        for callback in list(self._property_observers.get(dp.name, ())):
            callback(self, args)

        self.dependency_property_changed(args)

        if dp.metadata.inherits:
            self._propagate_inherited_change(dp, old_value, new_value)

        self._handle_invalidation_flags(dp)

    def _propagate_inherited_change(
        self, dp: DependencyProperty[Any], old_value: Any, new_value: Any
    ) -> None:
        """Propagate inherited property change to children that do not override it."""
        for child in self._iter_inheritance_children():
            if isinstance(child, DependencyObject):
                if dp not in child._local_values and dp not in child._style_values:
                    child._on_dependency_property_changed(dp, old_value, new_value)

    def _iter_inheritance_children(self) -> list[Any]:
        return []

    def _handle_invalidation_flags(self, dp: DependencyProperty[Any]) -> None:
        """Hook overridden by FrameworkElement/UIElement for layout & render invalidation."""
        return None
