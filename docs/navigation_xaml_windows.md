# Navigation, Custom Controls, XAML, and Windows Compatibility

## Navigation
Use `Page`, `NavigationFrame`, and `NavigationService`:
```python
frame = NavigationFrame()
nav = NavigationService(frame)
nav.register_route("home", HomePage)
nav.navigate("home", parameter={"id": 1})
```

## Custom Controls
Subclass `Control` (or `ContentControl`), register `DependencyProperty` descriptors, override `measure_override(available_size)`, `arrange_override(final_size)`, and `render_control(backend, host)`.

## Safe Declarative XAML-like UI
```python
from pyfluentui.xaml import load_xaml

win = load_xaml('''
<Window Title="My App" Width="800" Height="600">
    <StackPanel Orientation="Vertical" Spacing="12" Padding="24">
        <TextBlock Text="Welcome" FontSize="28"/>
        <TextBox Text="{Binding username, Mode=TwoWay}"/>
        <Button Content="Submit" Click="on_submit"/>
    </StackPanel>
</Window>
''', controller=my_controller)
```
XML DTD/ENTITY declarations are rejected and only allowlisted PyFluentUI classes are instantiated.

## Windows 10/11 Compatibility & Troubleshooting
- High-DPI awareness (`SetProcessDpiAwareness(2)`), Windows dark title bar & Mica DWM attributes (`DwmSetWindowAttribute`), and `AppsUseLightTheme` detection are enabled automatically on Windows via `ctypes` with safe cross-platform fallbacks.
- If a display server is unavailable in headless Linux CI, `MockBackend` runs core/layout/binding tests deterministically while GUI integration tests skip cleanly when `DISPLAY` is unset.
