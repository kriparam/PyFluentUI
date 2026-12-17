# PyFluentUI — Property Matrix

## Naming Convention
- **Primary Python API**: `snake_case` (e.g., `is_enabled`, `corner_radius`, `horizontal_alignment`).
- **XAML / Compatibility Layer**: Automatic PascalCase-to-snake_case mapping in XAML parser and optional `get_property("IsEnabled")` / `set_property("IsEnabled", ...)` resolution.

## Core Inheritance Properties

### `FrameworkElement`
| Python Property | WinUI 3 Equivalent | Type | Default | Notes |
|---|---|---|---|---|
| `name` | `Name` | `str \| None` | `None` | Element lookup identifier |
| `width` | `Width` | `float \| None` | `None` | `None` = Auto (`double.NaN` in WinUI) |
| `height` | `Height` | `float \| None` | `None` | `None` = Auto |
| `min_width` | `MinWidth` | `float` | `0.0` | Non-negative |
| `min_height` | `MinHeight` | `float` | `0.0` | Non-negative |
| `max_width` | `MaxWidth` | `float` | `math.inf` | Positive or `inf` |
| `max_height` | `MaxHeight` | `float` | `math.inf` | Positive or `inf` |
| `margin` | `Margin` | `Thickness` | `Thickness(0)` | Accepts `int`, `float`, `(h, v)`, `(l, t, r, b)`, `Thickness` |
| `horizontal_alignment` | `HorizontalAlignment` | `HorizontalAlignment` | `STRETCH` | `LEFT`, `CENTER`, `RIGHT`, `STRETCH` |
| `vertical_alignment` | `VerticalAlignment` | `VerticalAlignment` | `STRETCH` | `TOP`, `CENTER`, `BOTTOM`, `STRETCH` |
| `visibility` | `Visibility` | `Visibility` | `VISIBLE` | `VISIBLE`, `COLLAPSED`, `HIDDEN` |
| `is_enabled` | `IsEnabled` | `bool` | `True` | Inherited downward in effective state |
| `opacity` | `Opacity` | `float` | `1.0` | Clamped `[0.0, 1.0]`; emulated via color blending in Tk |
| `tag` | `Tag` | `Any` | `None` | Arbitrary developer metadata |
| `style` | `Style` | `Style \| None` | `None` | Style setters |
| `resources` | `Resources` | `ResourceDictionary` | empty dict | Scoped resources |
| `data_context` | `DataContext` | `Any` | `None` | Inherited (`inherits=True`) |
| `actual_width` | `ActualWidth` | `float` | `0.0` | Read-only computed width |
| `actual_height` | `ActualHeight` | `float` | `0.0` | Read-only computed height |

### `UIElement`
| Python Property | WinUI 3 Equivalent | Type | Default | Notes |
|---|---|---|---|---|
| `is_hit_test_visible` | `IsHitTestVisible` | `bool` | `True` | Controls pointer event routing |
| `focusable` | `AllowFocusOnInteraction` / Focusable | `bool` | `True` | Keyboard focus eligibility |
| `is_focused` | `FocusState != Unfocused` | `bool` | `False` | Read-only / managed by FocusManager |
| `cursor` | `ProtectedCursor` | `str \| None` | `None` | Cursor token (`arrow`, `hand`, `ibeam`, etc.) |
| `tool_tip` | `ToolTipService.ToolTip` | `str \| ToolTip \| None` | `None` | Managed tooltip binding |
| `render_transform` | `RenderTransform` | `Transform \| None` | `None` | 2D offset/scale applied to canvas/layout bounds (limited rotation in Tk) |
| `clip` | `Clip` | `Rect \| None` | `None` | Rectangular clip region |

### `Control`
| Python Property | WinUI 3 Equivalent | Type | Default | Notes |
|---|---|---|---|---|
| `background` | `Background` | `Brush \| str \| None` | Theme token | Solid/Gradient brush or color |
| `foreground` | `Foreground` | `Brush \| str \| None` | Theme token | Inherited text/icon brush |
| `border_brush` | `BorderBrush` | `Brush \| str \| None` | Theme token | Stroke brush |
| `border_thickness` | `BorderThickness` | `Thickness` | `Thickness(1)` | Stroke width |
| `padding` | `Padding` | `Thickness` | `Thickness(0)` | Inner content padding |
| `font_family` | `FontFamily` | `str` | Theme font | Inherited |
| `font_size` | `FontSize` | `float` | `14.0` | Inherited |
| `font_weight` | `FontWeight` | `str` | `"normal"` | `"normal"`, `"semibold"`, `"bold"`, `"light"` |
| `corner_radius` | `CornerRadius` | `CornerRadius` | `CornerRadius(4)` | Fluent default 4px |
| `horizontal_content_alignment` | `HorizontalContentAlignment` | `HorizontalAlignment` | `CENTER` | Inner content alignment |
| `vertical_content_alignment` | `VerticalContentAlignment` | `VerticalAlignment` | `CENTER` | Inner content alignment |
| `tab_index` | `TabIndex` | `int` | `0` | Tab traversal order |
| `is_tab_stop` | `IsTabStop` | `bool` | `True` | Participates in Tab focus |
| `template` | `Template` | `ControlTemplate \| None` | `None` | Optional custom renderer callback/template |
