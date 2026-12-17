"""Integration test rendering advanced WinUI-inspired controls on TkinterBackend."""

from __future__ import annotations

import os
import pytest

from pyfluentui import Application, ThemeMode, Window
from pyfluentui.controls import (
    AppBarButton,
    AutoSuggestBox,
    BreadcrumbBar,
    CalendarView,
    ColorPicker,
    CommandBar,
    DataGrid,
    DataGridColumn,
    DatePicker,
    DropDownButton,
    Expander,
    InfoBar,
    InfoBarSeverity,
    ListView,
    MediaPlayer,
    NavigationView,
    NavigationViewItem,
    NumberBox,
    Pivot,
    PivotItem,
    RatingControl,
    RichEditBox,
    SelectorBar,
    SelectorBarItem,
    SplitButton,
    SymbolIcon,
    TabView,
    TabViewItem,
    TextBlock,
    TimePicker,
    TreeView,
    TreeViewNode,
    WebView,
)
from pyfluentui.icons import Symbol
from pyfluentui.layout import ScrollViewer, StackPanel


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_real_tkinter_advanced_controls() -> None:
    app = Application(theme_mode=ThemeMode.LIGHT)
    win = Window(title="Advanced Controls Verification", width=960, height=720)

    stack = StackPanel(orientation="vertical", spacing=10, padding=16)
    stack.add_child(CommandBar(primary_commands=[AppBarButton(icon=Symbol.ADD, label="Add"), AppBarButton(icon=Symbol.SAVE, label="Save")]))
    stack.add_child(InfoBar(title="Ready", message="All advanced controls loaded.", severity=InfoBarSeverity.INFORMATIONAL))
    stack.add_child(BreadcrumbBar(items_source=["Home", "Controls", "Advanced"]))
    stack.add_child(SelectorBar(items=[SelectorBarItem("Overview"), SelectorBarItem("Specs")]))
    stack.add_child(Expander(header="Expandable Section", content=TextBlock("Expanded content"), is_expanded=True))
    stack.add_child(RatingControl(value=4))
    stack.add_child(NumberBox(header="Count", value=42))
    stack.add_child(AutoSuggestBox(items_source=["Alpha", "Beta", "Gamma"]))
    stack.add_child(DatePicker(header="Date"))
    stack.add_child(TimePicker(header="Time"))
    stack.add_child(CalendarView())
    stack.add_child(ColorPicker())
    stack.add_child(ListView(items=["Item 1", "Item 2", "Item 3"]))
    stack.add_child(TreeView(root_nodes=[TreeViewNode("Folder", is_expanded=True, children=[TreeViewNode("File.py")])]))
    stack.add_child(DataGrid(columns=[DataGridColumn("Col1", "c1"), DataGridColumn("Col2", "c2")], items_source=[{"c1": "A", "c2": "1"}]))
    stack.add_child(TabView(tab_items=[TabViewItem("Tab A", TextBlock("Content A"))]))
    stack.add_child(Pivot(items=[PivotItem("Pivot 1", TextBlock("Body"))]))
    stack.add_child(SplitButton(content="Split"))
    stack.add_child(DropDownButton(content="DropDown"))
    stack.add_child(SymbolIcon(Symbol.SETTINGS))
    stack.add_child(RichEditBox(text="Editable notes"))
    stack.add_child(WebView(source="https://example.com"))
    stack.add_child(MediaPlayer(source="demo.mp4"))

    nav_item = NavigationViewItem("Gallery", icon=Symbol.HOME)
    nav = NavigationView(
        pane_title="PyFluentUI",
        header="Advanced Controls",
        menu_items=[nav_item],
        selected_item=nav_item,
        content=ScrollViewer(content=stack),
    )
    win.content = nav

    win.activated += lambda: app.dispatcher.invoke_after(80, app.shutdown)
    assert app.run(win) == 0
    assert nav.actual_width > 0
