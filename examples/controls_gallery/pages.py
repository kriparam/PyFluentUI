"""WinUI 3 Gallery-inspired pages for PyFluentUI Controls Gallery."""

from __future__ import annotations

import datetime
import sys
from pathlib import Path
from typing import Any, Callable

_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from examples.controls_gallery.catalog import GalleryEntry
from examples.controls_gallery.components import (
    CodeViewer,
    ControlExample,
    GalleryTileCard,
    PropertySpec,
    ThemedCard,
    make_page_header,
)
from pyfluentui import Application, ThemeMode
from pyfluentui.binding import Binding, BindingMode, ObservableCollection, ObservableObject, StringFormatConverter
from pyfluentui.controls import (
    AppBarButton,
    AppBarSeparator,
    AutoSuggestBox,
    BreadcrumbBar,
    Button,
    CalendarView,
    CheckBox,
    ColorPicker,
    ComboBox,
    CommandBar,
    ContentDialog,
    DataGrid,
    DataGridColumn,
    DatePicker,
    DropDownButton,
    Expander,
    Flyout,
    GridView,
    HyperlinkButton,
    Image,
    InfoBar,
    InfoBarSeverity,
    ListView,
    ListViewSelectionMode,
    MediaPlayer,
    MenuFlyout,
    MenuFlyoutItem,
    MenuFlyoutSeparator,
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
    TeachingTip,
    TextBlock,
    TextBox,
    TimePicker,
    ToggleButton,
    ToggleMenuFlyoutItem,
    ToggleSplitButton,
    ToggleSwitch,
    ToolTip,
    ToolTipService,
    TreeView,
    TreeViewNode,
    WebView,
)
from pyfluentui.icons import IconRegistry, Symbol
from pyfluentui.layout import (
    Canvas,
    ColumnDefinition,
    DockPanel,
    Grid,
    RelativePanel,
    RowDefinition,
    ScrollViewer,
    StackPanel,
    Viewbox,
    WrapPanel,
)
from pyfluentui.platforms import detect_capabilities
from pyfluentui.styling import MaterialKind, SpacingScale, ThemeManager, TypographyRamp, resolve_material
from pyfluentui.utilities import CornerRadius, Dock, HorizontalAlignment, Orientation, Thickness, VerticalAlignment


def _page_shell(children: list[Any]) -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=16, padding=(28, 20, 28, 32))
    for ch in children:
        stack.add_child(ch)
    return ScrollViewer(content=stack)


def build_home_page(navigate_to: Callable[[str], None], app: Application) -> ScrollViewer:
    palette = ThemeManager.instance().palette

    hero = StackPanel(
        orientation=Orientation.VERTICAL,
        spacing=10,
        padding=24,
        background=palette.hero_background,
        border_brush=palette.border_subtle,
        border_thickness=1.0,
        corner_radius=CornerRadius(10.0),
        elevation=1,
    )
    hero.add_child(TextBlock(text="PyFluentUI Gallery", font_size=32, font_weight="semibold"))
    hero.add_child(
        TextBlock(
            text="A WinUI 3-inspired Python desktop UI framework with custom Fluent Canvas rendering, "
            "DependencyProperties, two-pass layout panels, data binding, MVVM, and cross-platform adapters.",
            font_size=14,
            foreground=palette.text_secondary,
            text_wrapping="wrap",
        )
    )
    hero_btns = StackPanel(orientation=Orientation.HORIZONTAL, spacing=10, horizontal_alignment=HorizontalAlignment.LEFT)
    hero_btns.add_child(Button(content="Getting Started", icon=Symbol.SPARKLE, variant="accent", on_click=lambda: navigate_to("getting_started")))
    hero_btns.add_child(Button(content="Explore Buttons", icon=Symbol.ACCEPT, on_click=lambda: navigate_to("buttons")))
    hero_btns.add_child(Button(content="Switch Theme", icon=Symbol.PALETTE, variant="outline", on_click=lambda: app.set_theme(ThemeMode.DARK if not ThemeManager.instance().current_theme.is_dark else ThemeMode.LIGHT)))
    hero.add_child(hero_btns)

    featured_tiles = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=12, line_spacing=12)
    featured_specs = [
        ("Buttons", "Button, Accent, Subtle, Split, DropDown, Toggle", Symbol.ACCEPT, "buttons"),
        ("Text Controls", "TextBlock, TextBox, PasswordBox, NumberBox, AutoSuggest", Symbol.EDIT, "text"),
        ("Selection Controls", "CheckBox, RadioButton, ToggleSwitch, ComboBox, Rating", Symbol.SLIDERS, "selection"),
        ("Collections", "ListView, GridView, TreeView, sortable DataGrid", Symbol.LIST, "collections"),
        ("Layout Panels", "Grid (* / Auto), StackPanel, WrapPanel, Dock, Relative", Symbol.GRID, "layout"),
        ("Navigation", "NavigationView, TabView, Pivot, BreadcrumbBar", Symbol.LAYERS, "navigation"),
        ("Menus & Dialogs", "CommandBar, ContentDialog, Flyout, MenuFlyout", Symbol.MENU, "menus"),
        ("Themes & Materials", "Light, Dark, HighContrast, Acrylic/Mica surfaces", Symbol.PALETTE, "themes"),
    ]
    for title, desc, icon, key in featured_specs:
        featured_tiles.add_child(GalleryTileCard(title=title, subtitle=desc, icon=icon, on_activate=lambda k=key: navigate_to(k)))

    caps = detect_capabilities()
    info = InfoBar(
        title=f"Active Platform: {caps.os_name.capitalize()}",
        message=f"High-DPI: {caps.high_dpi} | System Theme Detection: {caps.system_theme_detection} | Native Blur: {caps.native_blur}",
        severity=InfoBarSeverity.INFORMATIONAL,
    )

    return _page_shell([
        hero,
        TextBlock(text="Featured Categories", font_size=20, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT),
        featured_tiles,
        info,
    ])


def build_getting_started_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Overview", "Getting Started", "Install PyFluentUI and build your first Fluent desktop window in minutes.", "pyfluentui.Application / pyfluentui.Window", on_home)
    sample = '''from pyfluentui import Application, Window
from pyfluentui.controls import Button, TextBlock, TextBox
from pyfluentui.layout import StackPanel

class MainWindow(Window):
    def __init__(self):
        super().__init__(title="My Fluent App", width=800, height=520)
        panel = StackPanel(spacing=12, padding=24)
        panel.add_child(TextBlock(text="Hello PyFluentUI", font_size=24, font_weight="semibold"))
        name_box = TextBox(placeholder_text="Enter your name")
        panel.add_child(name_box)
        panel.add_child(Button(content="Greet", variant="accent", on_click=lambda: print(name_box.text)))
        self.content = panel

Application().run(MainWindow())'''
    card = ThemedCard(spacing=12, padding=20)
    card.add_child(TextBlock(text="Quick Start Example", font_size=16, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    card.add_child(CodeViewer(code=sample))
    return _page_shell([hdr, card])


def build_buttons_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Basic Input", "Buttons", "Standard, Accent, Subtle, Outline, Icon, Repeat, Toggle, Hyperlink, and Split buttons.", "pyfluentui.controls.Button", on_home)

    b_default = Button(content="Standard Button", horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample(
        "A simple Button with interactive Property Explorer",
        b_default,
        'btn = Button(content="Standard Button", corner_radius=4)\nbtn.click += lambda: print("Clicked!")',
        property_specs=[
            PropertySpec("content", "Content", "text"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
            PropertySpec("accent", "Accent", "bool"),
            PropertySpec("variant", "Variant", "choice", ["default", "accent", "subtle", "outline"]),
            PropertySpec("corner_radius", "CornerRadius", "number", min_val=0, max_val=20, step=2),
            PropertySpec("font_size", "FontSize", "number", min_val=10, max_val=24, step=1),
        ],
        target=b_default,
    )

    variants_row = WrapPanel(item_spacing=10, line_spacing=10)
    variants_row.add_child(Button(content="Default", horizontal_alignment=HorizontalAlignment.LEFT))
    variants_row.add_child(Button(content="Accent", variant="accent", horizontal_alignment=HorizontalAlignment.LEFT))
    variants_row.add_child(Button(content="Subtle", variant="subtle", horizontal_alignment=HorizontalAlignment.LEFT))
    variants_row.add_child(Button(content="Outline", variant="outline", horizontal_alignment=HorizontalAlignment.LEFT))
    variants_row.add_child(Button(content="Save File", icon=Symbol.SAVE, variant="accent", horizontal_alignment=HorizontalAlignment.LEFT))
    variants_row.add_child(Button(content="", icon=Symbol.SETTINGS, horizontal_alignment=HorizontalAlignment.LEFT))
    variants_row.add_child(Button(content="Disabled", is_enabled=False, horizontal_alignment=HorizontalAlignment.LEFT))
    ex2 = ControlExample(
        "Button Styles & Icon Variants",
        variants_row,
        'Button(content="Accent", variant="accent")\nButton(content="Save File", icon=Symbol.SAVE, variant="accent")\nButton(content="Subtle", variant="subtle")\nButton(content="Outline", variant="outline")',
        description="Consistent Fluent states (Normal, PointerOver, Pressed, Focused, Disabled) across all variants.",
    )

    rep_count = [0]
    rep = RepeatButton(content="Hold to Increment (0)", delay=300, interval=80, horizontal_alignment=HorizontalAlignment.LEFT)
    rep.click += lambda: (rep_count.__setitem__(0, rep_count[0] + 1), setattr(rep, "content", f"Hold to Increment ({rep_count[0]})"))
    tog = ToggleButton(content="Bold (3-State)", is_three_state=True, horizontal_alignment=HorizontalAlignment.LEFT)
    link = HyperlinkButton(content="Learn more about Fluent Design", navigate_uri="https://learn.microsoft.com/windows/apps/design/", horizontal_alignment=HorizontalAlignment.LEFT)
    other_row = WrapPanel(item_spacing=12, line_spacing=10, children=[rep, tog, link])
    ex3 = ControlExample(
        "RepeatButton, ToggleButton & HyperlinkButton",
        other_row,
        'RepeatButton(content="Hold", delay=300, interval=80)\nToggleButton(content="Bold", is_three_state=True)\nHyperlinkButton(content="Docs", navigate_uri="https://...")',
    )

    menu = MenuFlyout([MenuFlyoutItem("Build Project"), MenuFlyoutItem("Rebuild All"), MenuFlyoutSeparator(), MenuFlyoutItem("Clean")])
    sp_row = WrapPanel(
        item_spacing=12,
        line_spacing=10,
        children=[
            SplitButton(content="Run Build", flyout=menu, horizontal_alignment=HorizontalAlignment.LEFT),
            DropDownButton(content="Options", flyout=menu, horizontal_alignment=HorizontalAlignment.LEFT),
            ToggleSplitButton(content="Auto-Save", flyout=menu, horizontal_alignment=HorizontalAlignment.LEFT),
        ],
    )
    ex4 = ControlExample(
        "SplitButton, DropDownButton & ToggleSplitButton",
        sp_row,
        'menu = MenuFlyout([MenuFlyoutItem("Build Project")])\nSplitButton(content="Run Build", flyout=menu)\nDropDownButton(content="Options", flyout=menu)',
    )
    return _page_shell([hdr, ex1, ex2, ex3, ex4])


def build_text_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Text", "Text Controls", "Typography display, single/multi-line input, masked passwords, expressions, and autocomplete.", "pyfluentui.controls.TextBox", on_home)

    tb = TextBox(header="Display Name", placeholder_text="Type your name...", description="Updates live below", width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    live_lbl = TextBlock(text="", font_size=13, horizontal_alignment=HorizontalAlignment.LEFT)
    tb.text_changed += lambda _s, e: setattr(live_lbl, "text", f"Live text: {e.new_text!r}")
    tb_stack = StackPanel(spacing=8, children=[tb, live_lbl])
    ex1 = ControlExample(
        "Interactive TextBox",
        tb_stack,
        'tb = TextBox(header="Display Name", placeholder_text="Type...")\ntb.text_changed += lambda s, e: print(e.new_text)',
        property_specs=[
            PropertySpec("placeholder_text", "PlaceholderText", "text"),
            PropertySpec("is_read_only", "IsReadOnly", "bool"),
            PropertySpec("clear_button_enabled", "ClearButtonEnabled", "bool"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
            PropertySpec("character_casing", "CharacterCasing", "choice", ["normal", "upper", "lower"]),
        ],
        target=tb,
    )

    pb = PasswordBox(header="Account Password", placeholder_text="Enter password...", width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    ex2 = ControlExample(
        "PasswordBox with reveal toggle",
        pb,
        'pb = PasswordBox(header="Password", placeholder_text="Enter password...")',
        property_specs=[PropertySpec("is_password_revealed", "RevealPassword", "bool"), PropertySpec("is_enabled", "IsEnabled", "bool")],
        target=pb,
    )

    nb = NumberBox(header="Expression NumberBox (try 12 * 4 + 2)", value=50, minimum=0, maximum=1000, width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    asb = AutoSuggestBox(header="Search Controls", items_source=["Button", "CheckBox", "ComboBox", "DataGrid", "NavigationView", "Slider"], width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    reb = RichEditBox(header="Multi-line RichEditBox", text="Supports multi-line editing and formatting.", width=360, horizontal_alignment=HorizontalAlignment.LEFT)
    ex3 = ControlExample(
        "NumberBox, AutoSuggestBox & RichEditBox",
        StackPanel(spacing=12, children=[nb, asb, reb]),
        'nb = NumberBox(value=50, accepts_expression=True)\nasb = AutoSuggestBox(items_source=["Button", "CheckBox"])\nreb = RichEditBox(text="Notes...")',
    )
    return _page_shell([hdr, ex1, ex2, ex3])


def build_selection_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Basic Input", "Selection Controls", "CheckBox, RadioButton, ToggleSwitch, ComboBox, RatingControl, and SelectorBar.", "pyfluentui.controls.CheckBox", on_home)

    chk = CheckBox(content="Accept License Agreement", is_three_state=True, horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample(
        "Three-State CheckBox",
        chk,
        'chk = CheckBox(content="Accept", is_three_state=True)',
        property_specs=[
            PropertySpec("content", "Content", "text"),
            PropertySpec("is_three_state", "IsThreeState", "bool"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
        ],
        target=chk,
    )

    r1 = RadioButton(content="Fluent Light", group_name="rg_demo", is_checked=True, horizontal_alignment=HorizontalAlignment.LEFT)
    r2 = RadioButton(content="Fluent Dark", group_name="rg_demo", horizontal_alignment=HorizontalAlignment.LEFT)
    r3 = RadioButton(content="Follow System", group_name="rg_demo", horizontal_alignment=HorizontalAlignment.LEFT)
    ex2 = ControlExample(
        "RadioButton Group",
        StackPanel(spacing=6, children=[r1, r2, r3]),
        'RadioButton(content="Fluent Light", group_name="theme", is_checked=True)\nRadioButton(content="Fluent Dark", group_name="theme")',
    )

    sw = ToggleSwitch(header="Wi-Fi Adapter", on_content="Connected", off_content="Disconnected", is_on=True, horizontal_alignment=HorizontalAlignment.LEFT)
    ex3 = ControlExample(
        "Animated ToggleSwitch",
        sw,
        'sw = ToggleSwitch(header="Wi-Fi", on_content="Connected", off_content="Disconnected", is_on=True)',
        property_specs=[
            PropertySpec("is_on", "IsOn", "bool"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
            PropertySpec("on_content", "OnContent", "text"),
            PropertySpec("off_content", "OffContent", "text"),
        ],
        target=sw,
    )

    cmb = ComboBox(header="Preferred Channel", items=["Stable", "Insider Beta", "Canary Dev"], selected_index=0, width=240, horizontal_alignment=HorizontalAlignment.LEFT)
    rat = RatingControl(value=4, max_rating=5, caption="4.0 / 5", horizontal_alignment=HorizontalAlignment.LEFT)
    sel_bar = SelectorBar(items=[SelectorBarItem("All"), SelectorBarItem("Images"), SelectorBarItem("Docs")], horizontal_alignment=HorizontalAlignment.LEFT)
    ex4 = ControlExample(
        "ComboBox, RatingControl & SelectorBar",
        StackPanel(spacing=14, children=[cmb, rat, sel_bar]),
        'ComboBox(items=["Stable", "Beta"], selected_index=0)\nRatingControl(value=4, max_rating=5)\nSelectorBar(items=[SelectorBarItem("All")])',
    )
    return _page_shell([hdr, ex1, ex2, ex3, ex4])


def build_range_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Basic Input", "Range & Basic Controls", "Slider, ProgressBar, ProgressRing, ScrollBar, Separator, and Image.", "pyfluentui.controls.Slider", on_home)

    sl = Slider(header="Master Volume", minimum=0, maximum=100, value=65, tick_frequency=25, width=300, horizontal_alignment=HorizontalAlignment.LEFT)
    pb = ProgressBar(value=65, show_progress_text=True, width=300, horizontal_alignment=HorizontalAlignment.LEFT)
    sl.value_changed += lambda _s, e: setattr(pb, "value", e.new_value)
    pr = ProgressRing(is_active=True, is_indeterminate=False, value=65, width=40, height=40, horizontal_alignment=HorizontalAlignment.LEFT)
    sl.value_changed += lambda _s, e: setattr(pr, "value", e.new_value)

    ex1 = ControlExample(
        "Synchronized Slider, ProgressBar & ProgressRing",
        StackPanel(spacing=12, children=[sl, pb, pr]),
        'slider = Slider(minimum=0, maximum=100, value=65)\nbar = ProgressBar(value=65, show_progress_text=True)\nslider.value_changed += lambda s, e: setattr(bar, "value", e.new_value)',
        property_specs=[
            PropertySpec("value", "Value", "number", min_val=0, max_val=100, step=5),
            PropertySpec("is_snap_to_tick_enabled", "SnapToTick", "bool"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
        ],
        target=sl,
    )

    pb_ind = ProgressBar(is_indeterminate=True, width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    pr_ind = ProgressRing(is_active=True, is_indeterminate=True, width=36, height=36, horizontal_alignment=HorizontalAlignment.LEFT)
    ex2 = ControlExample(
        "Indeterminate Progress Indicators",
        StackPanel(spacing=12, children=[pb_ind, pr_ind]),
        'ProgressBar(is_indeterminate=True)\nProgressRing(is_active=True, is_indeterminate=True)',
        property_specs=[PropertySpec("is_indeterminate", "IsIndeterminate", "bool")],
        target=pb_ind,
    )

    misc = StackPanel(spacing=12, children=[ScrollBar(orientation="horizontal", value=35, width=280, horizontal_alignment=HorizontalAlignment.LEFT), Separator(width=280, horizontal_alignment=HorizontalAlignment.LEFT), Image(width=72, height=72, horizontal_alignment=HorizontalAlignment.LEFT)])
    ex3 = ControlExample("ScrollBar, Separator & Image", misc, 'ScrollBar(orientation="horizontal")\nSeparator()\nImage(width=72, height=72)')
    return _page_shell([hdr, ex1, ex2, ex3])


def build_collections_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Collections", "Collections & DataGrid", "ListView with ObservableCollection, GridView tiles, TreeView hierarchy, and sortable DataGrid.", "pyfluentui.controls.ListView", on_home)

    obs = ObservableCollection(["WinUI 3 Design", "Dependency Properties", "Two-Pass Layout", "MVVM & Commands"])
    lv = ListView(items_source=obs, width=320, height=160, horizontal_alignment=HorizontalAlignment.LEFT)
    add_btn = Button(content="Add Item", icon=Symbol.ADD, on_click=lambda: obs.append(f"Dynamic Item {len(obs)+1}"), horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample(
        "ListView bound to ObservableCollection",
        StackPanel(spacing=8, children=[lv, add_btn]),
        'items = ObservableCollection(["Alpha", "Beta"])\nlv = ListView(items_source=items)\nitems.append("Gamma")',
        property_specs=[PropertySpec("selection_mode", "SelectionMode", "choice", ["single", "multiple", "none"])],
        target=lv,
    )

    gv = GridView(items=["Card A", "Card B", "Card C", "Card D", "Card E", "Card F"], width=420, height=200, horizontal_alignment=HorizontalAlignment.LEFT)
    ex2 = ControlExample("GridView Tile Collection", gv, 'GridView(items=["Card A", "Card B", "Card C"])')

    tv = TreeView(
        root_nodes=[
            TreeViewNode("src/pyfluentui", is_expanded=True, children=[TreeViewNode("core"), TreeViewNode("controls"), TreeViewNode("rendering"), TreeViewNode("platforms")]),
            TreeViewNode("examples", children=[TreeViewNode("controls_gallery"), TreeViewNode("dashboard")]),
        ],
        width=320,
        height=180,
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    ex3 = ControlExample("Hierarchical TreeView", tv, 'TreeView(root_nodes=[TreeViewNode("Root", is_expanded=True, children=[TreeViewNode("Child")])])')

    dg = DataGrid(
        columns=[DataGridColumn("Control", "name", 150), DataGridColumn("Category", "cat", 130), DataGridColumn("Status", "status", 110)],
        items_source=[
            {"name": "NavigationView", "cat": "Navigation", "status": "Verified"},
            {"name": "Button", "cat": "Basic Input", "status": "Verified"},
            {"name": "DataGrid", "cat": "Collections", "status": "Verified"},
            {"name": "ColorPicker", "cat": "Selection", "status": "Verified"},
        ],
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    ex4 = ControlExample("Sortable DataGrid (click headers to sort)", dg, 'DataGrid(columns=[DataGridColumn("Control", "name", 150)], items_source=[...])')
    return _page_shell([hdr, ex1, ex2, ex3, ex4])


def build_layout_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Layout", "Layout Containers", "WinUI two-pass Measure/Arrange panels supporting nested responsive UIs.", "pyfluentui.layout.Grid", on_home)

    grid = Grid(
        row_definitions=[RowDefinition("Auto"), RowDefinition(56)],
        column_definitions=[ColumnDefinition("*"), ColumnDefinition("2*")],
        row_spacing=8,
        column_spacing=8,
        width=380,
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    grid.add_child(Button(content="Header (ColumnSpan 2)", variant="accent"), row=0, column=0, column_span=2)
    grid.add_child(Button(content="Left (1*)"), row=1, column=0)
    grid.add_child(Button(content="Main (2*)"), row=1, column=1)
    ex1 = ControlExample("Grid (Auto, Pixel, Star *, Spans)", grid, 'grid = Grid(row_definitions=["Auto", "*"], column_definitions=["*", "2*"])\ngrid.add_child(header, row=0, column=0, column_span=2)')

    wp = WrapPanel(item_spacing=8, line_spacing=8, width=320, horizontal_alignment=HorizontalAlignment.LEFT, children=[Button(content=f"Tag {i+1}") for i in range(6)])
    ex2 = ControlExample("WrapPanel", wp, 'WrapPanel(item_spacing=8, line_spacing=8)')

    dp = DockPanel(width=360, height=130, horizontal_alignment=HorizontalAlignment.LEFT)
    dp.add_child(Button(content="Top"), dock=Dock.TOP)
    dp.add_child(Button(content="Left"), dock=Dock.LEFT)
    dp.add_child(Button(content="LastChildFill", variant="accent"))
    ex3 = ControlExample("DockPanel", dp, 'dp = DockPanel(last_child_fill=True)\ndp.add_child(top, dock=Dock.TOP)\ndp.add_child(body)')

    rp = RelativePanel(width=360, height=80, horizontal_alignment=HorizontalAlignment.LEFT)
    a = Button(name="a", content="Anchor")
    b = Button(name="b", content="Right Of Anchor", variant="outline")
    RelativePanel.set_align_left_with_panel(a, True)
    RelativePanel.set_right_of(b, a)
    rp.add_child(a)
    rp.add_child(b)
    vb = Viewbox(child=Button(content="Scaled", width=80, height=32), width=200, height=64, horizontal_alignment=HorizontalAlignment.LEFT)
    ex4 = ControlExample("RelativePanel & Viewbox", StackPanel(spacing=12, children=[rp, vb]), 'RelativePanel.set_right_of(b, a)\nViewbox(child=btn, stretch="uniform")')
    return _page_shell([hdr, ex1, ex2, ex3, ex4])


def build_navigation_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Navigation", "Navigation & Tabs", "BreadcrumbBar, TabView with add/close tabs, Pivot, and NavigationView modes.", "pyfluentui.controls.TabView", on_home)

    bc = BreadcrumbBar(items_source=["Home", "Documents", "PyFluentUI", "Controls"], horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample("BreadcrumbBar", bc, 'BreadcrumbBar(items_source=["Home", "Documents", "PyFluentUI"])')

    tv = TabView(
        tab_items=[
            TabViewItem("Tab 1", TextBlock("First tab content", padding=16)),
            TabViewItem("Tab 2", TextBlock("Second tab content", padding=16)),
        ],
        width=480,
        height=160,
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    tv.add_tab_button_click += lambda: tv.add_tab(TabViewItem(f"Tab {len(tv.tab_items)+1}", TextBlock("New tab", padding=16)))
    tv.tab_close_requested += lambda _s, e: tv.remove_tab(e.tab) if e.tab else None
    ex2 = ControlExample("TabView (click '+' to add, 'x' to close)", tv, 'tv = TabView(tab_items=[TabViewItem("Tab 1", content)])\ntv.add_tab_button_click += ...')

    pv = Pivot(items=[PivotItem("Overview", TextBlock("Overview body", padding=12)), PivotItem("API", TextBlock("API details", padding=12))], width=420, height=120, horizontal_alignment=HorizontalAlignment.LEFT)
    ex3 = ControlExample("Pivot", pv, 'Pivot(items=[PivotItem("Overview", body), PivotItem("API", body2)])')
    return _page_shell([hdr, ex1, ex2, ex3])


def build_menus_dialogs_page(win: Any, on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Menus & Dialogs", "Menus, Dialogs & Overlays", "CommandBar, MenuFlyout, Flyout, ContentDialog, and Expander.", "pyfluentui.controls.ContentDialog", on_home)

    cbar = CommandBar(
        primary_commands=[
            AppBarButton(icon=Symbol.ADD, label="New"),
            AppBarButton(icon=Symbol.EDIT, label="Edit"),
            AppBarSeparator(),
            AppBarButton(icon=Symbol.SAVE, label="Save"),
        ],
        secondary_commands=[AppBarButton(icon=Symbol.SETTINGS, label="Settings")],
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    ex1 = ControlExample("CommandBar & AppBarButton", cbar, 'CommandBar(primary_commands=[AppBarButton(icon=Symbol.ADD, label="New")])')

    menu = MenuFlyout([
        MenuFlyoutItem("Copy", icon=Symbol.COPY, shortcut_text="Ctrl+C"),
        MenuFlyoutItem("Paste", icon=Symbol.PASTE, shortcut_text="Ctrl+V"),
        MenuFlyoutSeparator(),
        ToggleMenuFlyoutItem("Word Wrap", is_checked=True),
    ])
    m_btn = Button(content="Open MenuFlyout", icon=Symbol.MENU, horizontal_alignment=HorizontalAlignment.LEFT)
    m_btn.click += lambda: menu.show_at(m_btn)

    fly_btn = Button(content="Open Flyout", horizontal_alignment=HorizontalAlignment.LEFT)
    fly = Flyout(content=TextBlock("Light-dismiss Fluent Flyout!", padding=12))
    fly_btn.click += lambda: fly.show_at(fly_btn)

    dlg_btn = Button(
        content="Open ContentDialog",
        variant="accent",
        horizontal_alignment=HorizontalAlignment.LEFT,
        on_click=lambda: ContentDialog(
            title="Save changes?",
            content="Do you want to save your changes before exiting?",
            primary_button_text="Save",
            secondary_button_text="Don't Save",
            close_button_text="Cancel",
        ).show(win),
    )
    ToolTipService.set_tool_tip(dlg_btn, ToolTip("Opens a modal Fluent ContentDialog"))
    ex2 = ControlExample("MenuFlyout, Flyout, ContentDialog & ToolTip", WrapPanel(item_spacing=12, line_spacing=10, children=[m_btn, fly_btn, dlg_btn]), 'ContentDialog(title="Save?", primary_button_text="Save").show(window)')

    exp = Expander(header="Collapsible Expander Card", content=TextBlock("Expanded content rendered inside the card.", padding=8), is_expanded=True, width=420, horizontal_alignment=HorizontalAlignment.LEFT)
    ex3 = ControlExample("Expander", exp, 'Expander(header="Details", content=TextBlock("Body"), is_expanded=True)')
    return _page_shell([hdr, ex1, ex2, ex3])


def build_status_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Status & Notifications", "Status & Notifications", "InfoBar severity banners, TeachingTip callouts, and Progress indicators.", "pyfluentui.controls.InfoBar", on_home)

    bars = StackPanel(
        spacing=10,
        children=[
            InfoBar(title="Informational", message="Background sync is ready.", severity=InfoBarSeverity.INFORMATIONAL),
            InfoBar(title="Success", message="Package built and verified.", severity=InfoBarSeverity.SUCCESS),
            InfoBar(title="Warning", message="Native backdrop blur is simulated on X11.", severity=InfoBarSeverity.WARNING),
            InfoBar(title="Error", message="Connection timed out. Retry?", severity=InfoBarSeverity.ERROR),
        ],
    )
    ex1 = ControlExample("InfoBar Severities", bars, 'InfoBar(title="Success", message="Saved.", severity=InfoBarSeverity.SUCCESS)')

    tip_btn = Button(content="Show TeachingTip", icon=Symbol.INFO, horizontal_alignment=HorizontalAlignment.LEFT)
    tip = TeachingTip(title="Fluent TeachingTip", subtitle="Contextual callout anchored to a target control.", target=tip_btn)
    tip_btn.click += lambda: setattr(tip, "is_open", True)
    ex2 = ControlExample("TeachingTip", tip_btn, 'TeachingTip(title="Tip", subtitle="Helpful note", target=btn, is_open=True)')
    return _page_shell([hdr, ex1, ex2])


def build_datetime_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Date & Time", "Date & Time Pickers", "CalendarView month grid, DatePicker, and 12/24-hour TimePicker.", "pyfluentui.controls.CalendarView", on_home)

    cal = CalendarView(horizontal_alignment=HorizontalAlignment.LEFT)
    dp = DatePicker(header="Due Date", date=datetime.date.today(), horizontal_alignment=HorizontalAlignment.LEFT)
    tp = TimePicker(header="Alarm Time", time=datetime.time(9, 30), horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample("CalendarView, DatePicker & TimePicker", StackPanel(spacing=14, children=[dp, tp, cal]), 'CalendarView()\nDatePicker(header="Due Date")\nTimePicker(header="Alarm Time")')
    return _page_shell([hdr, ex1])


def build_media_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Media", "Media & WebView", "Fluent MediaPlayer transport controls and WebView host with optional WebView2/pywebview.", "pyfluentui.controls.MediaPlayer", on_home)

    mp = MediaPlayer(source="fluent_demo_clip.mp4", duration=120.0, position=42.0, width=460, height=220, horizontal_alignment=HorizontalAlignment.LEFT)
    wv = WebView(source="https://learn.microsoft.com/windows/apps/winui/winui3/", width=460, height=200, horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample("MediaPlayer & WebView", StackPanel(spacing=16, children=[mp, wv]), 'MediaPlayer(source="clip.mp4")\nWebView(source="https://...")')
    return _page_shell([hdr, ex1])


def build_icons_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Icons", "Vector Icon System", "Crisp 24x24 geometric vector icons rendered natively across Windows, Linux, and macOS.", "pyfluentui.icons.Symbol", on_home)
    grid = WrapPanel(item_spacing=10, line_spacing=10)
    for name in IconRegistry.instance().available_names():
        card = ThemedCard(width=116, height=78, padding=8, spacing=6)
        card.add_child(SymbolIcon(symbol=name, width=22, height=22, horizontal_alignment=HorizontalAlignment.CENTER))
        card.add_child(TextBlock(text=name, font_size=11, text_alignment="center"))
        grid.add_child(card)
    return _page_shell([hdr, grid])


def build_themes_page(app: Application, on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Styles & Themes", "Themes & Fluent Materials", "Live Light, Dark, HighContrast, and System theme switching plus semantic materials.", "pyfluentui.styling.ThemeManager", on_home)
    palette = ThemeManager.instance().palette

    mode_row = WrapPanel(item_spacing=10, line_spacing=8)
    mode_row.add_child(Button(content="Light Theme", variant="accent" if ThemeManager.instance().requested_mode == ThemeMode.LIGHT else "default", on_click=lambda: app.set_theme(ThemeMode.LIGHT)))
    mode_row.add_child(Button(content="Dark Theme", variant="accent" if ThemeManager.instance().requested_mode == ThemeMode.DARK else "default", on_click=lambda: app.set_theme(ThemeMode.DARK)))
    mode_row.add_child(Button(content="High Contrast", variant="accent" if ThemeManager.instance().requested_mode == ThemeMode.HIGH_CONTRAST else "default", on_click=lambda: app.set_theme(ThemeMode.HIGH_CONTRAST)))
    mode_row.add_child(Button(content="Follow System", on_click=lambda: app.set_theme(ThemeMode.SYSTEM)))

    mats_row = WrapPanel(item_spacing=12, line_spacing=12)
    for kind in MaterialKind:
        mat = resolve_material(kind, palette)
        mcard = StackPanel(
            width=210, padding=14, spacing=4,
            background=mat.fill, border_brush=mat.border, border_thickness=1.0, corner_radius=8.0, elevation=mat.elevation_depth,
        )
        mcard.add_child(TextBlock(text=f"{kind.value.capitalize()} Material", font_size=13, font_weight="semibold"))
        mcard.add_child(TextBlock(text=mat.fill.upper(), font_family="Consolas", font_size=11, foreground=palette.text_secondary))
        if mat.is_simulated:
            mcard.add_child(TextBlock(text="Cross-platform tinted fallback", font_size=11, foreground=palette.text_secondary))
        mats_row.add_child(mcard)

    swatches = WrapPanel(item_spacing=10, line_spacing=10)
    for name, color in palette.to_resource_dict().items():
        if isinstance(color, str) and color.startswith("#"):
            tile = ThemedCard(width=164, padding=10, spacing=4)
            tile.add_child(Canvas(height=26, background=color))
            tile.add_child(TextBlock(text=name, font_size=12, font_weight="semibold"))
            tile.add_child(TextBlock(text=color.upper(), font_family="Consolas", font_size=11, foreground=palette.text_secondary))
            swatches.add_child(tile)

    return _page_shell([hdr, mode_row, TextBlock(text="Fluent Materials", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT), mats_row, TextBlock(text="Semantic Color Tokens", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT), swatches])


def build_resources_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Styles & Themes", "Typography, Spacing & Resources", "WinUI 3 Type Ramp, 4px base SpacingScale, and ResourceDictionary lookup.", "pyfluentui.styling.TypographyRamp", on_home)
    palette = ThemeManager.instance().palette

    typo_card = ThemedCard(padding=18, spacing=10)
    typo_card.add_child(TextBlock(text="Typography Ramp", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    for name, tok in TypographyRamp.ALL.items():
        typo_card.add_child(TextBlock(text=f"{name} ({int(tok.font_size)}px, {tok.font_weight})", font_size=tok.font_size, font_weight=tok.font_weight, horizontal_alignment=HorizontalAlignment.LEFT))

    space_card = ThemedCard(padding=18, spacing=8)
    space_card.add_child(TextBlock(text="Spacing Scale (4px..48px)", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    for sp in [4, 8, 12, 16, 20, 24, 32, 40, 48]:
        row = StackPanel(orientation=Orientation.HORIZONTAL, spacing=12)
        row.add_child(TextBlock(text=f"{sp:2d}px", font_family="Consolas", font_size=12, width=44))
        row.add_child(Canvas(width=sp * 4.0, height=14, background=palette.accent))
        space_card.add_child(row)

    return _page_shell([hdr, typo_card, space_card])


def build_advanced_page(on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Advanced", "Advanced Controls & MVVM", "ColorPicker, DataGrid, and live Two-Way MVVM Data Binding.", "pyfluentui.binding.Binding", on_home)

    class DemoVM(ObservableObject):
        def __init__(self) -> None:
            super().__init__()
            self._greeting = "PyFluentUI"

        @property
        def greeting(self) -> str:
            return self._greeting

        @greeting.setter
        def greeting(self, v: str) -> None:
            self.set_property("_greeting", v, "greeting")

    vm = DemoVM()
    bind_panel = StackPanel(spacing=8, data_context=vm)
    bind_panel.add_child(TextBox(header="TwoWay Bound TextBox", width=280, horizontal_alignment=HorizontalAlignment.LEFT).bind("text", Binding("greeting", mode=BindingMode.TWO_WAY)))
    bind_panel.add_child(TextBlock(horizontal_alignment=HorizontalAlignment.LEFT).bind("text", Binding("greeting", converter=StringFormatConverter("Bound ViewModel Value: {}"))))
    ex1 = ControlExample("Two-Way Data Binding", bind_panel, 'tb.bind("text", Binding("greeting", mode=BindingMode.TWO_WAY))')

    cp = ColorPicker(color="#005fb8", horizontal_alignment=HorizontalAlignment.LEFT)
    ex2 = ControlExample("HSV ColorPicker", cp, 'ColorPicker(color="#005fb8")')
    return _page_shell([hdr, ex1, ex2])


def build_search_results_page(query: str, entries: list[GalleryEntry], navigate_to: Callable[[str], None], on_home: Callable[[], None]) -> ScrollViewer:
    hdr = make_page_header("Search", f"Search Results for '{query}'", f"Found {len(entries)} matching controls or categories.", "", on_home)
    if not entries:
        return _page_shell([
            hdr,
            InfoBar(title="No results found", message=f"No controls matched {query!r}. Try 'Button', 'Grid', 'Theme', or 'DataGrid'.", severity=InfoBarSeverity.WARNING, is_closable=False),
        ])
    tiles = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=12, line_spacing=12)
    for entry in entries:
        tiles.add_child(GalleryTileCard(title=entry.title, subtitle=entry.description, icon=entry.icon, on_activate=lambda k=entry.key: navigate_to(k)))
    return _page_shell([hdr, tiles])
