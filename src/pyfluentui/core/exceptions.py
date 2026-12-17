"""Custom exceptions for PyFluentUI."""


class PyFluentUIError(Exception):
    """Base exception for all PyFluentUI errors."""


class DependencyPropertyError(PyFluentUIError):
    """Raised when a dependency property operation fails or violates type/validation rules."""


class LayoutError(PyFluentUIError):
    """Raised when layout measurement or arrangement encounters an invalid state."""


class BindingError(PyFluentUIError):
    """Raised when a data binding path or mode is invalid."""


class ResourceNotFoundError(PyFluentUIError):
    """Raised when a requested resource key cannot be resolved."""


class NavigationError(PyFluentUIError):
    """Raised when page navigation fails."""


class XamlParseError(PyFluentUIError):
    """Raised when declarative XML/XAML parsing fails or encounters disallowed elements."""


class BackendError(PyFluentUIError):
    """Raised when the UI backend encounters an initialization or rendering error."""
