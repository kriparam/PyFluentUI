"""PyFluentUI Controls Gallery — Interactive Showcase of All Controls, Layouts, Themes, and Typography."""

from __future__ import annotations

import datetime
from typing import Any, Callable

from pyfluentui import Application, ThemeMode, Window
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
    MediaPlayer,
    MenuFlyout,
    MenuFlyoutItem,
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
    ToggleSplitButton,
    ToggleSwitch,
    ToolTip,
    ToolTipService,
    TreeView,
    TreeViewNode,
    WebView,
)
from pyfluentui.icons import Symbol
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
from pyfluentui.styling import ThemeManager, TypographyRamp
from pyfluentui.utilities import CornerRadius, Dock, HorizontalAlignment, Orientation, Thickness


class ThemedCard(StackPanel):
    """Fluent card panel that updates its surface/border colors on theme changes."""

    def on_theme_changed(self) -> None:
        palette = ThemeManager.instance().palette
        self.background = palette.card_background
        self.border_brush = palette.card_border
        super().on_theme_changed()


def make_showcase_card(
    name: str,
    control: Any,
    properties_fn: Callable[[], str],
    code_snippet: str,
    toggles: list[tuple[str, Callable[[], None]]] | None = None,
) -> StackPanel:
    """Reusable gallery card showing control name, live control, properties, state controls, and code."""
    palette = ThemeManager.instance().palette
    card = ThemedCard(
        orientation=Orientation.VERTICAL,
        spacing=8,
        padding=16,
        background=palette.card_background,
        border_brush=palette.card_border,
        border_thickness=1,
        corner_radius=CornerRadius(8),
    )
    header_row = StackPanel(orientation=Orientation.HORIZONTAL, spacing=12)
    header_row.add_child(TextBlock(text=name, font_size=16, font_weight="semibold"))
    card.add_child(header_row)

    card.add_child(control)

    prop_label = TextBlock(
        text=f"Properties: {properties_fn()}",
        font_size=12,
        foreground=palette.text_secondary,
    )
    card.add_child(prop_label)

    actions = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=8, line_spacing=6)

    def _toggle_enabled() -> None:
        control.is_enabled = not control.is_enabled
        prop_label.text = f"Properties: {properties_fn()}"

    actions.add_child(Button(content="Toggle IsEnabled", on_click=_toggle_enabled))
    actions.add_child(
        Button(
            content="Refresh Props",
            on_click=lambda: setattr(prop_label, "text", f"Properties: {properties_fn()}"),
        )
    )
    if toggles:
        for lbl, fn in toggles:
            def _make_handler(action: Callable[[], None] = fn) -> Callable[[], None]:
                def _run() -> None:
                    action()
                    prop_label.text = f"Properties: {properties_fn()}"
                return _run
            actions.add_child(Button(content=lbl, on_click=_make_handler()))
    card.add_child(actions)

    card.add_child(
        Expander(
            header="Example Python Code",
            content=TextBlock(text=code_snippet, font_family="Consolas", font_size=12),
            is_expanded=False,
        )
    )
    return card


def build_home_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=14, padding=20)
    stack.add_child(TextBlock(text="PyFluentUI Controls Gallery", font_size=28, font_weight="semibold"))
    stack.add_child(
        TextBlock(
            text="A WinUI 3-inspired Python UI framework with Fluent Design themes, DependencyProperties, two-pass layouts, data binding, and MVVM.",
            font_size=14,
            text_wrapping="wrap",
        )
    )
    stack.add_child(
        InfoBar(
            title="Welcome",
            message="Use the navigation pane to explore all controls, layouts, themes, and typography.",
            severity=InfoBarSeverity.INFORMATIONAL,
        )
    )
    return ScrollViewer(content=stack)


def build_buttons_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    btn = Button(content="Primary Action", accent=True)
    ToolTipService.set_tool_tip(btn, ToolTip("Fluent Accent Button"))
    stack.add_child(
        make_showcase_card(
            "Button",
            btn,
            lambda: f"content={btn.content!r}, accent={btn.accent}, is_enabled={btn.is_enabled}, state={btn.current_visual_state.value}",
            'Button(content="Primary Action", accent=True, on_click=handler)',
            toggles=[("Toggle Accent", lambda: setattr(btn, "accent", not btn.accent))],
        )
    )

    rep_count = [0]
    rep = RepeatButton(content="Hold to Repeat (0)", delay=300, interval=80)
    rep.click += lambda: (rep_count.__setitem__(0, rep_count[0] + 1), setattr(rep, "content", f"Hold to Repeat ({rep_count[0]})"))
    stack.add_child(
        make_showcase_card(
            "RepeatButton",
            rep,
            lambda: f"delay={rep.delay}ms, interval={rep.interval}ms, clicks={rep_count[0]}",
            "RepeatButton(content='Hold', delay=300, interval=80)",
        )
    )

    tog = ToggleButton(content="Toggle Formatting", is_three_state=True)
    stack.add_child(
        make_showcase_card(
            "ToggleButton",
            tog,
            lambda: f"is_checked={tog.is_checked}, is_three_state={tog.is_three_state}",
            "ToggleButton(content='Bold', is_three_state=True)",
        )
    )

    link = HyperlinkButton(content="Open PyFluentUI Docs", navigate_uri="https://example.com")
    stack.add_child(
        make_showcase_card(
            "HyperlinkButton",
            link,
            lambda: f"navigate_uri={link.navigate_uri!r}",
            "HyperlinkButton(content='Docs', navigate_uri='https://example.com')",
        )
    )

    menu = MenuFlyout([MenuFlyoutItem("Run All"), MenuFlyoutItem("Run Selected")])
    sb = SplitButton(content="Execute", flyout=menu)
    dd = DropDownButton(content="More Options", flyout=menu)
    tsb = ToggleSplitButton(content="Pin", flyout=menu)
    row = StackPanel(orientation=Orientation.HORIZONTAL, spacing=8, children=[sb, dd, tsb])
    stack.add_child(
        make_showcase_card(
            "SplitButton / DropDownButton / ToggleSplitButton",
            row,
            lambda: f"toggle_checked={tsb.is_checked}, is_enabled={sb.is_enabled}",
            "SplitButton(content='Execute', flyout=menu)",
        )
    )

    cmd_bar = CommandBar(
        primary_commands=[
            AppBarButton(icon=Symbol.ADD, label="New"),
            AppBarButton(icon=Symbol.EDIT, label="Edit"),
            AppBarSeparator(),
            AppBarButton(icon=Symbol.SAVE, label="Save"),
        ],
        secondary_commands=[AppBarButton(icon=Symbol.SETTINGS, label="Settings")],
    )
    stack.add_child(
        make_showcase_card(
            "CommandBar & AppBarButton",
            cmd_bar,
            lambda: f"primary={len(cmd_bar.primary_commands)}, secondary={len(cmd_bar.secondary_commands)}",
            "CommandBar(primary_commands=[AppBarButton(icon=Symbol.ADD, label='New')])",
        )
    )
    return ScrollViewer(content=stack)


def build_text_inputs_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    tblock = TextBlock(text="Fluent Display TextBlock", font_size=20, font_weight="semibold")
    stack.add_child(
        make_showcase_card(
            "TextBlock",
            tblock,
            lambda: f"text={tblock.text!r}, font_size={tblock.font_size}, weight={tblock.font_weight}",
            "TextBlock(text='Hello', font_size=20, font_weight='semibold')",
        )
    )

    tbox = TextBox(header="Username", placeholder_text="Enter your name", description="Displayed on profile")
    stack.add_child(
        make_showcase_card(
            "TextBox",
            tbox,
            lambda: f"text={tbox.text!r}, is_read_only={tbox.is_read_only}, max_length={tbox.max_length}",
            "TextBox(header='Username', placeholder_text='Enter your name')",
            toggles=[("Toggle ReadOnly", lambda: setattr(tbox, "is_read_only", not tbox.is_read_only))],
        )
    )

    pbox = PasswordBox(header="Password", placeholder_text="Enter secret")
    stack.add_child(
        make_showcase_card(
            "PasswordBox",
            pbox,
            lambda: f"length={len(pbox.password)}, revealed={pbox.is_password_revealed}",
            "PasswordBox(header='Password', placeholder_text='Enter secret')",
        )
    )

    asb = AutoSuggestBox(header="Search Controls", items_source=["Button", "CheckBox", "ComboBox", "DataGrid", "NavigationView"])
    stack.add_child(
        make_showcase_card(
            "AutoSuggestBox",
            asb,
            lambda: f"text={asb.text!r}, suggestions={len(asb.items_source)}",
            "AutoSuggestBox(items_source=['Button', 'CheckBox'])",
        )
    )

    nb = NumberBox(header="Quantity (supports 2+3*4)", value=10, minimum=0, maximum=100)
    stack.add_child(
        make_showcase_card(
            "NumberBox",
            nb,
            lambda: f"value={nb.value}, min={nb.minimum}, max={nb.maximum}",
            "NumberBox(header='Quantity', value=10, minimum=0, maximum=100)",
        )
    )

    reb = RichEditBox(header="Notes", text="Rich multi-line text editor")
    stack.add_child(
        make_showcase_card(
            "RichEditBox",
            reb,
            lambda: f"chars={len(reb.text)}",
            "RichEditBox(header='Notes', text='...')",
        )
    )
    return ScrollViewer(content=stack)


def build_selection_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    chk = CheckBox(content="Enable Telemetry", is_three_state=True)
    stack.add_child(
        make_showcase_card(
            "CheckBox",
            chk,
            lambda: f"is_checked={chk.is_checked}, is_three_state={chk.is_three_state}",
            "CheckBox(content='Enable Telemetry', is_three_state=True)",
        )
    )

    r1 = RadioButton(content="Channel A", group_name="demo_grp", is_checked=True)
    r2 = RadioButton(content="Channel B", group_name="demo_grp")
    r_row = StackPanel(orientation=Orientation.HORIZONTAL, spacing=16, children=[r1, r2])
    stack.add_child(
        make_showcase_card(
            "RadioButton",
            r_row,
            lambda: f"A={r1.is_checked}, B={r2.is_checked}",
            "RadioButton(content='Channel A', group_name='demo_grp', is_checked=True)",
        )
    )

    sw = ToggleSwitch(header="Bluetooth", is_on=True)
    stack.add_child(
        make_showcase_card(
            "ToggleSwitch",
            sw,
            lambda: f"is_on={sw.is_on}",
            "ToggleSwitch(header='Bluetooth', is_on=True)",
        )
    )

    combo = ComboBox(header="Font Family", items=["Segoe UI Variable", "Ubuntu", "Consolas"], selected_index=0)
    stack.add_child(
        make_showcase_card(
            "ComboBox",
            combo,
            lambda: f"selected_index={combo.selected_index}, selected_item={combo.selected_item!r}",
            "ComboBox(items=['Segoe UI Variable', 'Ubuntu'], selected_index=0)",
        )
    )

    rating = RatingControl(value=4, caption="4.0 Stars")
    stack.add_child(
        make_showcase_card(
            "RatingControl",
            rating,
            lambda: f"value={rating.value}, max_rating={rating.max_rating}",
            "RatingControl(value=4, max_rating=5)",
        )
    )

    dp = DatePicker(header="Due Date", date=datetime.date.today())
    tp = TimePicker(header="Reminder Time", time=datetime.time(10, 30))
    stack.add_child(make_showcase_card("DatePicker", dp, lambda: f"date={dp.date}", "DatePicker(header='Due Date')"))
    stack.add_child(make_showcase_card("TimePicker", tp, lambda: f"time={tp.time}", "TimePicker(header='Reminder Time')"))

    cal = CalendarView()
    cp = ColorPicker(color="#0067c0")
    stack.add_child(make_showcase_card("CalendarView", cal, lambda: f"selected_date={cal.selected_date}", "CalendarView()"))
    stack.add_child(make_showcase_card("ColorPicker", cp, lambda: f"color={cp.color}", "ColorPicker(color='#0067c0')"))
    return ScrollViewer(content=stack)


def build_range_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    sl = Slider(header="Volume", minimum=0, maximum=100, value=60, tick_frequency=20)
    pb = ProgressBar(value=60, show_progress_text=True)
    sl.value_changed += lambda _s, e: setattr(pb, "value", e.new_value)

    stack.add_child(
        make_showcase_card(
            "Slider",
            sl,
            lambda: f"value={sl.value}, min={sl.minimum}, max={sl.maximum}",
            "Slider(minimum=0, maximum=100, value=60)",
        )
    )
    stack.add_child(
        make_showcase_card(
            "ProgressBar",
            pb,
            lambda: f"value={pb.value}, is_indeterminate={pb.is_indeterminate}",
            "ProgressBar(value=60, show_progress_text=True)",
            toggles=[("Toggle Indeterminate", lambda: setattr(pb, "is_indeterminate", not pb.is_indeterminate))],
        )
    )

    pr = ProgressRing(is_active=True, is_indeterminate=False, value=75)
    stack.add_child(
        make_showcase_card(
            "ProgressRing",
            pr,
            lambda: f"is_active={pr.is_active}, indeterminate={pr.is_indeterminate}, value={pr.value}",
            "ProgressRing(is_active=True, is_indeterminate=False, value=75)",
            toggles=[("Toggle Indeterminate", lambda: setattr(pr, "is_indeterminate", not pr.is_indeterminate))],
        )
    )

    sb = ScrollBar(orientation=Orientation.HORIZONTAL, value=30)
    sep = Separator()
    img = Image(width=72, height=72)
    stack.add_child(make_showcase_card("ScrollBar", sb, lambda: f"value={sb.value}", "ScrollBar(orientation='horizontal')"))
    stack.add_child(make_showcase_card("Separator", sep, lambda: f"orientation={sep.orientation.value}", "Separator()"))
    stack.add_child(make_showcase_card("Image", img, lambda: f"stretch={img.stretch.value}", "Image(width=72, height=72)"))
    return ScrollViewer(content=stack)


def build_layouts_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    grid = Grid(
        row_definitions=[RowDefinition("Auto"), RowDefinition(60)],
        column_definitions=[ColumnDefinition("*"), ColumnDefinition("2*")],
        row_spacing=6,
        column_spacing=6,
    )
    grid.add_child(Button(content="Header (Span 2)", accent=True), row=0, column=0, column_span=2)
    grid.add_child(Button(content="Col 1*"), row=1, column=0)
    grid.add_child(Button(content="Col 2*"), row=1, column=1)
    stack.add_child(make_showcase_card("Grid", grid, lambda: "2 rows x 2 cols (1*, 2*)", "Grid(row_definitions=[...], column_definitions=['*', '2*'])"))

    wp = WrapPanel(item_spacing=8, line_spacing=8, width=320)
    for i in range(6):
        wp.add_child(Button(content=f"Chip {i+1}"))
    stack.add_child(make_showcase_card("WrapPanel", wp, lambda: f"children={len(wp.children)}", "WrapPanel(item_spacing=8, line_spacing=8)"))

    dp = DockPanel(height=120)
    dp.add_child(Button(content="Top"), dock=Dock.TOP)
    dp.add_child(Button(content="Left"), dock=Dock.LEFT)
    dp.add_child(Button(content="Fill", accent=True))
    stack.add_child(make_showcase_card("DockPanel", dp, lambda: f"last_child_fill={dp.last_child_fill}", "DockPanel(last_child_fill=True)"))

    cv = Canvas(height=80, background="#e8eef5")
    cv.add_child(Button(content="(20, 20)"), left=20, top=20)
    cv.add_child(Button(content="Right 16"), right=16, top=20)
    stack.add_child(make_showcase_card("Canvas", cv, lambda: f"children={len(cv.children)}", "Canvas.set_left(child, 20)"))

    rp = RelativePanel(height=80)
    ra = Button(name="ra", content="Anchor")
    rb = Button(name="rb", content="Right Of Anchor")
    RelativePanel.set_align_left_with_panel(ra, True)
    RelativePanel.set_right_of(rb, ra)
    rp.add_child(ra)
    rp.add_child(rb)
    stack.add_child(make_showcase_card("RelativePanel", rp, lambda: f"children={len(rp.children)}", "RelativePanel.set_right_of(b, a)"))

    vb = Viewbox(child=Button(content="Scaled", width=80, height=32), height=64)
    stack.add_child(make_showcase_card("Viewbox", vb, lambda: f"stretch={vb.stretch.value}", "Viewbox(child=..., stretch='uniform')"))
    return ScrollViewer(content=stack)


def build_dialogs_page(win: Window) -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    info = InfoBar(title="Update Available", message="PyFluentUI 0.1.0 is ready.", severity=InfoBarSeverity.SUCCESS)
    stack.add_child(
        make_showcase_card(
            "InfoBar",
            info,
            lambda: f"severity={info.severity.value}, is_open={info.is_open}",
            "InfoBar(title='Update', message='Ready', severity='success')",
            toggles=[("Reopen InfoBar", lambda: setattr(info, "is_open", True))],
        )
    )

    dlg_btn = Button(
        content="Open ContentDialog",
        accent=True,
        on_click=lambda: ContentDialog(
            title="Confirm Action",
            content="Save changes before closing?",
            primary_button_text="Save",
            secondary_button_text="Discard",
            close_button_text="Cancel",
        ).show(win),
    )
    stack.add_child(make_showcase_card("ContentDialog", dlg_btn, lambda: "Modal Fluent Dialog", "ContentDialog(title='Confirm', primary_button_text='Save').show(window)"))

    fly_btn = Button(content="Show Flyout")
    fly = Flyout(content=TextBlock("This is a Fluent Flyout!", padding=8))
    fly_btn.click += lambda: fly.show_at(fly_btn)
    stack.add_child(make_showcase_card("Flyout", fly_btn, lambda: f"is_open={fly.is_open}", "Flyout(content=...).show_at(button)"))

    tip_btn = Button(content="Show TeachingTip")
    tip = TeachingTip(title="Pro Tip", subtitle="Try switching Light and Dark themes!", target=tip_btn)
    tip_btn.click += lambda: setattr(tip, "is_open", True)
    stack.add_child(make_showcase_card("TeachingTip", tip_btn, lambda: f"is_open={tip.is_open}", "TeachingTip(title='Tip', target=btn, is_open=True)"))

    exp = Expander(header="Advanced Settings", content=TextBlock("Hidden details revealed on expand!"), is_expanded=True)
    stack.add_child(make_showcase_card("Expander", exp, lambda: f"is_expanded={exp.is_expanded}", "Expander(header='Settings', content=...)"))
    return ScrollViewer(content=stack)


def build_collections_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    lv = ListView(items=["Fluent Design", "WinUI 3", "Dependency Properties", "Two-Pass Layout", "MVVM"])
    stack.add_child(make_showcase_card("ListView", lv, lambda: f"selected_index={lv.selected_index}, item={lv.selected_item!r}", "ListView(items=[...])"))

    gv = GridView(items=["Tile 1", "Tile 2", "Tile 3", "Tile 4", "Tile 5", "Tile 6"])
    stack.add_child(make_showcase_card("GridView", gv, lambda: f"selected_index={gv.selected_index}", "GridView(items=[...])"))

    tv = TreeView(
        root_nodes=[
            TreeViewNode("src", is_expanded=True, children=[TreeViewNode("core"), TreeViewNode("controls"), TreeViewNode("layout")]),
            TreeViewNode("tests", children=[TreeViewNode("unit")]),
        ]
    )
    stack.add_child(make_showcase_card("TreeView", tv, lambda: f"selected={tv.selected_node.content if tv.selected_node else None}", "TreeView(root_nodes=[...])"))

    dg = DataGrid(
        columns=[DataGridColumn("Control", "name", 160), DataGridColumn("Category", "cat", 140), DataGridColumn("Status", "status", 120)],
        items_source=[
            {"name": "Button", "cat": "Basic", "status": "Verified"},
            {"name": "NavigationView", "cat": "Navigation", "status": "Verified"},
            {"name": "DataGrid", "cat": "Collections", "status": "Verified"},
        ],
    )
    stack.add_child(make_showcase_card("DataGrid", dg, lambda: f"rows={len(dg.items_source)}, selected={dg.selected_index}", "DataGrid(columns=[...], items_source=[...])"))
    return ScrollViewer(content=stack)


def build_navigation_media_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)

    bc = BreadcrumbBar(items_source=["Home", "Gallery", "Navigation"])
    stack.add_child(make_showcase_card("BreadcrumbBar", bc, lambda: f"items={bc.items_source}", "BreadcrumbBar(items_source=['Home', 'Gallery'])"))

    sb = SelectorBar(items=[SelectorBarItem("All"), SelectorBarItem("Images"), SelectorBarItem("Videos")])
    stack.add_child(make_showcase_card("SelectorBar", sb, lambda: f"selected={sb.selected_index}", "SelectorBar(items=[...])"))

    tv = TabView(tab_items=[TabViewItem("Tab 1", TextBlock("Tab 1 Content", padding=12)), TabViewItem("Tab 2", TextBlock("Tab 2 Content", padding=12))])
    stack.add_child(make_showcase_card("TabView", tv, lambda: f"tabs={len(tv.tab_items)}, selected={tv.selected_index}", "TabView(tab_items=[...])"))

    pv = Pivot(items=[PivotItem("Summary", TextBlock("Summary view", padding=8)), PivotItem("Specs", TextBlock("Specifications", padding=8))])
    stack.add_child(make_showcase_card("Pivot", pv, lambda: f"selected={pv.selected_index}", "Pivot(items=[...])"))

    sym = SymbolIcon(Symbol.HOME)
    stack.add_child(make_showcase_card("SymbolIcon", sym, lambda: f"symbol={sym.symbol}", "SymbolIcon(Symbol.HOME)"))

    wv = WebView(source="https://learn.microsoft.com/windows/apps/winui/winui3/")
    stack.add_child(make_showcase_card("WebView", wv, lambda: f"source={wv.source!r}", "WebView(source='https://...')"))

    mp = MediaPlayer(source="sample_clip.mp4", duration=120.0, position=30.0)
    stack.add_child(make_showcase_card("MediaPlayer", mp, lambda: f"playing={mp.is_playing}, pos={mp.position:.0f}s", "MediaPlayer(source='sample.mp4')"))
    return ScrollViewer(content=stack)


def build_themes_page(app: Application) -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=12, padding=20)
    stack.add_child(TextBlock(text="Theme & Semantic Color Tokens", font_size=22, font_weight="semibold"))

    row = StackPanel(orientation=Orientation.HORIZONTAL, spacing=8)
    row.add_child(Button(content="Light Theme", on_click=lambda: app.set_theme(ThemeMode.LIGHT)))
    row.add_child(Button(content="Dark Theme", on_click=lambda: app.set_theme(ThemeMode.DARK)))
    row.add_child(Button(content="System Theme", on_click=lambda: app.set_theme(ThemeMode.SYSTEM)))
    stack.add_child(row)

    palette = ThemeManager.instance().palette
    swatches = WrapPanel(item_spacing=10, line_spacing=10)
    for name, color in palette.to_resource_dict().items():
        if isinstance(color, str) and color.startswith("#"):
            tile = StackPanel(
                orientation=Orientation.VERTICAL,
                spacing=4,
                padding=10,
                width=160,
                background=palette.card_background,
                border_brush=palette.card_border,
                border_thickness=1,
                corner_radius=6,
            )
            tile.add_child(Canvas(height=28, background=color))
            tile.add_child(TextBlock(text=name, font_size=12, font_weight="semibold"))
            tile.add_child(TextBlock(text=color, font_size=11, foreground=palette.text_secondary))
            swatches.add_child(tile)
    stack.add_child(swatches)
    return ScrollViewer(content=stack)


def build_typography_page() -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=14, padding=20)
    stack.add_child(TextBlock(text="Fluent Type Ramp", font_size=24, font_weight="semibold"))
    for name, token in TypographyRamp.ALL.items():
        stack.add_child(
            TextBlock(
                text=f"{name} — {int(token.font_size)}px ({token.font_weight})",
                font_size=token.font_size,
                font_weight=token.font_weight,
            )
        )
    return ScrollViewer(content=stack)


def create_gallery_window(app: Application) -> Window:
    win = Window(title="PyFluentUI Controls Gallery", width=1160, height=780)
    pages_cache: dict[str, Any] = {}

    nav_items = [
        NavigationViewItem("Home", icon=Symbol.HOME, tag="home"),
        NavigationViewItem("Buttons", icon=Symbol.ACCEPT, tag="buttons"),
        NavigationViewItem("Text Inputs", icon=Symbol.EDIT, tag="text"),
        NavigationViewItem("Selection", icon=Symbol.FILTER, tag="selection"),
        NavigationViewItem("Range & Media", icon=Symbol.PLAY, tag="range"),
        NavigationViewItem("Layouts", icon=Symbol.GRID, tag="layouts"),
        NavigationViewItem("Dialogs & Flyouts", icon=Symbol.INFO, tag="dialogs"),
        NavigationViewItem("Collections", icon=Symbol.LIST, tag="collections"),
        NavigationViewItem("Navigation", icon=Symbol.GLOBE, tag="navigation"),
        NavigationViewItem("Themes", icon=Symbol.PALETTE, tag="themes"),
        NavigationViewItem("Typography", icon=Symbol.DOCUMENT, tag="typography"),
    ]

    nav = NavigationView(
        pane_title="PyFluentUI Gallery",
        header="Home",
        menu_items=nav_items,
        selected_item=nav_items[0],
        content=build_home_page(),
    )

    def get_page(tag: str) -> Any:
        if tag in pages_cache:
            return pages_cache[tag]
        builders: dict[str, Callable[[], Any]] = {
            "home": build_home_page,
            "buttons": build_buttons_page,
            "text": build_text_inputs_page,
            "selection": build_selection_page,
            "range": build_range_page,
            "layouts": build_layouts_page,
            "dialogs": lambda: build_dialogs_page(win),
            "collections": build_collections_page,
            "navigation": build_navigation_media_page,
            "themes": lambda: build_themes_page(app),
            "typography": build_typography_page,
        }
        page = builders.get(tag, build_home_page)()
        pages_cache[tag] = page
        return page

    def on_nav_changed(_s: Any, args: Any) -> None:
        if args.is_settings_selected:
            nav.header = "Settings & Themes"
            nav.content = get_page("themes")
        elif args.selected_item is not None:
            nav.header = args.selected_item.content
            nav.content = get_page(str(args.selected_item.tag))

    nav.selection_changed += on_nav_changed
    win.content = nav
    return win


if __name__ == "__main__":
    application = Application(theme_mode=ThemeMode.LIGHT)
    application.run(create_gallery_window(application))
