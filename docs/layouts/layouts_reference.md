# Layouts Reference

PyFluentUI uses a two-pass `measure(available_size)` and `arrange(final_rect)` layout engine:

- **`StackPanel(orientation="vertical", spacing=0, padding=0)`**: Linear vertical or horizontal stacking.
- **`Grid(row_definitions=..., column_definitions=..., row_spacing=0, column_spacing=0)`**: Supports `Auto`, pixel (`100`), and weighted star (`*`, `2*`) tracks plus `Grid.set_row`, `Grid.set_column`, `Grid.set_row_span`, `Grid.set_column_span`.
- **`Canvas()`**: Absolute positioning via `Canvas.set_left`, `Canvas.set_top`, `Canvas.set_right`, `Canvas.set_bottom`.
- **`WrapPanel(orientation="horizontal", item_spacing=0, line_spacing=0)`**: Wraps overflowing children onto new lines.
- **`DockPanel(last_child_fill=True)`**: Docks children using `DockPanel.set_dock(child, Dock.LEFT|TOP|RIGHT|BOTTOM)`.
- **`RelativePanel()`**: Positions children relative to panel edges or sibling elements.
- **`ScrollViewer(horizontal_scroll_bar_visibility="disabled", vertical_scroll_bar_visibility="auto")`**: Scrollable viewport with mousewheel support.
- **`Viewbox(stretch="uniform", stretch_direction="both")`**: Scales a single child element proportionally.
