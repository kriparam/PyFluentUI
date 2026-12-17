# PyFluentUI — API Reference

Auto-generated reference of public modules, classes, and registered DependencyProperties.

## Core Base Classes (`pyfluentui.core`)

### `DependencyObject`
Base object supporting dependency properties, precedence, bindings, and change events.

### `FrameworkElement`
Base class for all layout-participating UI elements in PyFluentUI.
- **DependencyProperties**: `actual_height`, `actual_width`, `data_context`, `height`, `horizontal_alignment`, `is_enabled`, `margin`, `max_height`, `max_width`, `min_height`, `min_width`, `name`, `opacity`, `resources`, `style`, `tag`, `vertical_alignment`, `visibility`, `width`

### `UIElement`
Base class for interactive elements supporting pointer, keyboard, and focus routing.
- **DependencyProperties**: `clip`, `cursor`, `focusable`, `is_focused`, `is_hit_test_visible`, `render_transform`, `tool_tip`

### `Control`
Base class for themed, focusable, templatable WinUI-inspired controls.
- **DependencyProperties**: `background`, `border_brush`, `border_thickness`, `corner_radius`, `font_family`, `font_size`, `font_weight`, `foreground`, `horizontal_content_alignment`, `is_tab_stop`, `padding`, `tab_index`, `template`, `vertical_content_alignment`

### `ContentControl`
Control that hosts arbitrary string or FrameworkElement content.
- **DependencyProperties**: `content`

### `Window`
Top-level desktop window hosting a PyFluentUI FrameworkElement content tree.
- **DependencyProperties**: `background`, `data_context`, `extends_content_into_title_bar`, `height`, `icon`, `max_height`, `max_width`, `min_height`, `min_width`, `resources`, `title`, `topmost`, `transparency`, `width`

### `Application`
Entry point managing PyFluentUI windows, resources, themes, and the UI event loop.

## Controls (`pyfluentui.controls`)

### `AppBarButton`
Fluent toolbar button displaying an icon above a compact label.
- **Properties**: `icon`, `is_compact`, `label`

### `AppBarSeparator`
Visual divider inside CommandBar.

### `AppBarToggleButton`
Toggleable AppBarButton.
- **Properties**: `is_checked`

### `AutoSuggestBox`
Fluent search input box with autocomplete suggestion popup.

### `AutoSuggestBoxQuerySubmittedEventArgs`
Arguments emitted when an AutoSuggestBox query is submitted.

### `AutoSuggestBoxSuggestionChosenEventArgs`
Arguments emitted when an AutoSuggestBox suggestion is chosen.

### `BreadcrumbBar`
Displays clickable hierarchical navigation path segments separated by chevrons.
- **Properties**: `items_source`

### `BreadcrumbBarItemClickedEventArgs`
Arguments emitted when a BreadcrumbBar segment is clicked.

### `Button`
Standard Fluent push button supporting content, commands, and visual states.
- **Properties**: `is_cancel`, `is_default`

### `CalendarView`
Fluent interactive month calendar control.

### `CalendarViewSelectedDatesChangedEventArgs`
Arguments emitted when selected dates change in CalendarView.

### `CheckBox`
Fluent CheckBox control with checked, unchecked, and indeterminate states.
- **Properties**: `content`, `is_checked`, `is_three_state`

### `ColorChangedEventArgs`
Arguments emitted when ColorPicker color changes.

### `ColorPicker`
Fluent HSV color picker with interactive hue bar, spectrum grid, and hex readout.
- **Properties**: `color`

### `ComboBox`
Fluent ComboBox supporting Items, ItemsSource, selection, and floating dropdown list.
- **Properties**: `header`, `is_drop_down_open`, `is_editable`, `items`, `items_source`, `max_drop_down_height`, `placeholder_text`, `selected_index`, `selected_item`, `selected_value`

### `CommandBar`
Fluent horizontal command toolbar with primary commands and overflow '...' flyout.

### `ContentDialog`
Modal Fluent dialog with title, content, and Primary/Secondary/Close buttons.

### `ContentDialogResult`
Result returned by ContentDialog.show().

### `CoreWebView2NavigationEventArgs`
Arguments emitted on WebView navigation events.

### `DataGrid`
Fluent tabular grid control supporting column sorting, row selection, and dict/object items.

### `DataGridColumn`
Column definition for DataGrid.

### `DataGridSortingEventArgs`
Arguments emitted when a DataGrid column header is clicked for sorting.

### `DatePicker`
Fluent date selector displaying Day / Month / Year segments and opening CalendarView.
- **Properties**: `date`, `header`

### `DropDownButton`
Fluent button with trailing chevron that opens a Flyout on click.

### `Expander`
Fluent collapsible card with header toggle and expandable content.
- **Properties**: `header`, `is_expanded`

### `Flyout`
Light-dismiss Fluent popup anchored to a target FrameworkElement.

### `FontIcon`
Displays an icon from a font glyph string.
- **Properties**: `glyph`

### `GridView`
Displays selectable items arranged in a responsive Fluent tile grid.

### `HyperlinkButton`
Fluent link-styled button supporting NavigateUri and Command.
- **Properties**: `navigate_uri`

### `IconElement`
Base class for icon controls.

### `Image`
Displays bitmap images with Stretch scaling modes and optional Pillow support.
- **Properties**: `source`, `stretch`

### `ImageIcon`
Icon control backed by an image source.

### `InfoBar`
Fluent inline alert/status banner with severity badge and close button.
- **Properties**: `is_closable`, `is_open`, `message`, `severity`, `title`

### `InfoBarSeverity`
Severity levels for InfoBar.

### `ItemClickEventArgs`
Arguments emitted when an item is clicked in ListView or GridView.

### `ListView`
Fluent scrollable list control supporting ObservableCollection, selection, and hover states.
- **Properties**: `is_item_click_enabled`, `items_source`, `selected_index`, `selected_item`, `selection_mode`

### `ListViewSelectionMode`
Selection modes for ListView and GridView.

### `MediaPlayer`
Fluent media viewport and transport bar control (Play/Pause/Stop/Seek/Volume).
- **Properties**: `duration`, `is_muted`, `is_playing`, `position`, `source`, `volume`

### `MenuFlyout`
Fluent floating menu popup.

### `MenuFlyoutItem`
Clickable menu item inside a MenuFlyout.

### `MenuFlyoutItemBase`
Base class for MenuFlyout entries.

### `MenuFlyoutSeparator`
Horizontal divider inside a MenuFlyout.

### `NavigationView`
WinUI 3-inspired NavigationView with collapsible pane, vector icons, search slot, nested items, and header.
- **Properties**: `compact_mode_threshold_width`, `compact_pane_length`, `header`, `is_pane_open`, `is_settings_visible`, `open_pane_length`, `pane_display_mode`, `pane_title`, `selected_item`

### `NavigationViewItem`
Item entry inside NavigationView supporting icons, nesting, and selection.

### `NavigationViewItemHeader`
Visual section header inside NavigationView menu_items.

### `NavigationViewItemInvokedEventArgs`
Arguments emitted when a NavigationViewItem is clicked.

### `NavigationViewItemSeparator`
Visual divider line inside NavigationView menu_items.

### `NavigationViewPaneDisplayMode`
Layout modes for NavigationView pane.

### `NavigationViewSelectionChangedEventArgs`
Arguments emitted when NavigationView selection changes.

### `NumberBox`
Fluent numeric input with spin buttons, min/max clamping, and safe expression support.
- **Properties**: `accepts_expression`, `header`, `large_change`, `maximum`, `minimum`, `small_change`, `spin_button_placement_mode`, `value`

### `NumberBoxSpinButtonPlacementMode`
Spin button layout modes for NumberBox.

### `PasswordBox`
Fluent masked password input control.
- **Properties**: `is_password_revealed`, `password`, `password_char`

### `PathIcon`
Displays a custom vector icon scaled from a 24x24 viewbox.
- **Properties**: `data`

### `Pivot`
Headered tab switcher with active Fluent accent underline.
- **Properties**: `selected_index`

### `PivotItem`
Tab page within a Pivot control.

### `ProgressBar`
Fluent horizontal or vertical progress indicator bar.
- **Properties**: `is_indeterminate`, `maximum`, `minimum`, `orientation`, `show_progress_text`, `value`

### `ProgressRing`
Fluent circular progress ring supporting active indeterminate and determinate modes.
- **Properties**: `is_active`, `is_indeterminate`, `maximum`, `minimum`, `value`

### `RadioButton`
Fluent RadioButton with automatic mutual exclusion by GroupName or parent container.
- **Properties**: `content`, `group_name`, `is_checked`

### `RatingControl`
Interactive 5-star (configurable MaxRating) Fluent rating control.
- **Properties**: `caption`, `is_clear_enabled`, `is_read_only`, `max_rating`, `value`

### `RepeatButton`
Button that repeatedly invokes Click while pressed.
- **Properties**: `delay`, `interval`

### `RichEditBox`
Multi-line Fluent rich text editor supporting document text and formatting tags.

### `ScrollBar`
Fluent slim ScrollBar supporting Vertical and Horizontal orientations.
- **Properties**: `maximum`, `minimum`, `orientation`, `value`, `viewport_size`

### `SelectorBar`
WinUI 3 SelectorBar displaying horizontal segmented items with accent indicator.
- **Properties**: `selected_index`

### `SelectorBarItem`
Selectable segment item inside SelectorBar.

### `Separator`
Fluent horizontal or vertical divider hairline.
- **Properties**: `orientation`, `thickness`

### `Slider`
Fluent range slider supporting Minimum, Maximum, Value, ticks, and snapping.
- **Properties**: `header`, `is_snap_to_tick_enabled`, `maximum`, `minimum`, `orientation`, `step_frequency`, `tick_frequency`, `value`

### `SplitButton`
Dual-part button with independent primary action and flyout chevron.

### `SymbolIcon`
Displays a symbol icon resolved via IconRegistry.
- **Properties**: `symbol`

### `TabView`
WinUI 3-inspired multi-tab container with closable tabs and '+' button.
- **Properties**: `is_add_tab_button_visible`, `selected_index`

### `TabViewItem`
Represents a tab header and content page inside a TabView.

### `TabViewTabCloseRequestedEventArgs`
Arguments emitted when a TabViewItem's close button is clicked.

### `TeachingTip`
Fluent contextual tip callout with title, subtitle, and action/close buttons.
- **Properties**: `is_open`

### `TextBlock`
Lightweight Fluent text display control.
- **Properties**: `character_spacing`, `line_height`, `max_lines`, `text`, `text_alignment`, `text_trimming`, `text_wrapping`

### `TextBox`
Fluent single-line or multi-line text input control.
- **Properties**: `accepts_return`, `character_casing`, `clear_button_enabled`, `description`, `header`, `input_scope`, `is_password`, `is_read_only`, `max_length`, `placeholder_text`, `selection_length`, `selection_start`, `text`, `text_wrapping`

### `TextDocument`
WinUI-inspired TextDocument facade for RichEditBox formatting and text access.

### `TimePicker`
Fluent time selector with Hour / Minute / Period segments.
- **Properties**: `clock_identifier`, `header`, `minute_increment`, `time`

### `ToggleButton`
Button that toggles between checked, unchecked, and optional indeterminate states.
- **Properties**: `is_checked`, `is_three_state`

### `ToggleMenuFlyoutItem`
Checkable menu item inside a MenuFlyout.

### `ToggleSplitButton`
SplitButton whose primary region toggles between checked and unchecked states.
- **Properties**: `is_checked`

### `ToggleSwitch`
Fluent ToggleSwitch control with On/Off states and header support.
- **Properties**: `header`, `is_on`, `off_content`, `on_content`

### `ToolTip`
Fluent ToolTip content model and service.
- **Properties**: `is_open`, `placement`

### `ToolTipService`
Attached service for assigning tooltips to UIElements.

### `TreeView`
Fluent hierarchical tree view with expandable nodes and selection indicator.

### `TreeViewItemInvokedEventArgs`
Arguments emitted when a TreeViewNode is clicked.

### `TreeViewNode`
Hierarchical node within a TreeView.

### `WebView`
Web content host with optional pywebview/WebView2 support and Fluent fallback view.
- **Properties**: `source`

## Layout Panels (`pyfluentui.layout`)

### `Canvas`
Absolute-positioning container using Canvas.Left, Top, Right, Bottom attached properties.
- **Properties**: `bottom`, `left`, `right`, `top`

### `ColumnDefinition`
Defines width constraints for a Grid column.

### `DockPanel`
Docks children to outer edges and optionally fills remaining space with the last child.
- **Properties**: `dock`, `last_child_fill`

### `Grid`
Flexible rows-and-columns layout panel with Auto, Pixel, Star, and Span support.
- **Properties**: `column`, `column_spacing`, `column_span`, `row`, `row_spacing`, `row_span`

### `GridLength`
Represents Auto, pixel, or star (*) Grid dimension.

### `GridUnitType`
Sizing unit for RowDefinition and ColumnDefinition.

### `Panel`
Base container managing an ordered collection of child FrameworkElements.
- **Properties**: `background`, `border_brush`, `border_thickness`, `corner_radius`, `elevation`, `padding`

### `RelativePanel`
Positions child elements relative to the panel or named/referenced sibling elements.
- **Properties**: `above`, `align_bottom_with_panel`, `align_left_with_panel`, `align_right_with_panel`, `align_top_with_panel`, `below`, `center_horizontally`, `center_vertically`, `left_of`, `right_of`

### `RowDefinition`
Defines height constraints for a Grid row.

### `ScrollViewer`
Scrollable viewport container for content exceeding available bounds.
- **Properties**: `horizontal_offset`, `horizontal_scroll_bar_visibility`, `vertical_offset`, `vertical_scroll_bar_visibility`, `zoom_mode`

### `StackPanel`
Arranges child elements into a single vertical or horizontal line.
- **Properties**: `orientation`, `spacing`

### `Viewbox`
Scales its child element to fit available bounds.
- **Properties**: `stretch`, `stretch_direction`

### `WrapPanel`
Positions children sequentially and wraps onto new lines when bounds are reached.
- **Properties**: `item_spacing`, `line_spacing`, `orientation`
