# Data Binding Guide

## Observable Properties
Inherit from `ObservableObject` and call `self.notify_property_changed("prop")` or `self.set_property("_prop", value, "prop")`.

## Binding Modes
- `BindingMode.ONE_WAY` — Source -> Target updates
- `BindingMode.TWO_WAY` — Source <-> Target synchronization
- `BindingMode.ONE_TIME` — Single initial read
- `BindingMode.ONE_WAY_TO_SOURCE` — Target -> Source updates

## Example

```python
from pyfluentui.binding import Binding, BindingMode, StringFormatConverter
from pyfluentui.controls import TextBlock, TextBox

input_box = TextBox().bind("text", Binding("username", mode=BindingMode.TWO_WAY))
label = TextBlock().bind("text", Binding("username", converter=StringFormatConverter("Hello, {}!")))
```

Use `ObservableCollection` with `ListView.items_source` for live collection notifications.
