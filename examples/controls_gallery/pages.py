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
    make_visual_states_strip,
)
from pyfluentui import Application, ThemeMode
from pyfluentui.binding import Binding, BindingMode, ObservableCollection, ObservableObject, StringFormatConverter
from pyfluentui.controls import (
    AppBarButton,
    AppBarSeparator,
    AutoSuggestBox,
    BreadcrumbBar,
    Button,
    CalendarDatePicker,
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
    ItemsRepeater,
    ListView,
    ListViewSelectionMode,
    MediaPlayer,
    MenuFlyout,
    MenuFlyoutItem,
    MenuFlyoutSeparator,
    MenuFlyoutSubItem,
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
from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core import Control
from pyfluentui.icons import IconRegistry, Symbol
from pyfluentui.layout import (
    Canvas,
    ColumnDefinition,
    DockPanel,
    Grid,
    RelativePanel,
    RowDefinition,
    ScrollViewer,
    SplitView,
    StackPanel,
    Viewbox,
    WrapPanel,
)
from pyfluentui.platforms import detect_capabilities
from pyfluentui.styling import (
    FontFamilyResolver,
    MaterialKind,
    SpacingScale,
    ThemeManager,
    TypographyRamp,
    detect_tk_font_backend,
    resolve_material,
)
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities import CornerRadius, Dock, HorizontalAlignment, Orientation, Size, Thickness, VerticalAlignment


class _HeroIllustration(Control):
    """Crisp geometric vector composition representing Fluent cards, controls, and elevation."""

    def __init__(self, **kwargs: Any) -> None:
        kwargs.setdefault("width", 220.0)
        kwargs.setdefault("height", 136.0)
        kwargs.setdefault("focusable", False)
        kwargs.setdefault("is_tab_stop", False)
        super().__init__(**kwargs)

    def measure_override(self, available_size: Size) -> Size:
        return Size(220.0, 136.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        # Back layered card
        renderer.draw_rounded_rect(
            canvas, 34.0, 8.0, 174.0, 94.0, radius=10.0,
            fill=palette.card_background, outline=palette.card_border, outline_width=1.0,
        )
        renderer.draw_rounded_rect(canvas, 48.0, 22.0, 68.0, 8.0, radius=4.0, fill=palette.accent_light, outline="")
        renderer.draw_rounded_rect(canvas, 48.0, 38.0, 134.0, 6.0, radius=3.0, fill=palette.control_border, outline="")

        # Front foreground card with Fluent accent controls
        if hasattr(renderer, "draw_elevation_shadow"):
            renderer.draw_elevation_shadow(canvas, 8.0, 34.0, 180.0, 92.0, radius=10.0, shadow_color=palette.shadow_subtle, layers=2)
        renderer.draw_rounded_rect(
            canvas, 8.0, 34.0, 180.0, 92.0, radius=10.0,
            fill=palette.surface, outline=palette.card_border, outline_width=1.0,
        )
        renderer.draw_rounded_rect(canvas, 22.0, 48.0, 86.0, 24.0, radius=4.0, fill=palette.accent, outline="")
        renderer.draw_text_aligned(
            canvas, "Fluent UI", 22.0, 48.0, 86.0, 24.0,
            color="#FFFFFF", font=make_tk_font(self.font_family, 11.0, "semibold"),
        )
        # Mock toggle + slider thumb motif
        renderer.draw_rounded_rect(canvas, 122.0, 50.0, 44.0, 20.0, radius=10.0, fill=palette.accent_light, outline="")
        canvas.create_oval(148.0, 53.0, 162.0, 67.0, fill="#FFFFFF", outline="", tags=("fluent",))

        renderer.draw_rounded_rect(canvas, 22.0, 92.0, 144.0, 5.0, radius=2.5, fill=palette.control_border, outline="")
        renderer.draw_rounded_rect(canvas, 22.0, 92.0, 92.0, 5.0, radius=2.5, fill=palette.accent, outline="")
        canvas.create_oval(108.0, 86.0, 122.0, 100.0, fill=palette.surface, outline=palette.accent, width=2.0, tags=("fluent",))


def _page_shell(children: list[Any]) -> ScrollViewer:
    stack = StackPanel(orientation=Orientation.VERTICAL, spacing=16, padding=(28, 20, 28, 32))
    for ch in children:
        stack.add_child(ch)
    return ScrollViewer(content=stack)


def build_home_page(
    navigate_to: Callable[[str], None],
    app: Application,
    favorites: list[str] | None = None,
    recent: list[str] | None = None,
    entry_map: dict[str, GalleryEntry] | None = None,
) -> ScrollViewer:
    palette = ThemeManager.instance().palette

    hero_text = StackPanel(orientation=Orientation.VERTICAL, spacing=10)
    hero_text.add_child(TextBlock(text="PyFluentUI Gallery", font_size=32, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    hero_text.add_child(
        TextBlock(
            text="A WinUI 3-inspired Python desktop UI framework with custom Fluent Canvas rendering, "
            "DependencyProperties, two-pass layout panels, data binding, MVVM, and cross-platform adapters.",
            font_size=14,
            foreground=palette.text_secondary,
            text_wrapping="wrap",
        )
    )
    hero_btns = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=10, line_spacing=8, horizontal_alignment=HorizontalAlignment.LEFT)
    hero_btns.add_child(Button(content="Getting Started", icon=Symbol.SPARKLE, variant="accent", on_click=lambda: navigate_to("getting_started")))
    hero_btns.add_child(Button(content="Explore Buttons", icon=Symbol.ACCEPT, on_click=lambda: navigate_to("buttons")))
    hero_btns.add_child(
        Button(
            content="Switch Theme",
            icon=Symbol.PALETTE,
            variant="outline",
            on_click=lambda: app.set_theme(ThemeMode.DARK if not ThemeManager.instance().current_theme.is_dark else ThemeMode.LIGHT),
        )
    )
    hero_text.add_child(hero_btns)

    hero_grid = Grid(
        column_definitions=[ColumnDefinition("*"), ColumnDefinition("auto")],
        column_spacing=20,
        padding=24,
        background=palette.hero_background,
        border_brush=palette.border_subtle,
        border_thickness=1.0,
        corner_radius=CornerRadius(10.0),
        elevation=1,
    )
    hero_grid.add_child(hero_text, row=0, column=0)
    hero_grid.add_child(_HeroIllustration(vertical_alignment=VerticalAlignment.CENTER), row=0, column=1)

    # Favorites & Recent strip when tracked
    quick_row = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=12, line_spacing=12)
    quick_specs = [
        ("Getting Started", "Install, quick start, and app lifecycle guide.", Symbol.SPARKLE, "getting_started", "Guide"),
        ("Design System", "Light, Dark, HighContrast & Fluent surfaces.", Symbol.PALETTE, "themes", "Themes"),
        ("API & Typography", "Type Ramp, SpacingScale, and resources.", Symbol.DOCUMENT, "resources", "Docs"),
        ("MVVM & Examples", "Two-way binding, converters & ColorPicker.", Symbol.CODE, "advanced", "MVVM"),
    ]
    for title, desc, icon, key, badge in quick_specs:
        quick_row.add_child(
            GalleryTileCard(title=title, subtitle=desc, icon=icon, badge=badge, on_activate=lambda k=key: navigate_to(k))
        )

    children: list[Any] = [
        hero_grid,
        TextBlock(text="Quick Links & Resources", font_size=20, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT),
        quick_row,
    ]

    if entry_map and (favorites or recent):
        fav_tiles = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=12, line_spacing=12)
        seen: set[str] = set()
        for key in (favorites or []):
            if key in entry_map and key != "home" and key not in seen:
                seen.add(key)
                ent = entry_map[key]
                fav_tiles.add_child(
                    GalleryTileCard(title=ent.title, subtitle=ent.description, icon=ent.icon, badge="Pinned", on_activate=lambda k=key: navigate_to(k))
                )
        for key in (recent or []):
            if key in entry_map and key != "home" and key not in seen:
                seen.add(key)
                ent = entry_map[key]
                fav_tiles.add_child(
                    GalleryTileCard(title=ent.title, subtitle=ent.description, icon=ent.icon, badge="Recent", on_activate=lambda k=key: navigate_to(k))
                )
        if fav_tiles.children:
            children.extend([
                TextBlock(text="Favorites & Recent", font_size=20, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT),
                fav_tiles,
            ])

    featured_tiles = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=12, line_spacing=12)
    featured_specs = [
        ("Buttons", "Button, Accent, Subtle, Split, DropDown, Toggle", Symbol.ACCEPT, "buttons"),
        ("Text Controls", "TextBlock, TextBox, PasswordBox, NumberBox, AutoSuggest", Symbol.EDIT, "text"),
        ("Selection Controls", "CheckBox, RadioButton, ToggleSwitch, ComboBox, Rating", Symbol.SLIDERS, "selection"),
        ("Collections", "ListView, GridView, TreeView, ItemsRepeater, DataGrid", Symbol.LIST, "collections"),
        ("Layout Panels", "Grid, StackPanel, SplitView, Wrap, Dock, Relative", Symbol.GRID, "layout"),
        ("Navigation", "NavigationView, TabView, Pivot, BreadcrumbBar", Symbol.LAYERS, "navigation"),
        ("Menus & Dialogs", "CommandBar, ContentDialog, Flyout, MenuFlyout", Symbol.MENU, "menus"),
        ("Date & Time", "CalendarView, CalendarDatePicker, DatePicker, TimePicker", Symbol.CALENDAR, "datetime"),
    ]
    for title, desc, icon, key in featured_specs:
        featured_tiles.add_child(GalleryTileCard(title=title, subtitle=desc, icon=icon, on_activate=lambda k=key: navigate_to(k)))

    caps = detect_capabilities()
    info = InfoBar(
        title=f"Active Platform: {caps.os_name.capitalize()}",
        message=f"High-DPI: {caps.high_dpi} | System Theme Detection: {caps.system_theme_detection} | Native Blur: {caps.native_blur}",
        severity=InfoBarSeverity.INFORMATIONAL,
    )

    children.extend([
        TextBlock(text="All Control Categories", font_size=20, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT),
        featured_tiles,
        info,
    ])
    return _page_shell(children)


def build_getting_started_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Overview", "Getting Started", "Install PyFluentUI and build your first Fluent desktop window in minutes.", "pyfluentui.Application / pyfluentui.Window", on_home, is_favorite, on_toggle_favorite)
    sample = '''from pyfluentui import Application, Window
from pyfluentui.controls import Button, TextBlock, TextBox
from pyfluentui.layout import StackPanel

class MainWindow(Window):
    def __init__(self):
        super().__init__(title="PyFluentUI App", width=800, height=500)
        panel = StackPanel(spacing=12, padding=24)
        panel.add_child(TextBlock(text="Hello Fluent World", font_size=24, font_weight="semibold"))
        name_box = TextBox(placeholder_text="Enter your name")
        panel.add_child(name_box)
        panel.add_child(Button(content="Greet", variant="accent", on_click=lambda: print(name_box.text)))
        self.content = panel

Application().run(MainWindow())'''
    ex = ControlExample(
        "Hello World Example",
        TextBlock(text="Run python3 examples/hello_world/main.py or copy this minimal application template.", font_size=13, text_wrapping="wrap"),
        sample,
    )
    return _page_shell([hdr, ex])


def build_buttons_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Basic Input", "Buttons", "Standard, Accent, Subtle, Outline, Icon, Repeat, Toggle, Hyperlink, and Split buttons.", "pyfluentui.controls.Button", on_home, is_favorite, on_toggle_favorite)

    b_default = Button(content="Standard Button", horizontal_alignment=HorizontalAlignment.LEFT)

    def _btn_code(btn: Button) -> str:
        cr = int(getattr(btn.corner_radius, "top_left", 4))
        parts = [f'content={btn.content!r}', f'variant={btn.variant!r}']
        if btn.accent:
            parts.append("accent=True")
        if cr != 4:
            parts.append(f"corner_radius={cr}")
        if int(btn.font_size) != 14:
            parts.append(f"font_size={int(btn.font_size)}")
        if not btn.is_enabled:
            parts.append("is_enabled=False")
        return f'btn = Button({", ".join(parts)})\nbtn.click += lambda: print("Clicked!")'

    ex1 = ControlExample(
        "A simple Button with interactive Property Explorer",
        b_default,
        property_specs=[
            PropertySpec("content", "Content", "text"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
            PropertySpec("accent", "Accent", "bool"),
            PropertySpec("variant", "Variant", "choice", ["default", "accent", "subtle", "outline"]),
            PropertySpec("corner_radius", "CornerRadius", "slider", min_val=0, max_val=20, step=2),
            PropertySpec("font_size", "FontSize", "number", min_val=10, max_val=24, step=1),
            PropertySpec("foreground", "Foreground Color", "color"),
        ],
        target=b_default,
        code_builder=_btn_code,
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
    btn_states = ControlExample(
        "Button Visual States Matrix",
        make_visual_states_strip(lambda _st: Button(content="Fluent Button")),
        "# Normal, PointerOver, Pressed, Focused, and Disabled states side-by-side",
        description="Inspect exact Fluent button geometry, corner radius, borders, elevation, and focus strokes per state.",
    )
    return _page_shell([hdr, ex1, ex2, btn_states, ex3, ex4])


def build_text_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Text", "Text Controls", "Typography display, single/multi-line input, validation states, masked passwords, and autocomplete.", "pyfluentui.controls.TextBox", on_home, is_favorite, on_toggle_favorite)

    tb = TextBox(header="Display Name", placeholder_text="Type your name...", description="Updates live below", width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    live_lbl = TextBlock(text="Live text: ''", font_size=13, horizontal_alignment=HorizontalAlignment.LEFT)
    tb.text_changed += lambda _s, e: setattr(live_lbl, "text", f"Live text: {e.new_text!r}")
    tb_stack = StackPanel(spacing=8, children=[tb, live_lbl])
    ex1 = ControlExample(
        "Interactive TextBox with Validation States",
        tb_stack,
        'tb = TextBox(header="Display Name", placeholder_text="Type...", validation_state="normal")\ntb.text_changed += lambda s, e: print(e.new_text)',
        property_specs=[
            PropertySpec("placeholder_text", "PlaceholderText", "text"),
            PropertySpec("validation_state", "ValidationState", "choice", ["normal", "error", "warning", "valid"]),
            PropertySpec("error_message", "ValidationMessage", "text"),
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
    tb_states = ControlExample(
        "TextBox Visual States Matrix",
        make_visual_states_strip(lambda _st: TextBox(placeholder_text="Input text", width=124)),
        "# Normal, PointerOver, Pressed, Focused (2px bottom accent stroke), and Disabled states",
        description="Compare baseline placeholder alignment, bottom focus indicator, and disabled contrast across states.",
    )
    return _page_shell([hdr, ex1, tb_states, ex2, ex3])


def build_selection_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Basic Input", "Selection Controls", "CheckBox, RadioButton, ToggleSwitch, ComboBox, RatingControl, and SelectorBar.", "pyfluentui.controls.CheckBox", on_home, is_favorite, on_toggle_favorite)

    chk = CheckBox(content="Accept License Agreement", is_three_state=True, horizontal_alignment=HorizontalAlignment.LEFT)
    chk_status = TextBlock(text="State: False", font_size=12, foreground=ThemeManager.instance().palette.text_secondary, horizontal_alignment=HorizontalAlignment.LEFT)
    chk.checked += lambda: setattr(chk_status, "text", "State: True (Checked)")
    chk.unchecked += lambda: setattr(chk_status, "text", "State: False (Unchecked)")
    chk.indeterminate += lambda: setattr(chk_status, "text", "State: None (Indeterminate)")
    chk_variants = WrapPanel(
        item_spacing=16,
        line_spacing=8,
        children=[
            CheckBox(content="Unchecked", is_checked=False),
            CheckBox(content="Checked", is_checked=True),
            CheckBox(content="Indeterminate", is_checked=None, is_three_state=True),
            CheckBox(content="Longer descriptive label option", is_checked=True),
        ],
    )
    ex1 = ControlExample(
        "Three-State CheckBox & Variants",
        StackPanel(spacing=10, children=[chk, chk_status, chk_variants]),
        'CheckBox(content="Unchecked", is_checked=False)\nCheckBox(content="Checked", is_checked=True)\nCheckBox(content="Indeterminate", is_checked=None, is_three_state=True)',
        property_specs=[
            PropertySpec("content", "Content", "text"),
            PropertySpec("is_three_state", "IsThreeState", "bool"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
            PropertySpec("font_size", "FontSize", "number", min_val=10, max_val=24, step=1),
        ],
        target=chk,
    )

    rb_out = TextBlock(text="Theme: Fluent Light | Density: Comfortable", font_size=12, foreground=ThemeManager.instance().palette.text_secondary, horizontal_alignment=HorizontalAlignment.LEFT)
    r1 = RadioButton(content="Fluent Light", group_name="rg_demo", is_checked=True, horizontal_alignment=HorizontalAlignment.LEFT)
    r2 = RadioButton(content="Fluent Dark", group_name="rg_demo", horizontal_alignment=HorizontalAlignment.LEFT)
    r3 = RadioButton(content="Follow System", group_name="rg_demo", horizontal_alignment=HorizontalAlignment.LEFT)
    d1 = RadioButton(content="Compact", group_name="rg_density", horizontal_alignment=HorizontalAlignment.LEFT)
    d2 = RadioButton(content="Comfortable", group_name="rg_density", is_checked=True, horizontal_alignment=HorizontalAlignment.LEFT)
    d3 = RadioButton(content="Touch (Disabled)", group_name="rg_density", is_enabled=False, horizontal_alignment=HorizontalAlignment.LEFT)

    def _sync_rb_status() -> None:
        t = next((r.content for r in (r1, r2, r3) if r.is_checked), "None")
        d = next((r.content for r in (d1, d2, d3) if r.is_checked), "None")
        rb_out.text = f"Theme: {t} | Density: {d}"

    for r in (r1, r2, r3, d1, d2, d3):
        r.checked += lambda _s=None, _e=None: _sync_rb_status()

    ex2 = ControlExample(
        "RadioButton Independent Groups",
        StackPanel(
            spacing=10,
            children=[
                WrapPanel(
                    item_spacing=28,
                    line_spacing=12,
                    children=[
                        StackPanel(spacing=6, children=[TextBlock(text="Group A (Theme)", font_size=12, font_weight="semibold"), r1, r2, r3]),
                        StackPanel(spacing=6, children=[TextBlock(text="Group B (Density)", font_size=12, font_weight="semibold"), d1, d2, d3]),
                    ],
                ),
                rb_out,
            ],
        ),
        'RadioButton(content="Fluent Light", group_name="theme", is_checked=True)\nRadioButton(content="Comfortable", group_name="density", is_checked=True)',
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

    channels = [
        {"name": "Stable Release", "tag": "v1.0"},
        {"name": "Insider Beta", "tag": "beta"},
        {"name": "Canary Dev", "tag": "dev"},
    ]
    cmb = ComboBox(header="Preferred Channel (display_member_path='name')", items_source=channels, display_member_path="name", selected_index=0, width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    rat = RatingControl(value=4, max_rating=5, caption="4.0 / 5", horizontal_alignment=HorizontalAlignment.LEFT)
    sel_bar = SelectorBar(items=[SelectorBarItem("All"), SelectorBarItem("Images"), SelectorBarItem("Docs")], horizontal_alignment=HorizontalAlignment.LEFT)
    ex4 = ControlExample(
        "ComboBox, RatingControl & SelectorBar",
        StackPanel(spacing=14, children=[cmb, rat, sel_bar]),
        'ComboBox(items_source=channels, display_member_path="name", selected_index=0)\nRatingControl(value=4, max_rating=5)\nSelectorBar(items=[SelectorBarItem("All")])',
    )
    sel_states = ControlExample(
        "Selection Visual States (CheckBox, RadioButton & ToggleSwitch)",
        StackPanel(
            spacing=12,
            children=[
                make_visual_states_strip(lambda _st: CheckBox(content="Checked", is_checked=True)),
                make_visual_states_strip(lambda _st: CheckBox(content="Unchecked", is_checked=False)),
                make_visual_states_strip(lambda st: RadioButton(content="Selected", group_name=f"rb_sel_{st.value}", is_checked=True)),
                make_visual_states_strip(lambda st: RadioButton(content="Unselected", group_name=f"rb_unsel_{st.value}", is_checked=False)),
                make_visual_states_strip(lambda _st: ToggleSwitch(on_content="On", off_content="Off", is_on=True)),
            ],
        ),
        "# Normal, PointerOver, Pressed, Focused, and Disabled states across CheckBox, RadioButton, and ToggleSwitch",
    )
    return _page_shell([hdr, ex1, ex2, ex3, ex4, sel_states])


def build_range_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Basic Input", "Range & Basic Controls", "Slider with tick placements, ProgressBar with Error/Paused states, ProgressRing, and ScrollBar.", "pyfluentui.controls.Slider", on_home, is_favorite, on_toggle_favorite)

    sl = Slider(header="Master Volume", minimum=0, maximum=100, value=65, tick_frequency=25, tick_placement="bottom_right", width=300, horizontal_alignment=HorizontalAlignment.LEFT)
    pb = ProgressBar(value=65, show_progress_text=True, width=300, horizontal_alignment=HorizontalAlignment.LEFT)
    sl.value_changed += lambda _s, e: setattr(pb, "value", e.new_value)
    pr = ProgressRing(is_active=True, is_indeterminate=False, value=65, width=40, height=40, horizontal_alignment=HorizontalAlignment.LEFT)
    sl.value_changed += lambda _s, e: setattr(pr, "value", e.new_value)

    ex1 = ControlExample(
        "Synchronized Slider, ProgressBar & ProgressRing",
        StackPanel(spacing=12, children=[sl, pb, pr]),
        'slider = Slider(minimum=0, maximum=100, value=65, tick_placement="bottom_right")\nbar = ProgressBar(value=65, show_progress_text=True)\nslider.value_changed += lambda s, e: setattr(bar, "value", e.new_value)',
        property_specs=[
            PropertySpec("value", "Value", "slider", min_val=0, max_val=100, step=5),
            PropertySpec("tick_placement", "TickPlacement", "choice", ["bottom_right", "top_left", "outside", "inline", "none"]),
            PropertySpec("is_snap_to_tick_enabled", "SnapToTick", "bool"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
        ],
        target=sl,
    )

    pb_ind = ProgressBar(value=72, is_indeterminate=True, width=280, horizontal_alignment=HorizontalAlignment.LEFT)
    pr_24 = ProgressRing(is_active=True, is_indeterminate=True, width=24, height=24, vertical_alignment=VerticalAlignment.CENTER)
    pr_32 = ProgressRing(is_active=True, is_indeterminate=True, width=32, height=32, vertical_alignment=VerticalAlignment.CENTER)
    pr_48 = ProgressRing(is_active=True, is_indeterminate=True, width=48, height=48, vertical_alignment=VerticalAlignment.CENTER)
    pr_dis = ProgressRing(is_active=True, is_indeterminate=True, is_enabled=False, width=32, height=32, vertical_alignment=VerticalAlignment.CENTER)
    pr_toggle = ToggleSwitch(on_content="Active", off_content="Inactive", is_on=True, horizontal_alignment=HorizontalAlignment.LEFT)

    def _toggle_rings() -> None:
        for ring in (pr_24, pr_32, pr_48, pr_dis):
            ring.is_active = pr_toggle.is_on

    pr_toggle.toggled += lambda _s=None, _e=None: _toggle_rings()
    rings_row = WrapPanel(
        item_spacing=18,
        line_spacing=10,
        children=[pr_24, pr_32, pr_48, pr_dis, pr_toggle],
    )
    ex2 = ControlExample(
        "Indeterminate ProgressBar & Animated ProgressRing Sizes",
        StackPanel(spacing=12, children=[pb_ind, rings_row]),
        'ProgressBar(is_indeterminate=True)\nProgressRing(is_active=True, is_indeterminate=True, width=32, height=32)\nProgressRing(is_active=True, is_indeterminate=True, width=48, height=48)',
        property_specs=[
            PropertySpec("is_indeterminate", "IsIndeterminate", "bool"),
            PropertySpec("show_error", "ShowError", "bool"),
            PropertySpec("show_paused", "ShowPaused", "bool"),
        ],
        target=pb_ind,
    )

    misc = StackPanel(spacing=12, children=[ScrollBar(orientation="horizontal", value=35, width=280, horizontal_alignment=HorizontalAlignment.LEFT), Separator(width=280, horizontal_alignment=HorizontalAlignment.LEFT), Image(width=72, height=72, horizontal_alignment=HorizontalAlignment.LEFT)])
    ex3 = ControlExample("ScrollBar, Separator & Image", misc, 'ScrollBar(orientation="horizontal")\nSeparator()\nImage(width=72, height=72)')
    return _page_shell([hdr, ex1, ex2, ex3])


def build_collections_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Collections", "Collections & DataGrid", "ListView, ItemsRepeater, GridView tiles, TreeView hierarchy, and sortable DataGrid.", "pyfluentui.controls.ListView", on_home, is_favorite, on_toggle_favorite)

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

    rep_items = ObservableCollection(["Fluent Typography", "Acrylic Fallback Surfaces", "Two-Way Binding"])
    rep = ItemsRepeater(items_source=rep_items, orientation=Orientation.VERTICAL, spacing=6.0, width=340, horizontal_alignment=HorizontalAlignment.LEFT)
    rep_btns = WrapPanel(
        item_spacing=8,
        line_spacing=8,
        children=[
            Button(content="Append Row", icon=Symbol.ADD, on_click=lambda: rep_items.append(f"Repeated Element #{len(rep_items)+1}")),
            Button(content="Remove Last", icon=Symbol.REMOVE, variant="outline", on_click=lambda: rep_items.pop() if len(rep_items) > 1 else None),
        ],
    )
    ex_rep = ControlExample(
        "ItemsRepeater bound to ObservableCollection",
        StackPanel(spacing=10, children=[rep, rep_btns]),
        'items = ObservableCollection(["Alpha", "Beta"])\nItemsRepeater(items_source=items, spacing=6)',
    )

    gv = GridView(items=["Card A", "Card B", "Card C", "Card D", "Card E", "Card F"], width=420, height=200, horizontal_alignment=HorizontalAlignment.LEFT)
    ex2 = ControlExample("GridView Tile Collection", gv, 'GridView(items=["Card A", "Card B", "Card C"])')

    tv = TreeView(
        root_nodes=[
            TreeViewNode("src/pyfluentui", is_expanded=True, children=[TreeViewNode("core"), TreeViewNode("controls"), TreeViewNode("layout"), TreeViewNode("platforms")]),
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
            {"name": "SplitView", "cat": "Layout", "status": "Verified"},
        ],
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    ex4 = ControlExample("Sortable DataGrid (click headers to sort)", dg, 'DataGrid(columns=[DataGridColumn("Control", "name", 150)], items_source=[...])')
    return _page_shell([hdr, ex1, ex_rep, ex2, ex3, ex4])


def build_layout_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Layout", "Layout Containers", "WinUI two-pass Measure/Arrange panels including SplitView, Grid, WrapPanel, DockPanel, RelativePanel, and Viewbox.", "pyfluentui.layout.Grid", on_home, is_favorite, on_toggle_favorite)

    sv_pane = StackPanel(padding=12, spacing=8, children=[
        TextBlock(text="Navigation Pane", font_size=13, font_weight="semibold"),
        TextBlock(text="Home", font_size=12),
        TextBlock(text="Documents", font_size=12),
        TextBlock(text="Settings", font_size=12),
    ])
    sv_body = StackPanel(padding=16, spacing=6, children=[
        TextBlock(text="SplitView Content Area", font_size=15, font_weight="semibold"),
        TextBlock(text="Toggle IsPaneOpen or switch DisplayMode in Properties.", font_size=12, text_wrapping="wrap"),
    ])
    palette = ThemeManager.instance().palette
    sv = SplitView(pane=sv_pane, content=sv_body, display_mode="compact_inline", open_pane_length=180, compact_pane_length=48, is_pane_open=True, width=440, height=140, horizontal_alignment=HorizontalAlignment.LEFT, background=palette.surface, border_brush=palette.control_border, border_thickness=1.0, corner_radius=6.0)
    ex_sv = ControlExample(
        "SplitView (Inline / Compact / Overlay Pane)",
        sv,
        'SplitView(pane=nav_pane, content=main_body, display_mode="compact_inline", is_pane_open=True)',
        property_specs=[
            PropertySpec("is_pane_open", "IsPaneOpen", "bool"),
            PropertySpec("display_mode", "DisplayMode", "choice", ["inline", "compact_inline", "overlay", "compact_overlay"]),
            PropertySpec("pane_placement", "PanePlacement", "choice", ["left", "right"]),
        ],
        target=sv,
    )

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
    return _page_shell([hdr, ex_sv, ex1, ex2, ex3, ex4])


def build_navigation_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Navigation", "Navigation & Tabs", "BreadcrumbBar, TabView with add/close tabs, Pivot, and NavigationView modes.", "pyfluentui.controls.TabView", on_home, is_favorite, on_toggle_favorite)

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


def build_menus_dialogs_page(win: Any, on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    palette = ThemeManager.instance().palette
    hdr = make_page_header("Dialogs & Flyouts", "Menus, Dialogs & Overlays", "CommandBar, cascading MenuFlyout, light-dismiss Flyout, modal ContentDialog, Expander, and ToolTip.", "pyfluentui.controls.ContentDialog", on_home, is_favorite, on_toggle_favorite)

    # 1. CommandBar with interactive status panel
    cbar_status = TextBlock(text="Click any CommandBar action...", font_size=12, foreground=palette.text_secondary, text_wrapping="wrap")
    delete_cmd = AppBarButton(icon=Symbol.DELETE, label="Delete", is_enabled=False, on_click=lambda: setattr(cbar_status, "text", "Invoked: Delete"))
    cbar = CommandBar(
        primary_commands=[
            AppBarButton(icon=Symbol.ADD, label="New", on_click=lambda: setattr(cbar_status, "text", "Invoked: New Document")),
            AppBarButton(icon=Symbol.EDIT, label="Edit", on_click=lambda: setattr(cbar_status, "text", "Invoked: Edit Selection")),
            AppBarButton(icon=Symbol.SHARE, label="Share", on_click=lambda: setattr(cbar_status, "text", "Invoked: Share Link")),
            AppBarSeparator(),
            AppBarButton(icon=Symbol.SAVE, label="Save", on_click=lambda: setattr(cbar_status, "text", "Invoked: Save Changes")),
            delete_cmd,
        ],
        secondary_commands=[
            AppBarButton(icon=Symbol.SETTINGS, label="Preferences", on_click=lambda: setattr(cbar_status, "text", "Overflow: Preferences")),
            AppBarButton(icon=Symbol.INFO, label="About", on_click=lambda: setattr(cbar_status, "text", "Overflow: About")),
        ],
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    del_toggle = CheckBox(content="Enable Delete button", is_checked=False)
    del_toggle.checked += lambda: setattr(delete_cmd, "is_enabled", True)
    del_toggle.unchecked += lambda: setattr(delete_cmd, "is_enabled", False)
    cbar_opts = StackPanel(padding=(14, 12), spacing=8, children=[
        TextBlock(text="CommandBar Options", font_size=13, font_weight="semibold"),
        del_toggle,
        cbar_status,
    ])
    ex1 = ControlExample(
        "CommandBar with Primary, Secondary & Disabled Commands",
        cbar,
        'cbar = CommandBar(primary_commands=[AppBarButton(icon=Symbol.ADD, label="New")], secondary_commands=[AppBarButton(icon=Symbol.SETTINGS, label="Preferences")])',
        description="Compact toolbar grouping primary icon commands and overflow secondary commands.",
        options_panel=cbar_opts,
    )

    # 2. MenuFlyout with icons, shortcuts, toggle, disabled item, and cascading MenuFlyoutSubItem
    menu_status = TextBlock(text="Last menu command: None", font_size=12, foreground=palette.text_secondary, text_wrapping="wrap")
    menu = MenuFlyout([
        MenuFlyoutItem("Cut", icon=Symbol.EDIT, shortcut_text="Ctrl+X", on_click=lambda: setattr(menu_status, "text", "Last menu command: Cut")),
        MenuFlyoutItem("Copy", icon=Symbol.COPY, shortcut_text="Ctrl+C", on_click=lambda: setattr(menu_status, "text", "Last menu command: Copy")),
        MenuFlyoutItem("Paste (Disabled)", icon=Symbol.PASTE, shortcut_text="Ctrl+V", is_enabled=False),
        MenuFlyoutSeparator(),
        MenuFlyoutSubItem(
            "Export As",
            icon=Symbol.DOWNLOAD,
            items=[
                MenuFlyoutItem("Export PNG", on_click=lambda: setattr(menu_status, "text", "Submenu: Export PNG")),
                MenuFlyoutItem("Export PDF", on_click=lambda: setattr(menu_status, "text", "Submenu: Export PDF")),
                MenuFlyoutItem("Export XAML", on_click=lambda: setattr(menu_status, "text", "Submenu: Export XAML")),
            ],
        ),
        ToggleMenuFlyoutItem("Word Wrap", is_checked=True, on_click=lambda: setattr(menu_status, "text", "Toggled: Word Wrap")),
    ])
    m_btn = Button(content="Open MenuFlyout", icon=Symbol.MENU, horizontal_alignment=HorizontalAlignment.LEFT)
    m_btn.click += lambda: menu.show_at(m_btn)
    menu_opts = StackPanel(padding=(14, 12), spacing=8, children=[
        TextBlock(text="Menu Status", font_size=13, font_weight="semibold"),
        menu_status,
        TextBlock(text="Hover or click 'Export As' inside the menu to open a cascading submenu.", font_size=12, foreground=palette.text_secondary, text_wrapping="wrap"),
    ])
    ex2 = ControlExample(
        "MenuFlyout & Cascading Submenu",
        m_btn,
        'menu = MenuFlyout([\n  MenuFlyoutItem("Copy", shortcut_text="Ctrl+C"),\n  MenuFlyoutSubItem("Export As", items=[MenuFlyoutItem("PNG")]),\n])',
        options_panel=menu_opts,
    )

    # 3. Flyout with placement selector
    fly_body = StackPanel(padding=14, spacing=8, children=[
        TextBlock(text="Light-Dismiss Flyout", font_size=14, font_weight="semibold"),
        TextBlock(text="Click outside or press Escape to dismiss.", font_size=12, foreground=palette.text_secondary),
    ])
    fly = Flyout(content=fly_body, placement="bottom")
    fly_btn = Button(content="Open Flyout", icon=Symbol.INFO, horizontal_alignment=HorizontalAlignment.LEFT)
    fly_btn.click += lambda: fly.show_at(fly_btn)
    ex3 = ControlExample(
        "Flyout with Placement",
        fly_btn,
        'flyout = Flyout(content=panel, placement="bottom")\nflyout.show_at(button)',
        property_specs=[PropertySpec("placement", "Placement", "choice", ["bottom", "top", "left", "right"])],
        target=fly,
    )

    # 4. Modal ContentDialog with live result readout
    dlg_result_lbl = TextBlock(text="Dialog result: (not opened yet)", font_size=12, foreground=palette.text_secondary, text_wrapping="wrap")
    include_secondary = CheckBox(content="Include Secondary Button", is_checked=True)

    def _open_dialog() -> None:
        dlg = ContentDialog(
            title="Save changes before closing?",
            content="Your unsaved edits will be lost if you close without saving.",
            primary_button_text="Save",
            secondary_button_text="Don't Save" if include_secondary.is_checked else "",
            close_button_text="Cancel",
        )
        res = dlg.show(win)
        setattr(dlg_result_lbl, "text", f"Dialog result: {res.value}")

    dlg_btn = Button(content="Show ContentDialog", icon=Symbol.SAVE, variant="accent", horizontal_alignment=HorizontalAlignment.LEFT, on_click=_open_dialog)
    dlg_opts = StackPanel(padding=(14, 12), spacing=8, children=[
        TextBlock(text="Dialog Options", font_size=13, font_weight="semibold"),
        include_secondary,
        dlg_result_lbl,
    ])
    ex4 = ControlExample(
        "ContentDialog (Primary / Secondary / Close)",
        dlg_btn,
        'res = ContentDialog(title="Save?", content="Save changes?", primary_button_text="Save", secondary_button_text="Don\'t Save", close_button_text="Cancel").show(window)',
        options_panel=dlg_opts,
    )

    # 5. Expander with PropertyExplorer
    exp = Expander(
        header="Collapsible Fluent Expander",
        content=StackPanel(padding=10, spacing=6, children=[
            TextBlock(text="Expander hosts collapsible structured content without cluttering the page.", font_size=13, text_wrapping="wrap"),
            Button(content="Nested Action", variant="subtle", horizontal_alignment=HorizontalAlignment.LEFT),
        ]),
        is_expanded=True,
        width=420,
        horizontal_alignment=HorizontalAlignment.LEFT,
    )
    ex5 = ControlExample(
        "Expander",
        exp,
        'Expander(header="Details", content=content_panel, is_expanded=True)',
        property_specs=[
            PropertySpec("is_expanded", "IsExpanded", "bool"),
            PropertySpec("header", "Header", "text"),
        ],
        target=exp,
    )

    # 6. ToolTip showcase
    tip_b1 = Button(content="Hover: Standard Tip", horizontal_alignment=HorizontalAlignment.LEFT)
    tip_b2 = Button(content="Hover: Save Shortcut", icon=Symbol.SAVE, variant="accent", horizontal_alignment=HorizontalAlignment.LEFT)
    tip_b3 = Button(content="", icon=Symbol.INFO, variant="subtle", horizontal_alignment=HorizontalAlignment.LEFT)
    ToolTipService.set_tool_tip(tip_b1, ToolTip("Displays contextual help on hover"))
    ToolTipService.set_tool_tip(tip_b2, ToolTip("Save document (Ctrl+S)"))
    ToolTipService.set_tool_tip(tip_b3, ToolTip("More information about this control"))
    ex6 = ControlExample(
        "ToolTipService Hover Callouts",
        WrapPanel(item_spacing=12, line_spacing=10, children=[tip_b1, tip_b2, tip_b3]),
        'ToolTipService.set_tool_tip(button, ToolTip("Save document (Ctrl+S)"))',
        description="Hover any control for a short delay to inspect its Fluent ToolTip overlay.",
    )

    return _page_shell([hdr, ex1, ex2, ex3, ex4, ex5, ex6])


def build_status_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Status", "Status & Notifications", "InfoBar severity banners, TeachingTip callouts, and Progress indicators.", "pyfluentui.controls.InfoBar", on_home, is_favorite, on_toggle_favorite)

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


def build_datetime_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Date & Time", "Date & Time Pickers", "CalendarView month grid, CalendarDatePicker, DatePicker, and TimePicker.", "pyfluentui.controls.CalendarDatePicker", on_home, is_favorite, on_toggle_favorite)

    cdp = CalendarDatePicker(header="Departure Date", placeholder_text="Pick a date", date=datetime.date.today(), horizontal_alignment=HorizontalAlignment.LEFT)
    dp = DatePicker(header="Due Date", date=datetime.date.today(), horizontal_alignment=HorizontalAlignment.LEFT)
    tp = TimePicker(header="Alarm Time", time=datetime.time(9, 30), horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample(
        "CalendarDatePicker, DatePicker & TimePicker",
        StackPanel(spacing=14, children=[cdp, dp, tp]),
        'CalendarDatePicker(header="Departure", placeholder_text="Pick a date")\nDatePicker(header="Due Date")\nTimePicker(header="Alarm Time")',
        property_specs=[
            PropertySpec("placeholder_text", "PlaceholderText", "text"),
            PropertySpec("is_enabled", "IsEnabled", "bool"),
        ],
        target=cdp,
    )

    cal = CalendarView(horizontal_alignment=HorizontalAlignment.LEFT)
    ex2 = ControlExample("Inline CalendarView", cal, "CalendarView()")
    return _page_shell([hdr, ex1, ex2])


def build_media_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Media", "Media & WebView", "Fluent MediaPlayer transport controls and WebView host with optional WebView2/pywebview.", "pyfluentui.controls.MediaPlayer", on_home, is_favorite, on_toggle_favorite)

    mp = MediaPlayer(source="fluent_demo_clip.mp4", duration=120.0, position=42.0, width=460, height=220, horizontal_alignment=HorizontalAlignment.LEFT)
    wv = WebView(source="https://learn.microsoft.com/windows/apps/winui/winui3/", width=460, height=200, horizontal_alignment=HorizontalAlignment.LEFT)
    ex1 = ControlExample("MediaPlayer & WebView", StackPanel(spacing=16, children=[mp, wv]), 'MediaPlayer(source="clip.mp4")\nWebView(source="https://...")')
    return _page_shell([hdr, ex1])


def build_icons_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Design", "Vector Icon System", "Crisp 24x24 geometric vector icons rendered natively across Windows, Linux, and macOS.", "pyfluentui.icons.Symbol", on_home, is_favorite, on_toggle_favorite)
    grid = WrapPanel(item_spacing=10, line_spacing=10)
    for name in IconRegistry.instance().available_names():
        card = ThemedCard(width=118, height=82, padding=8, spacing=6)
        card.add_child(SymbolIcon(symbol=name, width=22, height=22, horizontal_alignment=HorizontalAlignment.CENTER))
        card.add_child(TextBlock(text=name, font_size=12, text_alignment="center"))
        grid.add_child(card)
    return _page_shell([hdr, grid])


def build_themes_page(app: Application, on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Styles & Themes", "Themes & Fluent Materials", "Live Light, Dark, HighContrast, and System theme switching plus semantic materials.", "pyfluentui.styling.ThemeManager", on_home, is_favorite, on_toggle_favorite)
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
            width=218, height=88, padding=14, spacing=4,
            background=mat.fill, border_brush=mat.border, border_thickness=1.0, corner_radius=8.0, elevation=mat.elevation_depth,
        )
        mcard.add_child(TextBlock(text=f"{kind.value.capitalize()} Material", font_size=13, font_weight="semibold"))
        mcard.add_child(TextBlock(text=mat.fill.upper(), font_family="Consolas", font_size=12, foreground=palette.text_secondary))
        fallback_note = "Cross-platform tinted fallback" if mat.is_simulated else "Opaque Fluent surface"
        mcard.add_child(TextBlock(text=fallback_note, font_size=12, foreground=palette.text_secondary))
        mats_row.add_child(mcard)

    swatches = WrapPanel(item_spacing=10, line_spacing=10)
    for name, color in palette.to_resource_dict().items():
        if isinstance(color, str) and color.startswith("#"):
            tile = ThemedCard(width=172, padding=10, spacing=5)
            swatch_box = Canvas(
                height=26,
                background=color,
                border_brush=palette.border,
                border_thickness=1.0,
                corner_radius=4.0,
            )
            tile.add_child(swatch_box)
            tile.add_child(TextBlock(text=name, font_size=12, font_weight="semibold"))
            tile.add_child(TextBlock(text=color.upper(), font_family="Consolas", font_size=12, foreground=palette.text_secondary))
            swatches.add_child(tile)

    return _page_shell([
        hdr,
        mode_row,
        TextBlock(text="Fluent Materials", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT),
        mats_row,
        TextBlock(text="Semantic Color Tokens", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT),
        swatches,
    ])


def build_resources_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Styles & Themes", "Typography, Spacing & Resources", "WinUI 3 Type Ramp, 4px base SpacingScale, and ResourceDictionary lookup.", "pyfluentui.styling.TypographyRamp", on_home, is_favorite, on_toggle_favorite)
    palette = ThemeManager.instance().palette

    typo_card = ThemedCard(padding=18, spacing=10)
    typo_card.add_child(TextBlock(text="Typography Ramp", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    for name, tok in TypographyRamp.ALL.items():
        typo_card.add_child(TextBlock(text=f"{name} ({int(tok.font_size)}px, {tok.font_weight})", font_size=tok.font_size, font_weight=tok.font_weight, horizontal_alignment=HorizontalAlignment.LEFT))

    space_card = ThemedCard(padding=18, spacing=8)
    space_card.add_child(TextBlock(text="Spacing Scale (4px..64px)", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    for sp in [4, 8, 12, 16, 20, 24, 32, 40, 48, 64]:
        row = StackPanel(orientation=Orientation.HORIZONTAL, spacing=12)
        row.add_child(TextBlock(text=f"{sp:2d}px", font_family="Consolas", font_size=12, width=48))
        row.add_child(Canvas(width=sp * 4.0, height=14, background=palette.accent, corner_radius=3.0))
        space_card.add_child(row)

    ui_fam = FontFamilyResolver.resolve(None)
    mono_fam = FontFamilyResolver.resolve("Consolas")
    font_backend = detect_tk_font_backend()
    diag_card = ThemedCard(padding=18, spacing=8)
    diag_card.add_child(TextBlock(text="Font Resolution & Weights Diagnostics", font_size=18, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    diag_card.add_child(TextBlock(text=f"Font Backend: {font_backend} | UI Family: {ui_fam} | Mono Family: {mono_fam}", font_family="Consolas", font_size=12, foreground=palette.text_secondary))
    for label, weight in [("Regular", "normal"), ("Medium", "medium"), ("SemiBold", "semibold"), ("Bold", "bold")]:
        diag_card.add_child(
            TextBlock(text=f"{label} ({ui_fam} 14px, weight={weight}) — Smooth Fluent text check", font_size=14, font_weight=weight, horizontal_alignment=HorizontalAlignment.LEFT)
        )

    return _page_shell([hdr, diag_card, typo_card, space_card])


def build_advanced_page(on_home: Callable[[], None], is_favorite: bool = False, on_toggle_favorite: Callable[[bool], None] | None = None) -> ScrollViewer:
    hdr = make_page_header("Advanced", "Advanced Controls & MVVM", "ColorPicker, DataGrid, and live Two-Way MVVM Data Binding.", "pyfluentui.binding.Binding", on_home, is_favorite, on_toggle_favorite)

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
            InfoBar(title="No results found", message=f"No controls matched {query!r}. Try 'Button', 'SplitView', 'Theme', or 'CalendarDatePicker'.", severity=InfoBarSeverity.WARNING, is_closable=False),
        ])
    tiles = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=12, line_spacing=12)
    for entry in entries:
        tiles.add_child(GalleryTileCard(title=entry.title, subtitle=entry.description, icon=entry.icon, on_activate=lambda k=entry.key: navigate_to(k)))
    return _page_shell([hdr, tiles])
