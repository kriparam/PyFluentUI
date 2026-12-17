"""PyFluentUI Controls Gallery — Flagship WinUI 3 Gallery-Inspired Application."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = str(Path(__file__).resolve().parents[2])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from examples.controls_gallery.catalog import GalleryEntry
from examples.controls_gallery.pages import (
    build_advanced_page,
    build_buttons_page,
    build_collections_page,
    build_datetime_page,
    build_getting_started_page,
    build_home_page,
    build_icons_page,
    build_layout_page,
    build_media_page,
    build_menus_dialogs_page,
    build_navigation_page,
    build_range_page,
    build_resources_page,
    build_search_results_page,
    build_selection_page,
    build_status_page,
    build_text_page,
    build_themes_page,
)
from pyfluentui import Application, ThemeMode, Window
from pyfluentui.controls import (
    Button,
    NavigationView,
    NavigationViewItem,
    NavigationViewItemHeader,
    TextBox,
)
from pyfluentui.icons import Symbol
from pyfluentui.layout import StackPanel
from pyfluentui.styling import ThemeManager
from pyfluentui.utilities import Orientation


def create_gallery_window(app: Application) -> Window:
    """Build and wire the WinUI 3 Gallery-inspired PyFluentUI Controls Gallery Window."""
    win = Window(title="PyFluentUI Gallery", width=1240, height=820, min_width=640, min_height=480)
    pages_cache: dict[str, Any] = {}
    nav_by_key: dict[str, NavigationViewItem] = {}

    def go_home() -> None:
        navigate_to("home")

    entries = [
        GalleryEntry("home", "Home", "Overview", "Landing page, featured controls, and quick actions.", Symbol.HOME, lambda: build_home_page(navigate_to, app), ["welcome", "start"], featured=True),
        GalleryEntry("getting_started", "Getting Started", "Overview", "Installation, quick start, and architecture.", Symbol.SPARKLE, lambda: build_getting_started_page(go_home), ["install", "setup", "tutorial"]),
        GalleryEntry("buttons", "Buttons", "Basic Input", "Button, Accent, Subtle, Outline, Repeat, Toggle, Hyperlink, Split.", Symbol.ACCEPT, lambda: build_buttons_page(go_home), ["button", "click", "split", "dropdown", "toggle", "repeat"], featured=True),
        GalleryEntry("text", "Text Controls", "Text", "TextBlock, TextBox, PasswordBox, NumberBox, AutoSuggestBox, RichEditBox.", Symbol.EDIT, lambda: build_text_page(go_home), ["text", "input", "password", "number", "search", "rich"], featured=True),
        GalleryEntry("selection", "Selection Controls", "Basic Input", "CheckBox, RadioButton, ToggleSwitch, ComboBox, RatingControl, SelectorBar.", Symbol.SLIDERS, lambda: build_selection_page(go_home), ["checkbox", "radio", "switch", "combo", "rating", "selector"], featured=True),
        GalleryEntry("range", "Basic & Range", "Basic Input", "Slider, ProgressBar, ProgressRing, ScrollBar, Separator, Image.", Symbol.REFRESH, lambda: build_range_page(go_home), ["slider", "progress", "ring", "scrollbar", "image", "separator"]),
        GalleryEntry("collections", "Collections", "Collections", "ListView, GridView, TreeView, and sortable DataGrid.", Symbol.LIST, lambda: build_collections_page(go_home), ["list", "grid", "tree", "datagrid", "table"], featured=True),
        GalleryEntry("layout", "Layout", "Layout", "Grid, StackPanel, WrapPanel, DockPanel, RelativePanel, Canvas, Viewbox.", Symbol.GRID, lambda: build_layout_page(go_home), ["grid", "stack", "wrap", "dock", "relative", "canvas", "scroll", "viewbox"], featured=True),
        GalleryEntry("navigation", "Navigation", "Navigation", "NavigationView, TabView, Pivot, BreadcrumbBar, NavigationFrame.", Symbol.LAYERS, lambda: build_navigation_page(go_home), ["nav", "tab", "pivot", "breadcrumb"], featured=True),
        GalleryEntry("menus", "Menus & Dialogs", "Dialogs & Flyouts", "CommandBar, AppBarButton, MenuFlyout, Flyout, ContentDialog, Expander.", Symbol.MENU, lambda: build_menus_dialogs_page(win, go_home), ["menu", "dialog", "flyout", "commandbar", "expander", "tooltip"], featured=True),
        GalleryEntry("status", "Status & Info", "Status", "InfoBar severities, TeachingTip, and status feedback.", Symbol.INFO, lambda: build_status_page(go_home), ["infobar", "teachingtip", "notification", "alert"]),
        GalleryEntry("datetime", "Date & Time", "Date & Time", "CalendarView, DatePicker, and TimePicker.", Symbol.CALENDAR, lambda: build_datetime_page(go_home), ["calendar", "date", "time", "picker"]),
        GalleryEntry("media", "Media & Web", "Media", "MediaPlayer transport controls and WebView host.", Symbol.PLAY, lambda: build_media_page(go_home), ["media", "video", "audio", "web", "webview"]),
        GalleryEntry("icons", "Icons", "Design", "All 49 built-in geometric vector symbols & PathIcon.", Symbol.STAR, lambda: build_icons_page(go_home), ["icon", "symbol", "vector", "path"]),
        GalleryEntry("themes", "Themes", "Styles & Themes", "Light, Dark, HighContrast, System themes, Materials, and Color Tokens.", Symbol.PALETTE, lambda: build_themes_page(app, go_home), ["theme", "dark", "light", "color", "mica", "acrylic"], featured=True),
        GalleryEntry("resources", "Typography & Spacing", "Styles & Themes", "WinUI 3 Type Ramp and 4px SpacingScale.", Symbol.DOCUMENT, lambda: build_resources_page(go_home), ["typography", "font", "spacing", "resource"]),
        GalleryEntry("advanced", "Advanced & MVVM", "Advanced", "Two-way Data Binding, Converters, and HSV ColorPicker.", Symbol.CODE, lambda: build_advanced_page(go_home), ["mvvm", "binding", "colorpicker"]),
    ]
    entry_map = {e.key: e for e in entries}

    # Build grouped NavigationView sidebar matching WinUI 3 Gallery structure
    menu_items: list[Any] = []
    groups: list[tuple[str | None, list[str]]] = [
        (None, ["home", "getting_started"]),
        ("Controls", ["buttons", "text", "selection", "range", "collections", "layout", "navigation", "menus", "status", "datetime", "media"]),
        ("Design & System", ["icons", "themes", "resources", "advanced"]),
    ]
    for group_title, keys in groups:
        if group_title:
            menu_items.append(NavigationViewItemHeader(group_title))
        for k in keys:
            e = entry_map[k]
            item = NavigationViewItem(e.title, icon=e.icon, tag=e.key)
            nav_by_key[k] = item
            menu_items.append(item)

    search_box = TextBox(placeholder_text="Search controls...", clear_button_enabled=True)
    theme_btn = Button(
        content="Dark / Light",
        icon=Symbol.PALETTE,
        variant="subtle",
        on_click=lambda: app.set_theme(ThemeMode.DARK if not ThemeManager.instance().current_theme.is_dark else ThemeMode.LIGHT),
    )
    header_actions = StackPanel(orientation=Orientation.HORIZONTAL, spacing=8, children=[theme_btn])

    nav = NavigationView(
        pane_title="PyFluentUI Gallery",
        header="Home",
        menu_items=menu_items,
        pane_search_box=search_box,
        header_actions=header_actions,
        selected_item=nav_by_key["home"],
        content=build_home_page(lambda k: navigate_to(k), app),
    )

    def get_page(key: str) -> Any:
        # Rebuild themes page dynamically so active button highlight matches current theme
        if key == "themes":
            return entry_map[key].builder()
        if key not in pages_cache:
            pages_cache[key] = entry_map[key].builder()
        return pages_cache[key]

    def navigate_to(key: str) -> None:
        if key in nav_by_key:
            item = nav_by_key[key]
            nav.header = "Home" if key == "home" else entry_map[key].category
            if nav.selected_item is not item:
                nav.selected_item = item
            else:
                nav.content = get_page(key)

    def on_nav_changed(_s: Any, args: Any) -> None:
        if args.is_settings_selected:
            nav.header = "Settings"
            nav.content = get_page("themes")
        elif args.selected_item is not None:
            key = str(args.selected_item.tag)
            if key in entry_map:
                nav.header = "Home" if key == "home" else entry_map[key].category
                nav.content = get_page(key)

    def on_search_changed(_s: Any, e: Any) -> None:
        q = e.new_text.strip().lower()
        if not q:
            cur_key = str(nav.selected_item.tag) if nav.selected_item is not None else "home"
            if cur_key in entry_map:
                nav.header = entry_map[cur_key].title
                nav.content = get_page(cur_key)
            return
        matches = [
            ent
            for ent in entries
            if q in ent.title.lower()
            or q in ent.category.lower()
            or q in ent.description.lower()
            or any(q in kw for kw in ent.keywords)
        ]
        nav.header = "Search"
        nav.content = build_search_results_page(e.new_text.strip(), matches, navigate_to, go_home)

    nav.selection_changed += on_nav_changed
    search_box.text_changed += on_search_changed
    # Invalidate cached pages when theme changes so all cards/previews adopt new palette cleanly
    ThemeManager.instance().theme_changed += lambda _s, _e: pages_cache.clear()
    win.content = nav
    return win


if __name__ == "__main__":
    application = Application(theme_mode=ThemeMode.LIGHT)
    application.run(create_gallery_window(application))
