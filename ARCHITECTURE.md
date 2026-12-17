# PyFluentUI — Architecture Overview

## 1. Layered Architecture

```
+-------------------------------------------------------------------+
|               Application Layer (User Code / MVVM / XAML)         |
+-------------------------------------------------------------------+
|  Controls Library  |  Layout Panels  |  Navigation  |  Icons       |
+-------------------------------------------------------------------+
|  Core Component Model (FrameworkElement, UIElement, Control)      |
|  DependencyProperty System  |  Events & Commands  |  Data Binding |
+-------------------------------------------------------------------+
|  Styling & Theme Engine (ThemeManager, ResourceDictionary, Styles)|
+-------------------------------------------------------------------+
|  Backend Abstraction (Backend, WidgetHost, EventLoop, Renderer)   |
+-------------------------------------------------------------------+
|  Platform Adapter (TkinterBackend, CanvasRenderer, Win32 Optional)|
+-------------------------------------------------------------------+
```

## 2. Inheritance Hierarchy

```
DependencyObject
 └── FrameworkElement
      ├── UIElement
      │    ├── Control
      │    │    ├── ContentControl (Button, CheckBox, RadioButton, ContentDialog, Expander, ...)
      │    │    ├── ItemsControl (ListView, GridView, TreeView, ComboBox, TabView, ...)
      │    │    ├── RangeBase (Slider, ProgressBar, ProgressRing, RatingControl)
      │    │    └── Input / Specialized Controls (TextBox, PasswordBox, DatePicker, ...)
      │    ├── TextBlock
      │    ├── Image
      │    ├── Separator
      │    └── Panel
      │         ├── StackPanel
      │         ├── Grid
      │         ├── Canvas
      │         ├── WrapPanel
      │         ├── DockPanel
      │         ├── RelativePanel
      │         ├── ScrollViewer
      │         └── Viewbox
```

## 3. Dependency Property & Styling Precedence
Properties are implemented as Python descriptors (`DependencyProperty`) backed by per-instance `PropertyStore`:
1. **Local Value** (explicitly set by developer or active binding target)
2. **Style Setter** (from element `Style` or implicit `Theme` style)
3. **Inherited Value** (for properties marked `inherits=True`, e.g., `data_context`, `font_family`, `font_size`, `foreground`)
4. **Default Value** (from `PropertyMetadata`)

Every change notifies bound listeners, runs property-changed callbacks, and schedules layout/visual invalidation (`invalidate_measure`, `invalidate_arrange`, `invalidate_visual`).

## 4. Two-Pass Layout Engine
1. **Measure Pass (`measure(available_size)`)**: Top-down recursive sizing computing `desired_size` while honoring `width`, `height`, `min_*`, `max_*`, and `margin`.
2. **Arrange Pass (`arrange(final_rect)`)**: Top-down placement resolving `horizontal_alignment`, `vertical_alignment`, `actual_width`, `actual_height`, and invoking `Backend.set_bounds(host, rect)`.
3. Layout invalidations are coalesced per frame on the UI thread via `EventLoop.schedule_idle`.

## 5. Backend & Rendering Strategy
- **Strict Separation**: Public classes never expose `tk.Widget` in their public API. Internal `_host` handles are managed exclusively by `Backend`.
- **Fluent Canvas Rendering (`CanvasRenderer`)**: Draws rounded rectangles, 1px hairline strokes, elevation bottom borders, focus rings, icons, and visual state fills (`Normal`, `PointerOver`, `Pressed`, `Disabled`, `Focused`) using Tkinter `Canvas` primitives.
- **Hybrid Native Input Hosting**: `TextBox`, `PasswordBox`, `RichEditBox`, `NumberBox`, and `AutoSuggestBox` wrap a borderless native `tk.Entry`/`tk.Text` inside a Fluent `CanvasRenderer` frame (including the signature WinUI 3 bottom accent bar on focus) so native cursor, clipboard, selection, and IME work natively while looking Fluent.
- **Headless / Mock Backend**: `MockBackend` enables deterministic unit testing of layout, properties, events, and bindings even without a display server.

## 6. Threading Model
- All UI mutations must execute on the main UI thread.
- `Application.dispatcher` (`Dispatcher.invoke_later` / `invoke_after`) provides thread-safe marshaling from background threads to the Tkinter event loop.

## 7. Security & Optional Dependencies
- Safe XML parsing (`xml.etree.ElementTree` with strict class allowlist and zero `eval`/`exec`).
- Optional dependencies (`Pillow`, `pywebview` / Windows WebView2, `ctypes` Win32 DWM/DPI helpers) degrade gracefully if unavailable.
