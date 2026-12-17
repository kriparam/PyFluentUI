# Styling, Themes, and Typography Guide

## Switching Themes

```python
from pyfluentui import Application, ThemeMode

app = Application(theme_mode=ThemeMode.LIGHT)
app.set_theme(ThemeMode.DARK)
app.set_theme(ThemeMode.SYSTEM)
```

## Semantic Color Tokens

Available on `ThemeManager.instance().palette` and via `element.try_find_resource(key)`:
`Accent`, `AccentLight`, `AccentDark`, `Background`, `Layer`, `LayerAlt`, `Surface`, `SurfaceSecondary`, `TextPrimary`, `TextSecondary`, `TextDisabled`, `Border`, `Divider`, `ControlFill`, `ControlFillSecondary`, `ControlFillDisabled`, `FocusStroke`, `SystemSuccess`, `SystemWarning`, `SystemError`, `SystemInfo`.

## Reusable Styles & Resource Dictionaries

```python
from pyfluentui.controls import Button
from pyfluentui.styling import Style

accent_btn_style = Style(Button, {"CornerRadius": 8, "FontWeight": "semibold"})
btn = Button(content="Save", style=accent_btn_style)
```
