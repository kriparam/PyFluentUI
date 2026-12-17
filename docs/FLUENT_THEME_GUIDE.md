# PyFluentUI — Fluent Theme Guide

## Built-in Themes (`ThemeMode`)
- `ThemeMode.LIGHT` (`LIGHT_PALETTE`)
- `ThemeMode.DARK` (`DARK_PALETTE`)
- `ThemeMode.HIGH_CONTRAST` (`HIGH_CONTRAST_PALETTE`)
- `ThemeMode.SYSTEM` (queries active OS theme via `PlatformSystemTheme.is_dark_mode()`)

## Switching Themes at Runtime
```python
app.set_theme(ThemeMode.DARK)
```
All open windows, panels, controls, and `ResourceDictionary` lookups update without restarting the application.
