"""Unit tests for all advanced WinUI-inspired Fluent controls."""

from __future__ import annotations

import datetime
from pyfluentui.controls import (
    AppBarButton,
    AppBarSeparator,
    AutoSuggestBox,
    BreadcrumbBar,
    CalendarView,
    ColorPicker,
    CommandBar,
    ContentDialog,
    ContentDialogResult,
    DataGrid,
    DataGridColumn,
    DatePicker,
    DropDownButton,
    Expander,
    Flyout,
    GridView,
    InfoBar,
    InfoBarSeverity,
    ListView,
    ListViewSelectionMode,
    MediaPlayer,
    MenuFlyout,
    MenuFlyoutItem,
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
    TeachingTip,
    TextBlock,
    TimePicker,
    ToggleMenuFlyoutItem,
    ToggleSplitButton,
    ToolTip,
    ToolTipService,
    TreeView,
    TreeViewNode,
    WebView,
)
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.icons import IconRegistry, Symbol
from pyfluentui.utilities import Point, Rect, Size


def test_navigation_view_tab_view_pivot_selector_breadcrumb() -> None:
    nav_item1 = NavigationViewItem("Home", icon=Symbol.HOME, tag="home")
    nav_item2 = NavigationViewItem("Settings", icon=Symbol.SETTINGS, tag="settings")
    nav = NavigationView(menu_items=[nav_item1, nav_item2], pane_title="App")
    sel_events: list[object] = []
    nav.selection_changed += lambda _s, e: sel_events.append(e.selected_item)
    nav.selected_item = nav_item1
    assert sel_events == [nav_item1]

    tab1 = TabViewItem("Tab 1", TextBlock("One"))
    tab2 = TabViewItem("Tab 2", TextBlock("Two"))
    tv = TabView(tab_items=[tab1, tab2])
    tv.selected_index = 1
    assert tv.selected_item is tab2
    tv.remove_tab(tab2)
    assert len(tv.tab_items) == 1
    assert tv.selected_index == 0

    pv = Pivot(items=[PivotItem("Overview", TextBlock("A")), PivotItem("Details", TextBlock("B"))])
    pv.selected_index = 1
    assert pv.selected_index == 1

    sb = SelectorBar(items=[SelectorBarItem("All"), SelectorBarItem("Active")])
    sb.selected_index = 1
    assert sb.selected_item is not None and sb.selected_item.text == "Active"

    bc_clicked: list[str] = []
    bc = BreadcrumbBar(items_source=["Home", "Projects", "PyFluentUI"])
    bc.item_clicked += lambda _s, e: bc_clicked.append(str(e.item))
    bc.measure(Size(400, 40))
    bc.arrange(Rect(0, 0, 400, 40))
    # Simulate click on first segment
    bc._handle_pointer_press(PointerEventArgs(position=Point(15, 16)))
    bc._handle_pointer_release(PointerEventArgs(position=Point(15, 16)))
    assert bc_clicked == ["Home"]


def test_dialogs_flyouts_infobar_teachingtip_expander() -> None:
    dlg = ContentDialog(title="Confirm", content="Proceed?", primary_button_text="OK", secondary_button_text="No")
    assert dlg.select_primary() == ContentDialogResult.PRIMARY

    info = InfoBar(title="Saved", message="File stored", severity=InfoBarSeverity.SUCCESS)
    assert info.is_open is True
    info.close()
    assert info.is_open is False
    assert info.measure(Size(400, 100)) == Size(0.0, 0.0)

    tip = TeachingTip(title="Hint", subtitle="Click here")
    tip.is_open = True
    assert tip.is_open is True
    tip._handle_close_btn()
    assert tip.is_open is False

    exp = Expander(header="More", content=TextBlock("Details"))
    exp_events: list[str] = []
    exp.expanding += lambda: exp_events.append("open")
    exp.collapsed += lambda: exp_events.append("close")
    exp.is_expanded = True
    exp.is_expanded = False
    assert exp_events == ["open", "close"]

    t_item = ToggleMenuFlyoutItem("Wrap", is_checked=False)
    m_item = MenuFlyoutItem("Copy")
    clicked = []
    m_item.click += lambda: clicked.append("copy")
    menu = MenuFlyout([m_item, t_item])
    m_item.invoke()
    t_item.invoke()
    assert clicked == ["copy"]
    assert t_item.is_checked is True

    btn = SplitButton(content="Run", flyout=menu)
    dd = DropDownButton(content="Options", flyout=Flyout("Hi"))
    tsb = ToggleSplitButton(content="Format")
    tsb.on_click()
    assert tsb.is_checked is True
    ToolTipService.set_tool_tip(btn, ToolTip("Run task"))
    assert isinstance(ToolTipService.get_tool_tip(btn), ToolTip)
    assert dd.flyout is not None


def test_collections_and_data_grid() -> None:
    lv = ListView(items=["Alpha", "Beta", "Gamma"], selection_mode=ListViewSelectionMode.SINGLE)
    lv.selected_index = 1
    assert lv.selected_item == "Beta"

    gv = GridView(items=["Card 1", "Card 2", "Card 3"])
    gv.selected_index = 2
    assert gv.selected_item == "Card 3"

    n1 = TreeViewNode("Root", is_expanded=True, children=[TreeViewNode("Leaf A"), TreeViewNode("Leaf B")])
    tv = TreeView(root_nodes=[n1])
    assert len(tv._flatten_visible()) == 3
    tv.toggle_node(n1)
    assert len(tv._flatten_visible()) == 1

    cols = [DataGridColumn("Name", "name", 120), DataGridColumn("Role", "role", 120)]
    dg = DataGrid(columns=cols, items_source=[{"name": "Zoe", "role": "Dev"}, {"name": "Amy", "role": "PM"}])
    dg.sort_by(cols[0])
    assert dg.items_source[0]["name"] == "Amy"
    dg.selected_index = 1
    assert dg.selected_item["name"] == "Zoe"


def test_pickers_numberbox_rating_autosuggest_richedit_web_media() -> None:
    rc = RatingControl(max_rating=5)
    rc.value = 4
    assert rc.value == 4.0

    nb = NumberBox(minimum=0, maximum=100, accepts_expression=True)
    nb.commit_text("12 + 3 * 4")
    assert nb.value == 24.0
    nb.step_up()
    assert nb.value == 25.0

    cv = CalendarView()
    target_date = datetime.date(2026, 12, 25)
    cv.selected_date = target_date
    assert cv.selected_date == target_date

    dp = DatePicker(date=target_date)
    assert dp.date == target_date

    tp = TimePicker(time=datetime.time(14, 30), clock_identifier="24HourClock")
    assert tp.time.hour == 14

    cp = ColorPicker(color="#ff0000")
    cp.set_hsv(0.33, 1.0, 1.0)
    assert cp.color.startswith("#")

    asb = AutoSuggestBox(items_source=["Python", "PyFluentUI", "Pytest"])
    chosen: list[object] = []
    asb.suggestion_chosen += lambda _s, e: chosen.append(e.selected_item)
    asb.choose_suggestion("PyFluentUI")
    assert chosen == ["PyFluentUI"]
    assert asb.text == "PyFluentUI"

    reb = RichEditBox()
    reb.document.set_text("Rich text")
    assert reb.document.get_text() == "Rich text"

    wv = WebView()
    wv.navigate("https://example.org/a")
    wv.navigate("https://example.org/b")
    assert wv.can_go_back is True
    wv.go_back()
    assert wv.source == "https://example.org/a"
    assert wv.can_go_forward is True

    mp = MediaPlayer(source="sample.mp4", duration=120.0)
    mp.play()
    assert mp.is_playing is True
    mp.pause()
    assert mp.is_playing is False

    cb = CommandBar(
        primary_commands=[AppBarButton(icon=Symbol.ADD, label="New"), AppBarSeparator()],
        secondary_commands=[AppBarButton(icon=Symbol.SETTINGS, label="Settings")],
    )
    assert cb.measure(Size(300, 60)).width > 0

    sym = SymbolIcon(Symbol.HOME)
    assert IconRegistry.instance().get_glyph(sym.symbol) != ""
