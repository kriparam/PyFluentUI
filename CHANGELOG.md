# Changelog

All notable changes to PyFluentUI will be documented in this file.

## [0.1.0] - 2026-12-17
### Added
- Complete WinUI 3-inspired core component hierarchy (`DependencyObject`, `FrameworkElement`, `UIElement`, `Control`, `ContentControl`, `Window`, `Application`).
- Dependency property system with validation, coercion, callbacks, inheritance, style precedence, and attached properties.
- Two-pass Measure/Arrange layout engine (`StackPanel`, `Grid`, `Canvas`, `WrapPanel`, `DockPanel`, `RelativePanel`, `ScrollViewer`, `Viewbox`).
- Fluent Design styling system (Light/Dark/System themes, semantic palettes, typography ramp, brushes, `ResourceDictionary`, `Style`, animations).
- 45+ basic and advanced controls rendered via `CanvasRenderer` + hybrid native inputs on `TkinterBackend`.
- Event/RoutedEvent bubbling system, `ICommand`/`RelayCommand`, Data Binding (`OneWay`, `TwoWay`, `OneTime`, `OneWayToSource`), `ObservableObject`, `ObservableCollection`, MVVM, Navigation, IconRegistry, and safe declarative XAML loader.
- Interactive Controls Gallery, 6 example applications, documentation, build scripts, and automated `pytest` test suite (42/42 tests passing).
