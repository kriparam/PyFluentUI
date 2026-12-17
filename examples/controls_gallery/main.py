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
    AutoSuggestBox,
    Button,
    NavigationView,
    NavigationViewItem,
    NavigationViewItemHeader,
)
from pyfluentui.icons import Symbol
from pyfluentui.layout import StackPanel
from pyfluentui.styling import ThemeManager
from pyfluentui.utilities import Orientation


def create_gallery_window(app: Application) -> Window:
    """Build and wire the WinUI 3 Gallery-inspired PyFluentUI Controls Gallery Window."""
    win = Window(title="PyFluentUI Gallery", width=1240, height=820, min_width=640, min_height=480)
    pages_cache: dict[str, Any] = {}
    cached_theme: dict[str, str] = {}
    nav_by_key: dict[str, NavigationViewItem] = {}
    favorites: list[str] = ["buttons", "menus", "themes"]
    recent: list[str] = ["buttons", "layout", "collections", "datetime"]
    history: list[str] = ["home"]
    navigating_back = False

    def go_home() -> None:
        navigate_to("home")

    def toggle_favorite(key: str, active: bool) -> None:
        if active and key not in favorites:
            favorites.insert(0, key)
        elif not active and key in favorites:
            favorites.remove(key)
        pages_cache.pop(key, None)

    def _fav_args(key: str) -> tuple[bool, Any]:
        return (key in favorites, lambda active, k=key: toggle_favorite(k, active))

    entries: list[GalleryEntry] = []
    entry_map: dict[str, GalleryEntry] = {}

    entries.extend([
        GalleryEntry("home", "Home", "Overview", "Landing page, featured controls, favorites, and quick actions.", Symbol.HOME, lambda: build_home_page(navigate_to, app, favorites, recent, entry_map), ["welcome", "start"], featured=True),
        GalleryEntry("getting_started", "Getting Started", "Overview", "Installation, quick start, and architecture.", Symbol.SPARKLE, lambda: build_getting_started_page(go_home, *_fav_args("getting_started")), ["install", "setup", "tutorial"]),
        GalleryEntry("buttons", "Buttons", "Basic Input", "Button, Accent, Subtle, Outline, Repeat, Toggle, Hyperlink, Split.", Symbol.ACCEPT, lambda: build_buttons_page(go_home, *_fav_args("buttons")), ["button", "click", "split", "dropdown", "toggle", "repeat"], featured=True),
        GalleryEntry("text", "Text Controls", "Text", "TextBlock, TextBox, validation, PasswordBox, NumberBox, AutoSuggest.", Symbol.EDIT, lambda: build_text_page(go_home, *_fav_args("text")), ["text", "input", "password", "number", "search", "validation", "rich"], featured=True),
        GalleryEntry("selection", "Selection Controls", "Basic Input", "CheckBox, RadioButton, ToggleSwitch, ComboBox, RatingControl.", Symbol.SLIDERS, lambda: build_selection_page(go_home, *_fav_args("selection")), ["checkbox", "radio", "switch", "combo", "rating", "selector"], featured=True),
        GalleryEntry("range", "Basic & Range", "Basic Input", "Slider ticks, ProgressBar states, ProgressRing, ScrollBar, Image.", Symbol.REFRESH, lambda: build_range_page(go_home, *_fav_args("range")), ["slider", "progress", "ring", "scrollbar", "image", "separator"]),
        GalleryEntry("collections", "Collections", "Collections", "ListView, ItemsRepeater, GridView, TreeView, and DataGrid.", Symbol.LIST, lambda: build_collections_page(go_home, *_fav_args("collections")), ["list", "repeater", "grid", "tree", "datagrid", "table"], featured=True),
        GalleryEntry("layout", "Layout", "Layout", "SplitView, Grid, StackPanel, WrapPanel, Dock, Relative, Viewbox.", Symbol.GRID, lambda: build_layout_page(go_home, *_fav_args("layout")), ["splitview", "grid", "stack", "wrap", "dock", "relative", "canvas", "scroll", "viewbox"], featured=True),
        GalleryEntry("navigation", "Navigation", "Navigation", "NavigationView, TabView, Pivot, BreadcrumbBar, NavigationFrame.", Symbol.LAYERS, lambda: build_navigation_page(go_home, *_fav_args("navigation")), ["nav", "tab", "pivot", "breadcrumb"], featured=True),
        GalleryEntry("menus", "Menus & Dialogs", "Dialogs & Flyouts", "CommandBar, MenuFlyout submenus, Flyout, ContentDialog, Expander.", Symbol.MENU, lambda: build_menus_dialogs_page(win, go_home, *_fav_args("menus")), ["menu", "dialog", "flyout", "commandbar", "expander", "tooltip"], featured=True),
        GalleryEntry("status", "Status & Info", "Status", "InfoBar severities, TeachingTip, and status feedback.", Symbol.INFO, lambda: build_status_page(go_home, *_fav_args("status")), ["infobar", "teachingtip", "notification", "alert"]),
        GalleryEntry("datetime", "Date & Time", "Date & Time", "CalendarView, CalendarDatePicker, DatePicker, and TimePicker.", Symbol.CALENDAR, lambda: build_datetime_page(go_home, *_fav_args("datetime")), ["calendar", "date", "calendardatepicker", "time", "picker"]),
        GalleryEntry("media", "Media & Web", "Media", "MediaPlayer transport controls and WebView host.", Symbol.PLAY, lambda: build_media_page(go_home, *_fav_args("media")), ["media", "video", "audio", "web", "webview"]),
        GalleryEntry("icons", "Icons", "Design", "All 49 built-in geometric vector symbols & PathIcon.", Symbol.STAR, lambda: build_icons_page(go_home, *_fav_args("icons")), ["icon", "symbol", "vector", "path"]),
        GalleryEntry("themes", "Themes", "Styles & Themes", "Light, Dark, HighContrast, System themes, Materials, and Color Tokens.", Symbol.PALETTE, lambda: build_themes_page(app, go_home, *_fav_args("themes")), ["theme", "dark", "light", "color", "mica", "acrylic"], featured=True),
        GalleryEntry("resources", "Typography & Spacing", "Styles & Themes", "WinUI 3 Type Ramp and 4px..64px SpacingScale.", Symbol.DOCUMENT, lambda: build_resources_page(go_home, *_fav_args("resources")), ["typography", "font", "spacing", "resource"]),
        GalleryEntry("advanced", "Advanced & MVVM", "Advanced", "Two-way Data Binding, Converters, and HSV ColorPicker.", Symbol.CODE, lambda: build_advanced_page(go_home, *_fav_args("advanced")), ["mvvm", "binding", "colorpicker"]),
    ])
    for ent in entries:
        entry_map[ent.key] = ent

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

    search_box = AutoSuggestBox(
        items_source=[e.title for e in entries if e.key != "home"],
        placeholder_text="Search controls...",
        clear_button_enabled=True,
    )
    theme_btn = Button(
        content="Dark / Light",
        icon=Symbol.PALETTE,
        variant="subtle",
        on_click=lambda: app.set_theme(ThemeMode.DARK if not ThemeManager.instance().current_theme.is_dark else ThemeMode.LIGHT),
    )
    header_actions = StackPanel(orientation=Orientation.HORIZONTAL, spacing=8, children=[theme_btn])

    def get_page(key: str) -> Any:
        theme_name = ThemeManager.instance().current_theme.name
        if key in {"themes", "home"}:
            return entry_map[key].builder()
        if key not in pages_cache or cached_theme.get(key) != theme_name:
            pages_cache[key] = entry_map[key].builder()
            cached_theme[key] = theme_name
        return pages_cache[key]

    nav_ref: list[NavigationView] = []

    def _record_visit(key: str) -> None:
        if key != "home":
            if key in recent:
                recent.remove(key)
            recent.insert(0, key)
            del recent[4:]
        if not navigating_back and (not history or history[-1] != key):
            history.append(key)
        if nav_ref:
            nav_ref[0].is_back_enabled = len(history) > 1

    def navigate_to(key: str) -> None:
        if not nav_ref or key not in nav_by_key:
            return
        nav_ctrl = nav_ref[0]
        item = nav_by_key[key]
        nav_ctrl.header = "Overview" if key == "home" else entry_map[key].category
        if nav_ctrl.selected_item is not item:
            nav_ctrl.selected_item = item
        else:
            _record_visit(key)
            nav_ctrl.content = get_page(key)

    def go_back() -> None:
        nonlocal navigating_back
        if len(history) <= 1 or not nav_ref:
            return
        navigating_back = True
        try:
            history.pop()
            prev_key = history[-1]
            navigate_to(prev_key)
        finally:
            navigating_back = False
        nav_ref[0].is_back_enabled = len(history) > 1

    nav = NavigationView(
        pane_title="PyFluentUI Gallery",
        header="Overview",
        menu_items=menu_items,
        pane_search_box=search_box,
        header_actions=header_actions,
        is_back_button_visible=True,
        is_back_enabled=False,
        selected_item=nav_by_key["home"],
        content=entry_map["home"].builder(),
    )
    nav_ref.append(nav)

    def on_nav_changed(_s: Any, args: Any) -> None:
        if args.is_settings_selected:
            nav.header = "Settings"
            _record_visit("themes")
            nav.content = get_page("themes")
        elif args.selected_item is not None:
            key = str(args.selected_item.tag)
            if key in entry_map:
                _record_visit(key)
                nav.header = "Overview" if key == "home" else entry_map[key].category
                nav.content = get_page(key)

    def _run_search(raw: str) -> None:
        q = raw.strip().lower()
        search_box.items_source = [
            e.title for e in entries if e.key != "home" and (not q or q in e.title.lower() or any(q in kw for kw in e.keywords))
        ]
        if not q:
            cur_key = str(nav.selected_item.tag) if nav.selected_item is not None else "home"
            if cur_key in entry_map:
                nav.header = "Overview" if cur_key == "home" else entry_map[cur_key].category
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
        nav.content = build_search_results_page(raw.strip(), matches, navigate_to, go_home)

    nav.back_requested += lambda: go_back()
    nav.selection_changed += on_nav_changed
    search_box.text_changed += lambda _s, e: _run_search(e.new_text)
    search_box.query_submitted += lambda _s, e: (
        navigate_to(next((ent.key for ent in entries if ent.title.lower() == e.query_text.strip().lower()), ""))
        if any(ent.title.lower() == e.query_text.strip().lower() for ent in entries)
        else _run_search(e.query_text)
    )

    def _on_gallery_theme_changed(_t: Any = None) -> None:
        if win.is_closed:
            return
        pages_cache.clear()
        cached_theme.clear()
        cur_item = nav.selected_item
        cur_key = str(cur_item.tag) if cur_item is not None and getattr(cur_item, "tag", "") else "home"
        if cur_key in entry_map:
            nav.content = get_page(cur_key)

    tm = ThemeManager.instance()
    tm.theme_changed += _on_gallery_theme_changed
    win.closed += lambda: tm.theme_changed.__isub__(_on_gallery_theme_changed)

    win._gallery_nav = nav  # type: ignore[attr-defined]
    win._gallery_navigate = navigate_to  # type: ignore[attr-defined]
    win.content = nav
    return win


def main() -> None:
    app = Application()
    win = create_gallery_window(app)
    app.run(win)


if __name__ == "__main__":
    main()
