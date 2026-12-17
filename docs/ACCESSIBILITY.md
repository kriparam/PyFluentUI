# PyFluentUI — Accessibility Guide

## Implemented Capabilities
- **Keyboard Navigation**: `Window.move_focus(reverse=...)` traverses `focusable=True` & `is_tab_stop=True` controls ordered by `tab_index`; `Button`, `CheckBox`, `RadioButton`, `ToggleSwitch`, `ComboBox`, `Slider`, and `NavigationView` respond to `Return`/`Space`/arrow keys.
- **Focus Indicators**: All interactive controls render high-visibility Fluent `FocusStroke` outlines when `is_focused=True`.
- **High-Contrast Theme**: `ThemeMode.HIGH_CONTRAST` (`HIGH_CONTRAST_PALETTE`) provides high-contrast borders, text, and accent fills.
- **Reduced Motion**: `AnimationManager` respects `PlatformCapabilities.reduced_motion`.

## Limitations
- `PlatformAccessibility` currently provides a clean stub bridge; full OS screen-reader integration (Windows UI Automation / AT-SPI2 / NSAccessibility) is not implemented via Python standard library alone.
