# Controls Reference

Every control inherits from `Control` (`UIElement` -> `FrameworkElement` -> `DependencyObject`) and supports common properties (`width`, `height`, `margin`, `padding`, `background`, `foreground`, `corner_radius`, `font_size`, `is_enabled`, `visibility`, `tool_tip`, `style`, `data_context`).

## Basic Controls
- `Button(content="", accent=False, command=None, is_default=False, is_cancel=False, on_click=None)` — Events: `click`, `pointer_entered`, `pointer_exited`, `pointer_pressed`, `pointer_released`.
- `RepeatButton(content="", delay=500, interval=100)` — Fires repeated `click` events while held.
- `ToggleButton(content="", is_checked=False, is_three_state=False)` — Events: `checked`, `unchecked`, `indeterminate`.
- `HyperlinkButton(content="", navigate_uri=None, command=None)` — Opens `navigate_uri` or executes `command`.
- `TextBlock(text="", font_size=14, font_weight="normal", text_wrapping="no_wrap", text_trimming="none", max_lines=0)`
- `TextBox(text="", placeholder_text="", header="", description="", max_length=0, is_read_only=False, accepts_return=False, clear_button_enabled=True)` — Events: `text_changed`, `selection_changed`.
- `PasswordBox(password="", password_char="•", placeholder_text="", header="")` — Events: `password_changed`.
- `CheckBox(content="", is_checked=False, is_three_state=False)` — Events: `checked`, `unchecked`, `indeterminate`, `click`.
- `RadioButton(content="", group_name="", is_checked=False)` — Events: `checked`, `unchecked`.
- `ToggleSwitch(header="", is_on=False, on_content="On", off_content="Off")` — Events: `toggled`.
- `ComboBox(items=None, items_source=None, selected_index=-1, placeholder_text="Select an item")` — Events: `selection_changed`, `drop_down_opened`, `drop_down_closed`.
- `Slider(minimum=0, maximum=100, value=0, step_frequency=1, tick_frequency=0, is_snap_to_tick_enabled=False, orientation="horizontal")` — Events: `value_changed`.
- `ProgressBar(value=0, minimum=0, maximum=100, is_indeterminate=False, show_progress_text=False)`
- `ProgressRing(is_active=True, is_indeterminate=True, value=0, maximum=100)`
- `Image(source=None, stretch="uniform")`
- `Separator(orientation="horizontal", thickness=1.0)`
- `ScrollBar(orientation="vertical", minimum=0, maximum=100, value=0, viewport_size=20)`

## Advanced Controls
- `NavigationView` & `NavigationViewItem`, `TabView` & `TabViewItem`, `Pivot` & `PivotItem`, `BreadcrumbBar`, `SelectorBar`
- `CommandBar`, `AppBarButton`, `AppBarToggleButton`, `AppBarSeparator`
- `InfoBar`, `ContentDialog`, `TeachingTip`, `Flyout`, `MenuFlyout`, `ToolTip`, `Expander`
- `ListView`, `GridView`, `TreeView`, `DataGrid`
- `RatingControl`, `NumberBox`, `CalendarView`, `DatePicker`, `TimePicker`, `ColorPicker`, `AutoSuggestBox`, `RichEditBox`
- `SplitButton`, `DropDownButton`, `ToggleSplitButton`, `SymbolIcon`, `FontIcon`, `PathIcon`, `ImageIcon`
- `WebView`, `MediaPlayer`
