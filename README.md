# PyFluentUI

**PyFluentUI** is a reusable, extensible Python desktop UI framework inspired by **Microsoft WinUI 3** and **Fluent Design**, built on Python 3.12+ and Tkinter.

> **Note:** PyFluentUI is *inspired by* WinUI 3 and reproduces its developer experience, component hierarchy, dependency property system, layout engine, data binding, MVVM support, and Fluent Design aesthetic on Tkinter. It is not Microsoft WinUI 3 or a wrapper over the Windows App SDK. See [TECHNICAL_LIMITATIONS.md](TECHNICAL_LIMITATIONS.md) for details.

## Features

- **Unified Component Model**: `DependencyObject` → `FrameworkElement` → `UIElement` → `Control` / `Panel`
- **Dependency Property System**: Typed defaults, validation, coercion, change callbacks, property inheritance, attached properties (`Grid.Row`, `Canvas.Left`, `DockPanel.Dock`)
- **Two-Pass Layout Engine**: `StackPanel`, `Grid` (Auto/Pixel/Star `*`/Spans), `Canvas`, `WrapPanel`, `DockPanel`, `RelativePanel`, `ScrollViewer`, `Viewbox`
- **Fluent Styling & Themes**: Light, Dark, and System themes, semantic color tokens, typography ramp, visual states (`Normal`, `PointerOver`, `Pressed`, `Disabled`, `Focused`)
- **45+ Controls**: Basic and advanced WinUI 3-inspired controls (`NavigationView`, `TabView`, `CommandBar`, `ContentDialog`, `InfoBar`, `ListView`, `TreeView`, `DataGrid`, `CalendarView`, `ColorPicker`, etc.)
- **Events & Commands**: `+=`/`-=` subscriptions, `on_<event>` constructor args, routed bubbling, `RelayCommand`
- **Data Binding & MVVM**: `OneWay`, `TwoWay`, `OneTime`, `OneWayToSource`, `ObservableObject`, `ObservableCollection`, `DataContext`, `ViewModel`
- **Declarative XML UI**: Safe XAML-like parser with resource and binding expressions

## Quick Start

```bash
pip install -e .
```

```python
from pyfluentui import Application, Window
from pyfluentui.controls import Button, TextBlock, TextBox
from pyfluentui.layout import StackPanel


class MainWindow(Window):
    def __init__(self) -> None:
        super().__init__(title="PyFluentUI Application", width=1000, height=700)

        self.panel = StackPanel(orientation="vertical", spacing=12, padding=24)
        self.title_text = TextBlock(
            text="Welcome to PyFluentUI",
            font_size=28,
            font_weight="semibold",
        )
        self.name_input = TextBox(placeholder_text="Enter your name")
        self.submit_button = Button(content="Submit", on_click=self.submit)

        self.panel.add_child(self.title_text)
        self.panel.add_child(self.name_input)
        self.panel.add_child(self.submit_button)
        self.content = self.panel

    def submit(self) -> None:
        print(self.name_input.text)


if __name__ == "__main__":
    app = Application()
    app.run(MainWindow())
```

## Running Tests

```bash
pytest
```
