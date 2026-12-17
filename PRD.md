# PyFluentUI — Product Requirements Document (PRD)

## 1. Vision and Purpose
**PyFluentUI** is a reusable, extensible Python desktop UI framework inspired by **Microsoft WinUI 3** and **Fluent Design**, built on Python 3.12+ and Tkinter/ttk with custom Canvas rendering. It enables Python developers to build modern, themed, data-bound desktop applications without touching raw Tkinter widgets or geometry managers.

> **Disclosure:** PyFluentUI is a WinUI 3-inspired framework implemented on Tkinter. It is *not* Microsoft WinUI 3, does not wrap the Windows App SDK or Windows Composition engine, and explicitly documents all platform limitations.

## 2. Target Audience
- Python desktop application developers seeking a WinUI 3-like developer experience (controls, panels, dependency properties, routed events, data binding, MVVM, and optional declarative XML).
- Cross-platform Python developers targeting Windows 10/11 primarily, with functional support on Linux/macOS X11/Tk environments.

## 3. Core Product Requirements
1. **Unified Component Model**: `DependencyObject -> FrameworkElement -> UIElement -> Control` and `Panel` hierarchy.
2. **Dependency Property System**: Typed properties with defaults, validation, coercion, change notifications, inheritance, styling precedence, and attached properties (`Grid.Row`, `Canvas.Left`, `DockPanel.Dock`, etc.).
3. **2-Pass Layout Engine**: Measure and Arrange passes supporting `StackPanel`, `Grid` (Auto, Pixel, Star `*`, spans), `Canvas`, `WrapPanel`, `DockPanel`, `RelativePanel`, `ScrollViewer`, and `Viewbox`.
4. **Fluent Design System**: Light, Dark, and System themes; semantic color tokens; typography ramp; rounded corners; subtle borders; hover/pressed/focused/disabled visual states.
5. **Comprehensive Control Library**:
   - Basic controls (`Button`, `RepeatButton`, `ToggleButton`, `HyperlinkButton`, `TextBlock`, `TextBox`, `PasswordBox`, `CheckBox`, `RadioButton`, `ToggleSwitch`, `ComboBox`, `Slider`, `ProgressBar`, `ProgressRing`, `Image`, `Separator`, `ScrollBar`).
   - Advanced controls (`NavigationView`, `TabView`, `CommandBar`, `AppBarButton`, `InfoBar`, `ContentDialog`, `TeachingTip`, `Flyout`, `MenuFlyout`, `ToolTip`, `Expander`, `BreadcrumbBar`, `TreeView`, `ListView`, `GridView`, `DataGrid`, `RatingControl`, `NumberBox`, `CalendarView`, `DatePicker`, `TimePicker`, `ColorPicker`, `AutoSuggestBox`, `RichEditBox`, `Pivot`, `SplitButton`, `DropDownButton`, `ToggleSplitButton`, `SelectorBar`, `WebView`, `MediaPlayer`).
6. **Events & Commands**: `+=` / `-=` event subscriptions, constructor `on_<event>` callbacks, routed event bubbling with `handled`, and `ICommand` / `RelayCommand`.
7. **Data Binding & MVVM**: `OneWay`, `TwoWay`, `OneTime`, `OneWayToSource` modes, `ObservableObject`, `ObservableCollection`, `DataContext` inheritance, `ValueConverter`, `ViewModel`, and `ViewModelLocator`.
8. **Navigation & Icons**: `NavigationFrame`, `Page`, `NavigationService`, and an extensible vector/symbol/font/image `IconRegistry`.
9. **Safe Declarative UI (XAML-like)**: Safe XML parser (`defused`/restricted `ElementTree` with no `eval`/`exec`) supporting control trees, attributes, resources, and binding expressions.
10. **Controls Gallery & Packaging**: Interactive Controls Gallery showcasing every control, plus `pip install -e .` packaging, complete documentation, and comprehensive `pytest` test suite.
