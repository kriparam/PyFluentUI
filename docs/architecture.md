# Architecture & Backend Guide

## Layered Design

1. **Application & Window**: `Application` manages lifecycle, `ThemeManager`, `ResourceDictionary`, `Dispatcher`, and `EventLoop`. `Window` hosts the root `FrameworkElement` content tree, runs two-pass layout, and tracks keyboard focus.
2. **Core Component Model**:
   `DependencyObject` -> `FrameworkElement` -> `UIElement` -> `Control` / `Panel`.
3. **DependencyProperty System**:
   Typed properties with validation, coercion, callbacks, `Local > Style > Inherited > Default` precedence, and attached properties (`Grid.row`, `Canvas.left`, `DockPanel.dock`).
4. **Backend Abstraction**:
   `Backend` defines `create_window`, `create_widget`, `set_bounds`, `measure_text`, and `invoke_later`.
   - `TkinterBackend` renders Fluent controls via `CanvasRenderer` (`tk.Canvas`) and hosts native `tk.Entry`/`tk.Text` inside Fluent frames for text inputs.
   - `MockBackend` runs headlessly in memory for deterministic unit testing.
5. **Thread Safety**:
   Use `app.dispatcher.invoke_later(fn)` or `element.dispatch_ui(fn)` to marshal updates from background threads onto the Tkinter UI thread.
