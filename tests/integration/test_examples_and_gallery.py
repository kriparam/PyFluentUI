"""Integration tests verifying redesigned Controls Gallery and all example applications."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import pytest

from pyfluentui import Application, ThemeMode
from pyfluentui.controls import NavigationViewItem

ROOT = Path(__file__).resolve().parents[2]


def _load_example_module(rel_path: str, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_controls_gallery_all_pages_render() -> None:
    gallery = _load_example_module("examples/controls_gallery/main.py", "controls_gallery_main")
    app = Application(theme_mode=ThemeMode.LIGHT)
    win = gallery.create_gallery_window(app)
    nav = win.content
    nav_items = [m for m in nav.menu_items if isinstance(m, NavigationViewItem)]

    def _cycle_pages_and_close() -> None:
        for item in nav_items:
            nav.selected_item = item
        app.set_theme(ThemeMode.DARK)
        app.dispatcher.invoke_after(80, app.shutdown)

    win.activated += lambda: app.dispatcher.invoke_after(50, _cycle_pages_and_close)
    assert app.run(win) == 0
    assert len(nav_items) == 17


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_controls_gallery_interactive_click_search_property_explorer_and_scroll() -> None:
    gallery = _load_example_module("examples/controls_gallery/main.py", "controls_gallery_interactive")
    app = Application(theme_mode=ThemeMode.LIGHT)
    win = gallery.create_gallery_window(app)
    app.register_window(win, is_primary=True)
    win.activate()
    root = win._window_handle.native
    root.update()

    nav = win.content
    # Navigate to Buttons page
    buttons_item = [m for m in nav.menu_items if getattr(m, "tag", "") == "buttons"][0]
    nav.selected_item = buttons_item
    root.update()
    assert nav.selected_item.content == "Buttons"

    # First ControlExample card has preview Button + PropertyExplorer
    ex1 = nav.content.content.children[1]
    btn = ex1.children[1].children[0].children[0]
    clicks: list[int] = []
    btn.click += lambda: clicks.append(1)
    btn._host.native.event_generate("<Enter>", x=20, y=16)
    btn._host.native.event_generate("<ButtonPress-1>", x=20, y=16)
    btn._host.native.event_generate("<ButtonRelease-1>", x=20, y=16)
    root.update()
    assert clicks == [1]

    # Toggle 'Accent' checkbox in PropertyExplorer and verify live button + dynamic CodeViewer update
    explorer = ex1.children[1].children[1]
    accent_chk = [c for c in explorer.children if getattr(c, "content", "") == "Accent"][0]
    accent_chk.toggle()
    root.update()
    assert btn.accent is True
    assert "accent=True" in ex1._code_viewer.code

    # Verify Reset to default restores Accent=False and updates CodeViewer
    reset_btn = [c for c in explorer.children if getattr(c, "content", "") == "Reset to default"][0]
    reset_btn.invoke_click()
    root.update()
    assert btn.accent is False
    assert "accent=True" not in ex1._code_viewer.code

    # Verify CodeViewer vertical scrolling on multi-line snippet
    exp = ex1.children[-1]
    exp.is_expanded = True
    root.update()
    cv = ex1._code_viewer
    cv.set_code("\n".join(f"line_{i} = {i}" for i in range(25)))
    root.update()
    assert cv._handle_mouse_scroll(-2.0) is True
    assert cv._scroll_y > 0.0

    # Verify Back button history navigation works
    assert nav.is_back_enabled is True
    win._gallery_navigate("themes")
    root.update()
    nav.back_requested()
    root.update()
    assert nav.selected_item.tag == "buttons"

    # Mouse wheel on child widget scrolls ancestor ScrollViewer
    btn._host.native.event_generate("<Button-5>", x=10, y=10)
    root.update()
    assert nav.content.vertical_offset > 0.0

    # Test sidebar Search filtering
    nav.pane_search_box.text = "datagrid"
    root.update()
    assert nav.header == "Search"
    nav.pane_search_box.text = ""
    root.update()

    # Test responsive pane auto-collapse on narrow width
    root.geometry("680x600")
    root.update()
    assert nav.is_pane_open is False

    app.shutdown()


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_all_example_windows_run() -> None:
    hello = _load_example_module("examples/hello_world/main.py", "hello_main")
    nav_ex = _load_example_module("examples/navigation_app/main.py", "nav_main")
    bind_ex = _load_example_module("examples/data_binding/main.py", "bind_main")
    mvvm_ex = _load_example_module("examples/mvvm_app/main.py", "mvvm_main")
    theme_ex = _load_example_module("examples/theme_demo/main.py", "theme_main")
    dash_ex = _load_example_module("examples/dashboard/main.py", "dash_main")

    for builder in [
        lambda _app: hello.MainWindow(),
        lambda _app: nav_ex.create_app_window(),
        lambda _app: bind_ex.create_binding_window(),
        lambda _app: mvvm_ex.create_mvvm_window(),
        lambda app: theme_ex.create_theme_demo_window(app),
        lambda _app: dash_ex.create_dashboard_window(),
    ]:
        app = Application()
        win = builder(app)
        win.activated += (lambda a: (lambda: a.dispatcher.invoke_after(40, a.shutdown)))(app)
        assert app.run(win) == 0
