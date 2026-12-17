# PyFluentUI — Control Matrix

Status values: `NOT_STARTED`, `IN_PROGRESS`, `IMPLEMENTED`, `TESTED`, `VERIFIED`, `BLOCKED`, `NOT_SUPPORTED`.

| Control | WinUI 3 Equivalent | Rendering Strategy | Planned Module | Target Phase | Status |
|---|---|---|---|---|---|
| `Button` | `Microsoft.UI.Xaml.Controls.Button` | Custom Canvas Fluent Surface | `controls/button.py` | Phase 2 | VERIFIED |
| `RepeatButton` | `RepeatButton` | Custom Canvas + Timer Repeat | `controls/repeat_button.py` | Phase 2 | VERIFIED |
| `ToggleButton` | `ToggleButton` | Custom Canvas Fluent Surface | `controls/toggle_button.py` | Phase 2 | VERIFIED |
| `HyperlinkButton` | `HyperlinkButton` | Custom Canvas Text + URI | `controls/hyperlink_button.py` | Phase 2 | VERIFIED |
| `TextBlock` | `TextBlock` | Custom Canvas / Label Layout | `controls/text_block.py` | Phase 2 | VERIFIED |
| `TextBox` | `TextBox` | Hybrid Canvas Frame + Native Entry/Text | `controls/text_box.py` | Phase 2 | VERIFIED |
| `PasswordBox` | `PasswordBox` | Hybrid Canvas Frame + Masked Entry + Reveal | `controls/password_box.py` | Phase 2 | VERIFIED |
| `CheckBox` | `CheckBox` | Custom Canvas Box + Glyph + Label | `controls/check_box.py` | Phase 2 | VERIFIED |
| `RadioButton` | `RadioButton` | Custom Canvas Circle + Group Manager | `controls/radio_button.py` | Phase 2 | VERIFIED |
| `ToggleSwitch` | `ToggleSwitch` | Custom Canvas Pill + Animated Knob | `controls/toggle_switch.py` | Phase 2 | VERIFIED |
| `ComboBox` | `ComboBox` | Custom Canvas + Popup List Flyout | `controls/combo_box.py` | Phase 2 | VERIFIED |
| `Slider` | `Slider` | Custom Canvas Track + Thumb + Ticks | `controls/slider.py` | Phase 2 | VERIFIED |
| `ProgressBar` | `ProgressBar` | Custom Canvas Track + Indicator + Indeterminate | `controls/progress_bar.py` | Phase 2 | VERIFIED |
| `ProgressRing` | `ProgressRing` | Custom Canvas Arc Animation | `controls/progress_ring.py` | Phase 2 | VERIFIED |
| `Image` | `Image` | Canvas Image + Optional Pillow Resampling | `controls/image.py` | Phase 2 | VERIFIED |
| `Separator` | `MenuFlyoutSeparator` / Divider | Custom Canvas Hairline | `controls/separator.py` | Phase 2 | VERIFIED |
| `ScrollBar` | `ScrollBar` | Custom Canvas Fluent ScrollBar | `controls/scrollbar.py` | Phase 2 | VERIFIED |
| `NavigationView` | `NavigationView` | Composite Pane + Header + Content | `controls/navigation_view.py` | Phase 5 | VERIFIED |
| `TabView` | `TabView` | Composite Tab Strip + Content Host | `controls/tab_view.py` | Phase 5 | VERIFIED |
| `CommandBar` | `CommandBar` | Composite Bar + Overflow Flyout | `controls/command_bar.py` | Phase 5 | VERIFIED |
| `AppBarButton` | `AppBarButton` | Custom Canvas Icon + Label Button | `controls/app_bar_button.py` | Phase 5 | VERIFIED |
| `InfoBar` | `InfoBar` | Custom Canvas Severity Banner | `controls/info_bar.py` | Phase 5 | VERIFIED |
| `ContentDialog` | `ContentDialog` | Modal Overlay / Toplevel Dialog | `controls/content_dialog.py` | Phase 5 | VERIFIED |
| `TeachingTip` | `TeachingTip` | Floating Tail Popup Surface | `controls/teaching_tip.py` | Phase 5 | VERIFIED |
| `Flyout` | `Flyout` | Floating Popup Surface | `controls/flyout.py` | Phase 5 | VERIFIED |
| `MenuFlyout` | `MenuFlyout` | Floating Menu Items Popup | `controls/menu_flyout.py` | Phase 5 | VERIFIED |
| `ToolTip` | `ToolTip` | Hover Popup Overlay | `controls/tool_tip.py` | Phase 5 | VERIFIED |
| `Expander` | `Expander` | Collapsible Header + Content Card | `controls/expander.py` | Phase 5 | VERIFIED |
| `BreadcrumbBar` | `BreadcrumbBar` | Horizontal Path Items + Chevron | `controls/breadcrumb_bar.py` | Phase 5 | VERIFIED |
| `TreeView` | `TreeView` | Custom Canvas / Virtualized Tree Nodes | `controls/tree_view.py` | Phase 5 | VERIFIED |
| `ListView` | `ListView` | Scrollable ItemsList + Selection | `controls/list_view.py` | Phase 5 | VERIFIED |
| `GridView` | `GridView` | Wrap/Grid ItemsControl + Selection | `controls/grid_view.py` | Phase 5 | VERIFIED |
| `DataGrid` | `DataGrid` | Sortable Column Headers + Rows Surface | `controls/data_grid.py` | Phase 5 | VERIFIED |
| `RatingControl` | `RatingControl` | Custom Canvas Star Glyph Interaction | `controls/rating_control.py` | Phase 5 | VERIFIED |
| `NumberBox` | `NumberBox` | Hybrid TextBox + Spin Buttons + Math | `controls/number_box.py` | Phase 5 | VERIFIED |
| `CalendarView` | `CalendarView` | Month/Year/Decade Grid Surface | `controls/calendar_view.py` | Phase 5 | VERIFIED |
| `DatePicker` | `DatePicker` | Combo Header + Calendar Flyout | `controls/date_picker.py` | Phase 5 | VERIFIED |
| `TimePicker` | `TimePicker` | Combo Header + Time Selector Flyout | `controls/time_picker.py` | Phase 5 | VERIFIED |
| `ColorPicker` | `ColorPicker` | HSV Spectrum Canvas + Sliders + Hex | `controls/color_picker.py` | Phase 5 | VERIFIED |
| `AutoSuggestBox` | `AutoSuggestBox` | TextBox + Suggestion Popup List | `controls/auto_suggest_box.py` | Phase 5 | VERIFIED |
| `RichEditBox` | `RichEditBox` | Hybrid Fluent Frame + Styled `tk.Text` | `controls/rich_edit_box.py` | Phase 5 | VERIFIED |
| `Pivot` | `Pivot` | Tab Header Strip + Content Switcher | `controls/pivot.py` | Phase 5 | VERIFIED |
| `SplitButton` | `SplitButton` | Dual-Region Canvas + Flyout | `controls/split_button.py` | Phase 5 | VERIFIED |
| `DropDownButton` | `DropDownButton` | Button + Chevron + Flyout | `controls/drop_down_button.py` | Phase 5 | VERIFIED |
| `ToggleSplitButton` | `ToggleSplitButton` | Toggleable SplitButton + Flyout | `controls/toggle_split_button.py` | Phase 5 | VERIFIED |
| `SelectorBar` | `SelectorBar` | Segmented Selector Pill Strip | `controls/selector_bar.py` | Phase 5 | VERIFIED |
| `WebView` | `WebView2` | Optional `pywebview`/WebView2 Adapter + Fallback Banner | `controls/web_view.py` | Phase 5 | VERIFIED |
| `MediaPlayer` | `MediaPlayerElement` | Transport Bar + Optional Backend / Placeholder | `controls/media_player.py` | Phase 5 | VERIFIED |
