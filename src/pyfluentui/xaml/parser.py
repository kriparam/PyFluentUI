"""Safe XAML-like declarative XML parser for PyFluentUI."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from pyfluentui.binding import Binding, BindingMode
from pyfluentui.controls import (
    AppBarButton,
    AutoSuggestBox,
    BreadcrumbBar,
    Button,
    CalendarDatePicker,
    CalendarView,
    CheckBox,
    ColorPicker,
    ComboBox,
    CommandBar,
    DatePicker,
    DropDownButton,
    Expander,
    GridView,
    HyperlinkButton,
    Image,
    InfoBar,
    ItemsRepeater,
    ListView,
    MediaPlayer,
    NavigationView,
    NavigationViewItem,
    NumberBox,
    PasswordBox,
    Pivot,
    PivotItem,
    ProgressBar,
    ProgressRing,
    RadioButton,
    RatingControl,
    RepeatButton,
    RichEditBox,
    ScrollBar,
    SelectorBar,
    SelectorBarItem,
    Separator,
    Slider,
    SplitButton,
    SymbolIcon,
    TabView,
    TabViewItem,
    TextBlock,
    TextBox,
    TimePicker,
    ToggleButton,
    ToggleSplitButton,
    ToggleSwitch,
    TreeView,
    WebView,
)
from pyfluentui.core import ContentControl, DependencyProperty, FrameworkElement, Window
from pyfluentui.core.exceptions import XamlParseError
from pyfluentui.layout import (
    Canvas,
    ColumnDefinition,
    DockPanel,
    Grid,
    Panel,
    RelativePanel,
    RowDefinition,
    ScrollViewer,
    SplitView,
    StackPanel,
    Viewbox,
    WrapPanel,
)
from pyfluentui.navigation import NavigationFrame, Page
from pyfluentui.styling.resources import find_resource
from pyfluentui.utilities.helpers import to_snake_case

_BINDING_RE = re.compile(r"^\{Binding\s*(.*?)\}$")
_RESOURCE_RE = re.compile(r"^\{StaticResource\s+([A-Za-z0-9_.-]+)\}$")

DEFAULT_XAML_TYPES: dict[str, type[Any]] = {
    "Window": Window,
    "Page": Page,
    "NavigationFrame": NavigationFrame,
    "ContentControl": ContentControl,
    "Panel": Panel,
    "StackPanel": StackPanel,
    "Grid": Grid,
    "RowDefinition": RowDefinition,
    "ColumnDefinition": ColumnDefinition,
    "Canvas": Canvas,
    "WrapPanel": WrapPanel,
    "DockPanel": DockPanel,
    "RelativePanel": RelativePanel,
    "ScrollViewer": ScrollViewer,
    "SplitView": SplitView,
    "Viewbox": Viewbox,
    "Button": Button,
    "RepeatButton": RepeatButton,
    "ToggleButton": ToggleButton,
    "HyperlinkButton": HyperlinkButton,
    "SplitButton": SplitButton,
    "DropDownButton": DropDownButton,
    "ToggleSplitButton": ToggleSplitButton,
    "TextBlock": TextBlock,
    "TextBox": TextBox,
    "PasswordBox": PasswordBox,
    "RichEditBox": RichEditBox,
    "AutoSuggestBox": AutoSuggestBox,
    "NumberBox": NumberBox,
    "CheckBox": CheckBox,
    "RadioButton": RadioButton,
    "ToggleSwitch": ToggleSwitch,
    "ComboBox": ComboBox,
    "Slider": Slider,
    "ProgressBar": ProgressBar,
    "ProgressRing": ProgressRing,
    "Image": Image,
    "Separator": Separator,
    "ScrollBar": ScrollBar,
    "SymbolIcon": SymbolIcon,
    "NavigationView": NavigationView,
    "NavigationViewItem": NavigationViewItem,
    "TabView": TabView,
    "TabViewItem": TabViewItem,
    "CommandBar": CommandBar,
    "AppBarButton": AppBarButton,
    "InfoBar": InfoBar,
    "ItemsRepeater": ItemsRepeater,
    "Expander": Expander,
    "BreadcrumbBar": BreadcrumbBar,
    "TreeView": TreeView,
    "ListView": ListView,
    "GridView": GridView,
    "RatingControl": RatingControl,
    "CalendarDatePicker": CalendarDatePicker,
    "CalendarView": CalendarView,
    "DatePicker": DatePicker,
    "TimePicker": TimePicker,
    "ColorPicker": ColorPicker,
    "Pivot": Pivot,
    "PivotItem": PivotItem,
    "SelectorBar": SelectorBar,
    "SelectorBarItem": SelectorBarItem,
    "WebView": WebView,
    "MediaPlayer": MediaPlayer,
}


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def _coerce_literal(raw: str) -> Any:
    s = raw.strip()
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    try:
        if "." in s:
            return float(s)
        return int(s)
    except ValueError:
        return raw


def _parse_binding_expr(expr: str) -> Binding:
    match = _BINDING_RE.match(expr.strip())
    if not match:
        raise XamlParseError(f"Invalid binding expression: {expr!r}")
    body = match.group(1).strip()
    parts = [p.strip() for p in body.split(",") if p.strip()]
    path = ""
    mode = BindingMode.ONE_WAY
    fallback: Any = None
    has_fallback = False

    for idx, part in enumerate(parts):
        if "=" in part:
            k, v = [x.strip() for x in part.split("=", 1)]
            kl = k.lower()
            if kl == "path":
                path = v
            elif kl == "mode":
                mode = BindingMode.coerce(v)
            elif kl == "fallbackvalue":
                fallback = _coerce_literal(v)
                has_fallback = True
        elif idx == 0:
            path = part

    kwargs: dict[str, Any] = {"path": path, "mode": mode}
    if has_fallback:
        kwargs["fallback_value"] = fallback
    return Binding(**kwargs)


class XamlLoader:
    """Safe declarative XML loader creating PyFluentUI element trees without code execution."""

    def __init__(self, extra_types: dict[str, type[Any]] | None = None) -> None:
        self._types: dict[str, type[Any]] = dict(DEFAULT_XAML_TYPES)
        if extra_types:
            self._types.update(extra_types)

    def register_type(self, tag_name: str, cls: type[Any]) -> None:
        self._types[tag_name] = cls

    def load_file(self, path: str | Path, controller: Any = None) -> Any:
        text = Path(path).read_text(encoding="utf-8")
        return self.load(text, controller=controller)

    def load(self, xml_text: str, controller: Any = None) -> Any:
        if "<!DOCTYPE" in xml_text.upper() or "<!ENTITY" in xml_text.upper():
            raise XamlParseError("XML DTD/ENTITY declarations are disallowed for security")
        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError as exc:
            raise XamlParseError(f"Malformed XML: {exc}") from exc
        return self._build_element(root, controller=controller)

    def _build_element(self, node: ET.Element, controller: Any = None) -> Any:
        tag = _strip_ns(node.tag)
        cls = self._types.get(tag)
        if cls is None:
            raise XamlParseError(f"Disallowed or unknown XAML element <{tag}>")

        instance = cls()
        pending_bindings: list[tuple[str, Binding]] = []
        pending_attached: list[tuple[str, Any]] = []

        for attr_name, attr_val in node.attrib.items():
            clean_name = _strip_ns(attr_name)
            if "." in clean_name:
                pending_attached.append((clean_name, _coerce_literal(attr_val)))
                continue

            snake = to_snake_case(clean_name)

            # Check Binding
            if _BINDING_RE.match(attr_val.strip()):
                pending_bindings.append((snake, _parse_binding_expr(attr_val)))
                continue

            # Check StaticResource
            res_m = _RESOURCE_RE.match(attr_val.strip())
            if res_m:
                res_key = res_m.group(1)
                resolved = find_resource(instance, res_key, default=None)
                if resolved is not None:
                    self._assign_attr(instance, snake, resolved)
                continue

            # Check event wiring against controller
            slot = getattr(instance, snake, None)
            if slot is not None and hasattr(slot, "add") and callable(slot):
                if controller is not None and hasattr(controller, attr_val):
                    handler = getattr(controller, attr_val)
                    if callable(handler):
                        slot.add(handler)
                        continue
                raise XamlParseError(
                    f"Cannot resolve event handler '{attr_val}' for '{tag}.{clean_name}'"
                )

            self._assign_attr(instance, snake, _coerce_literal(attr_val))

        for prop_name, binding in pending_bindings:
            if hasattr(instance, "set_binding"):
                instance.set_binding(prop_name, binding)

        for qual_name, val in pending_attached:
            owner_name, prop_part = qual_name.split(".", 1)
            dp = DependencyProperty.find_attached(f"{owner_name}.{to_snake_case(prop_part)}")
            resolved_val = dp.coerce_and_validate(instance, val) if dp is not None else val
            if hasattr(instance, "set_attached_value"):
                instance.set_attached_value(f"{owner_name}.{to_snake_case(prop_part)}", resolved_val)

        # Process child nodes
        for child_node in list(node):
            child_tag = _strip_ns(child_node.tag)
            if "." in child_tag:
                # Property-element syntax e.g. <Grid.RowDefinitions>
                owner_part, prop_part = child_tag.split(".", 1)
                if owner_part == tag:
                    self._apply_property_element(instance, prop_part, child_node, controller)
                continue

            child_obj = self._build_element(child_node, controller=controller)
            self._attach_child(instance, child_obj)

        return instance

    def _assign_attr(self, instance: Any, snake: str, val: Any) -> None:
        if hasattr(instance, "set_property"):
            try:
                instance.set_property(snake, val)
                return
            except Exception:
                pass
        if hasattr(instance, snake):
            setattr(instance, snake, val)
        else:
            raise XamlParseError(f"Unknown property '{snake}' on {type(instance).__name__}")

    def _apply_property_element(
        self, instance: Any, prop_part: str, prop_node: ET.Element, controller: Any
    ) -> None:
        snake = to_snake_case(prop_part)
        built_items = [self._build_element(sub, controller=controller) for sub in list(prop_node)]
        if snake == "row_definitions" and isinstance(instance, Grid):
            instance.row_definitions.extend(built_items)
        elif snake == "column_definitions" and isinstance(instance, Grid):
            instance.column_definitions.extend(built_items)
        elif len(built_items) == 1:
            self._assign_attr(instance, snake, built_items[0])

    def _attach_child(self, parent: Any, child: Any) -> None:
        if isinstance(parent, Panel):
            parent.add_child(child)
        elif isinstance(parent, NavigationView) and isinstance(child, NavigationViewItem):
            parent.add_menu_item(child)
        elif isinstance(parent, TabView) and isinstance(child, TabViewItem):
            parent.add_tab(child)
        elif isinstance(parent, Pivot) and isinstance(child, PivotItem):
            parent.add_item(child)
        elif isinstance(parent, Window):
            parent.content = child
        elif hasattr(parent, "content"):
            parent.content = child
        else:
            raise XamlParseError(f"Element {type(parent).__name__} cannot host child {type(child).__name__}")


def load_xaml(xml_text: str, controller: Any = None, extra_types: dict[str, type[Any]] | None = None) -> Any:
    """Convenience function to safely parse a XAML-like string into PyFluentUI objects."""
    return XamlLoader(extra_types=extra_types).load(xml_text, controller=controller)
