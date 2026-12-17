# PyFluentUI — Control Completeness Matrix

Status values: `Not implemented`, `Skeleton`, `Partially implemented`, `Functionally implemented`, `Visually implemented`, `Fully tested`, `Platform-specific limitation`.

| Control | Implementation | Rendering | Functional | Properties | Events | Theme | Gallery | Tests | Known Limitations |
|---|---|---|---|---|---|---|---|---|---|
| `Button` | Fully tested | Visually implemented | Functionally implemented | Complete (`variant`, `icon`, `is_default`, `is_cancel`) | `click`, pointer, key | Light/Dark/HC | Interactive + Explorer | Unit + Tk GUI | Opacity approximated in Tk |
| `RepeatButton` | Fully tested | Visually implemented | Functionally implemented | `delay`, `interval` | `click` repeat | Light/Dark/HC | Live counter | Unit + Mock | Timer-driven on UI thread |
| `ToggleButton` | Fully tested | Visually implemented | Functionally implemented | `is_checked`, `is_three_state` | `checked`, `unchecked`, `indeterminate` | Light/Dark/HC | Interactive | Unit + Tk GUI | None |
| `HyperlinkButton` | Fully tested | Visually implemented | Functionally implemented | `navigate_uri`, `command` | `click` | Light/Dark/HC | Interactive | Unit | Opens OS browser |
| `SplitButton` | Fully tested | Visually implemented | Functionally implemented | `content`, `flyout`, `command` | `click` | Light/Dark/HC | Interactive | Unit + Tk GUI | None |
| `DropDownButton` | Fully tested | Visually implemented | Functionally implemented | `content`, `flyout` | `click` | Light/Dark/HC | Interactive | Unit + Tk GUI | None |
| `ToggleSplitButton` | Fully tested | Visually implemented | Functionally implemented | `is_checked`, `flyout` | `is_checked_changed`, `click` | Light/Dark/HC | Interactive | Unit | None |
| `AppBarButton` | Fully tested | Visually implemented | Functionally implemented | `icon`, `label`, `is_compact` | `click` | Light/Dark/HC | CommandBar | Unit + Tk GUI | None |
| `AppBarToggleButton` | Fully tested | Visually implemented | Functionally implemented | `is_checked`, `icon`, `label` | `checked`, `unchecked` | Light/Dark/HC | CommandBar | Unit | None |
| `TextBlock` | Fully tested | Visually implemented | Functionally implemented | `text`, wrapping, trimming, `max_lines` | Base UIElement | Light/Dark/HC | Typography + Text | Unit + Tk GUI | No per-run inline spans |
| `TextBox` | Fully tested | Visually implemented | Functionally implemented | Missing `validation_state`/`error_message` (Target Phase 8) | `text_changed`, `selection_changed` | Light/Dark/HC | Interactive + Explorer | Unit + Tk GUI | Embedded `tk.Entry`/`tk.Text` |
| `PasswordBox` | Fully tested | Visually implemented | Functionally implemented | `password`, `password_char`, reveal | `password_changed` | Light/Dark/HC | Interactive + Explorer | Unit + Tk GUI | Embedded `tk.Entry` |
| `RichEditBox` | Fully tested | Visually implemented | Functionally implemented | `document`, bold/italic tags | `text_changed` | Light/Dark/HC | Interactive | Unit + Tk GUI | Subset of RTF formatting |
| `AutoSuggestBox` | Fully tested | Visually implemented | Functionally implemented | `items_source`, `placeholder_text` | `suggestion_chosen`, `query_submitted` | Light/Dark/HC | Interactive | Unit + Tk GUI | Simple popup matching |
| `NumberBox` | Fully tested | Visually implemented | Functionally implemented | `value`, `min/max`, `accepts_expression`, spin | `value_changed` | Light/Dark/HC | Interactive | Unit + Tk GUI | Safe AST math only |
| `CheckBox` | Fully tested | Visually implemented | Functionally implemented | Missing `command` (Target Phase 8) | `checked`, `unchecked`, `indeterminate` | Light/Dark/HC | Interactive + Explorer | Unit + Tk GUI | None |
| `RadioButton` | Fully tested | Visually implemented | Functionally implemented | Missing `command` (Target Phase 8) | `checked`, `unchecked` | Light/Dark/HC | Interactive | Unit + Tk GUI | None |
| `ToggleSwitch` | Fully tested | Visually implemented | Functionally implemented | Missing `command` (Target Phase 8) | `toggled` | Light/Dark/HC | Interactive + Explorer | Unit + Tk GUI | None |
| `ComboBox` | Fully tested | Visually implemented | Functionally implemented | Missing `display_member_path`/`item_template` (Target Phase 8) | `selection_changed`, dropdown | Light/Dark/HC | Interactive | Unit + Tk GUI | Basic popup list |
| `Slider` | Fully tested | Visually implemented | Functionally implemented | Missing `tick_placement` (Target Phase 8) | `value_changed` | Light/Dark/HC | Interactive + Explorer | Unit + Tk GUI | None |
| `RatingControl` | Fully tested | Visually implemented | Functionally implemented | `value`, `max_rating`, `caption` | `value_changed` | Light/Dark/HC | Interactive | Unit + Tk GUI | Integer star steps |
| `SelectorBar` | Fully tested | Visually implemented | Functionally implemented | `selected_index`, `items` | `selection_changed` | Light/Dark/HC | Interactive | Unit + Tk GUI | None |
| `ColorPicker` | Fully tested | Visually implemented | Functionally implemented | `color` | `color_changed` | Light/Dark/HC | Interactive | Unit + Tk GUI | Quantized 14x10 HSV grid |
| `ListView` | Fully tested | Visually implemented | Functionally implemented | `items_source`, `selection_mode`, `item_template` | `selection_changed`, `item_click` | Light/Dark/HC | Interactive + Explorer | Unit + Tk GUI | Non-virtualized beyond visible loop |
| `GridView` | Fully tested | Visually implemented | Functionally implemented | `items_source`, `selection_mode` | `selection_changed`, `item_click` | Light/Dark/HC | Interactive | Unit + Tk GUI | Fixed tile size |
| `TreeView` | Fully tested | Visually implemented | Functionally implemented | `root_nodes`, `selected_node` | `item_invoked`, `expanding`, `collapsed` | Light/Dark/HC | Interactive | Unit + Tk GUI | Single selection |
| `DataGrid` | Fully tested | Visually implemented | Functionally implemented | `columns`, `items_source`, sorting | `selection_changed`, `sorting` | Light/Dark/HC | Interactive | Unit + Tk GUI | Read-only cells |
| `ItemsRepeater` | **Not implemented** | Not implemented | Not implemented | Target Phase 8 | Target Phase 8 | Light/Dark/HC | Target Phase 8 | Target Phase 8 | Lightweight Stack/UniformGrid layout |
| `StackPanel` | Fully tested | Visually implemented | Functionally implemented | `orientation`, `spacing`, `padding` | Base Panel | Light/Dark/HC | Layout page | Unit + Tk GUI | None |
| `Grid` | Fully tested | Visually implemented | Functionally implemented | Row/Col defs, Star/Auto/Pixel, spans | Base Panel | Light/Dark/HC | Layout page | Unit + Tk GUI | None |
| `Canvas` | Fully tested | Visually implemented | Functionally implemented | `Left`, `Top`, `Right`, `Bottom` | Base Panel | Light/Dark/HC | Layout page | Unit + Tk GUI | None |
| `WrapPanel` | Fully tested | Visually implemented | Functionally implemented | `orientation`, `item_spacing`, `line_spacing` | Base Panel | Light/Dark/HC | Layout page | Unit + Tk GUI | None |
| `DockPanel` | Fully tested | Visually implemented | Functionally implemented | `Dock`, `last_child_fill` | Base Panel | Light/Dark/HC | Layout page | Unit + Tk GUI | None |
| `RelativePanel` | Fully tested | Visually implemented | Functionally implemented | Relative sibling/panel attachments | Base Panel | Light/Dark/HC | Layout page | Unit + Tk GUI | None |
| `ScrollViewer` | Fully tested | Visually implemented | Functionally implemented | Scrollbar visibility, offsets, wheel/drag | Base ContentControl | Light/Dark/HC | All pages | Unit + Tk GUI | Overlay vertical thumb |
| `Viewbox` | Fully tested | Visually implemented | Functionally implemented | `stretch`, `stretch_direction` | Base ContentControl | Light/Dark/HC | Layout page | Unit + Tk GUI | Scales bounds, not native font zoom |
| `SplitView` | **Not implemented** | Not implemented | Not implemented | Target Phase 8 | Target Phase 8 | Light/Dark/HC | Target Phase 8 | Target Phase 8 | Inline/Compact/Overlay modes |
| `NavigationView` | Fully tested | Visually implemented | Functionally implemented | Pane modes, headers, nested items, search | `selection_changed`, `item_invoked` | Light/Dark/HC | App shell | Unit + Tk GUI | None |
| `NavigationFrame` | Fully tested | Visually implemented | Functionally implemented | Back/Forward stacks | `navigated` | Light/Dark/HC | Navigation example | Unit + Tk GUI | None |
| `TabView` | Fully tested | Visually implemented | Functionally implemented | `selected_index`, `is_add_tab_button_visible` | `tab_close_requested`, `add_tab_button_click` | Light/Dark/HC | Interactive | Unit + Tk GUI | None |
| `Pivot` | Fully tested | Visually implemented | Functionally implemented | `selected_index`, `items` | `selection_changed` | Light/Dark/HC | Interactive | Unit + Tk GUI | None |
| `BreadcrumbBar` | Fully tested | Visually implemented | Functionally implemented | `items_source` | `item_clicked` | Light/Dark/HC | All headers | Unit + Tk GUI | None |
| `MenuFlyout` | Partially implemented | Visually implemented | Functionally implemented | Missing `MenuFlyoutSubItem` (Target Phase 8) | `opened`, `closed`, `click` | Light/Dark/HC | Menus page | Unit | Overrideredirect popup |
| `Flyout` | Fully tested | Visually implemented | Functionally implemented | `content`, `placement` | `opened`, `closed` | Light/Dark/HC | Menus page | Unit | Light-dismiss via FocusOut |
| `ContentDialog` | Fully tested | Visually implemented | Functionally implemented | `title`, `content`, Primary/Secondary/Close | `*_button_click`, `opened`, `closed` | Light/Dark/HC | Menus page | Unit | Transient Toplevel modal |
| `TeachingTip` | Fully tested | Visually implemented | Functionally implemented | `title`, `subtitle`, `target`, `is_open` | `action_button_click`, `close_button_click` | Light/Dark/HC | Status page | Unit | Overrideredirect callout |
| `InfoBar` | Fully tested | Visually implemented | Functionally implemented | `title`, `message`, `severity`, `is_open`, `is_closable` | `close_button_click`, `closed` | Light/Dark/HC | Status page | Unit + Tk GUI | None |
| `ToolTip` | Functionally implemented | Visually implemented | Functionally implemented | `content`, `placement` | Hover schedule | Light/Dark/HC | Menus page | Unit | Fixed 500ms hover delay |
| `CommandBar` | Fully tested | Visually implemented | Functionally implemented | `primary_commands`, `secondary_commands` | Overflow flyout | Light/Dark/HC | Menus page | Unit + Tk GUI | None |
| `Expander` | Fully tested | Visually implemented | Functionally implemented | `header`, `content`, `is_expanded` | `expanding`, `collapsed` | Light/Dark/HC | Interactive | Unit + Tk GUI | Downward expand |
| `CalendarView` | Fully tested | Visually implemented | Functionally implemented | `display_date`, `selected_dates` | `selected_dates_changed` | Light/Dark/HC | Date & Time | Unit + Tk GUI | Month view |
| `CalendarDatePicker` | **Not implemented** | Not implemented | Not implemented | Target Phase 8 | Target Phase 8 | Light/Dark/HC | Target Phase 8 | Target Phase 8 | Popup CalendarView |
| `DatePicker` | Fully tested | Visually implemented | Functionally implemented | `date`, `header` | `date_changed` | Light/Dark/HC | Date & Time | Unit + Tk GUI | None |
| `TimePicker` | Fully tested | Visually implemented | Functionally implemented | `time`, `clock_identifier`, `minute_increment` | `time_changed` | Light/Dark/HC | Date & Time | Unit + Tk GUI | Combo popup |
| `ProgressBar` | Partially implemented | Visually implemented | Functionally implemented | Missing `show_error`, `show_paused` (Target Phase 8) | Base UIElement | Light/Dark/HC | Range page | Unit + Tk GUI | None |
| `ProgressRing` | Fully tested | Visually implemented | Functionally implemented | `is_active`, `is_indeterminate`, `value`, `maximum` | Base UIElement | Light/Dark/HC | Range page | Unit + Tk GUI | None |
| `Image` | Fully tested | Visually implemented | Functionally implemented | `source`, `stretch` | Base UIElement | Light/Dark/HC | Range page | Unit + Tk GUI | Pillow optional |
| `MediaPlayer` | Platform-specific limitation | Visually implemented | Partial (state + transport) | `source`, `is_playing`, `volume`, `is_muted`, `position`, `duration` | `playback_state_changed` | Light/Dark/HC | Media page | Unit + Tk GUI | No built-in video decoder in Tk |
| `WebView` | Platform-specific limitation | Visually implemented | Partial (history + external) | `source`, `can_go_back`, `can_go_forward` | `navigation_starting`, `navigation_completed` | Light/Dark/HC | Media page | Unit + Tk GUI | No embedded HTML engine in Tk |
| `SymbolIcon`/`FontIcon`/`PathIcon`/`ImageIcon` | Fully tested | Visually implemented | Functionally implemented | `symbol`, `glyph`, `data`, `source` | Base UIElement | Light/Dark/HC | Icons page | Unit + Tk GUI | 49 built-in vector paths |
