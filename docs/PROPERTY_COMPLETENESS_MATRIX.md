# PyFluentUI — Property Completeness Matrix

Legend: `Implemented`, `Partially implemented`, `Missing` (scheduled in Phase 8), `Not applicable`, `Unsupported (Tkinter)`.

| Control / Group | Property | Status | Notes |
|---|---|---|---|
| **Common (`FrameworkElement`/`UIElement`/`Control`)** | `width`, `height`, `min_width`, `min_height`, `max_width`, `max_height` | Implemented | Measured & arranged in 2-pass layout |
| | `margin`, `padding`, `horizontal_alignment`, `vertical_alignment`, `visibility`, `is_enabled` | Implemented | Full layout + inherited `is_enabled` |
| | `opacity` | Partially implemented | Window `-alpha` works natively; child element alpha approximated via color blending |
| | `background`, `foreground`, `border_brush`, `border_thickness`, `corner_radius` | Implemented | Brushes & hex colors supported |
| | `font_family`, `font_size`, `font_weight` | Implemented | Cross-platform scalable resolution |
| | `character_spacing` | Implemented on `TextBlock` | Supported on `TextBlock`; N/A on native `tk.Entry` |
| | `tool_tip`, `tab_index`, `is_tab_stop` | Implemented | Hover tooltip & `Window.move_focus` |
| **`Button`** | `content`, `command`, `command_parameter`, `is_enabled`, `style`, `padding`, `background`, `foreground`, `border_brush`, `corner_radius` | Implemented | Plus `variant` & leading `icon` |
| | `is_default`, `is_cancel` | Partially implemented | Properties exist; `Window` Enter/Escape routing added in Phase 8 |
| **`TextBox`** | `text`, `placeholder_text`, `max_length`, `is_read_only`, `is_password`, `accepts_return`, `text_wrapping`, `header`, `description`, `input_scope` | Implemented | Native `tk.Entry` / `tk.Text` hybrid |
| | `selection` (`selection_start`, `selection_length`, `selected_text`) | Partially implemented | `selected_text` helper added in Phase 8 |
| | `validation_state`, `error_message` | **Missing** | Added in Phase 8 |
| **`CheckBox` / `RadioButton`** | `is_checked`, `is_three_state`, `content`, `group_name`, `is_enabled` | Implemented | Mutual exclusion on `RadioButton` |
| | `command`, `command_parameter` | **Missing** | Added in Phase 8 |
| **`ToggleSwitch`** | `is_on`, `on_content`, `off_content`, `header`, `is_enabled` | Implemented | Animated pill knob |
| | `command`, `command_parameter` | **Missing** | Added in Phase 8 |
| **`Slider`** | `minimum`, `maximum`, `value`, `step_frequency`, `orientation`, `header`, `tick_frequency`, `is_snap_to_tick_enabled`, `is_enabled` | Implemented | Drag & keyboard arrow support |
| | `tick_placement` | **Missing** | Added in Phase 8 (`none`, `top_left`, `bottom_right`, `outside`, `inline`) |
| **`ComboBox`** | `items_source`, `items`, `selected_item`, `selected_index`, `selected_value`, `placeholder_text`, `is_editable`, `is_drop_down_open` | Implemented | Floating popup list |
| | `display_member_path`, `item_template` | **Missing** | Added in Phase 8 |
| **`ProgressBar`** | `minimum`, `maximum`, `value`, `is_indeterminate`, `show_progress_text`, `orientation` | Implemented | Animated indeterminate slide |
| | `show_error`, `show_paused` | **Missing** | Added in Phase 8 (`system_error` / `system_warning` track fill) |
| **`ProgressRing`** | `is_active`, `is_indeterminate`, `maximum`, `value` | Implemented | Animated arc |
| **`Image`** | `source`, `stretch`, `horizontal_alignment`, `vertical_alignment` | Implemented | Pillow `LANCZOS` + Tk fallback |
| **`Layout Panels`** | `orientation`, `spacing`, `row_definitions`, `column_definitions`, spans, `margin`, alignment, attached properties, `scroll_viewer` offsets, `viewbox` stretch | Implemented | Full 2-pass layout engine |
| | `clip` | Unsupported (Tkinter) | Tk widgets clip at container bounds; arbitrary path clipping unsupported in Tk 8.6 |
