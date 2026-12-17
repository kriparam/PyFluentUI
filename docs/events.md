# Events and Commands Guide

## Event Subscription
PyFluentUI supports both `+=` / `-=` operators and `on_<event>` constructor arguments:

```python
btn = Button(content="Save", on_click=lambda: print("Saved!"))
btn.click += on_button_click
btn.click -= on_button_click
```

Handlers may accept `()`, `(args)`, or `(sender, args)`.

## Routed Events
Input events (`pointer_pressed`, `pointer_released`, `key_down`, `key_up`, `got_focus`, `lost_focus`, `click`) bubble upward through `parent` links until `args.handled = True`.

## Commands
Bind `ICommand` / `DelegateCommand` / `RelayCommand` to `Button.command` and `Button.command_parameter` for automatic `is_enabled` synchronization via `can_execute_changed`.
