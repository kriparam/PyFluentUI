"""Integration tests verifying Controls Gallery pages and all example applications."""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import pytest

from pyfluentui import Application, ThemeMode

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

    def _cycle_pages_and_close() -> None:
        # Select every menu item in the NavigationView so every gallery page builds, measures, arranges, and renders
        for item in nav.menu_items:
            nav.selected_item = item
        app.set_theme(ThemeMode.DARK)
        app.dispatcher.invoke_after(80, app.shutdown)

    win.activated += lambda: app.dispatcher.invoke_after(50, _cycle_pages_and_close)
    assert app.run(win) == 0
    assert len(nav.menu_items) == 11


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_controls_gallery_interactive_click_focus_and_scroll() -> None:
    gallery = _load_example_module("examples/controls_gallery/main.py", "controls_gallery_interactive")
    app = Application(theme_mode=ThemeMode.LIGHT)
    win = gallery.create_gallery_window(app)
    app.register_window(win, is_primary=True)
    win.activate()
    root = win._window_handle.native
    root.update()

    nav = win.content
    # Click 'Buttons' in NavigationView
    nav._host.native.event_generate("<Enter>", x=80, y=100)
    nav._host.native.event_generate("<ButtonPress-1>", x=80, y=100)
    nav._host.native.event_generate("<ButtonRelease-1>", x=80, y=100)
    root.update()
    assert nav.selected_item.content == "Buttons"

    # Click primary button and 'Toggle Accent' button without focus loop or callback errors
    btn = nav.content.content.children[0].children[1]
    clicks: list[int] = []
    btn.click += lambda: clicks.append(1)
    btn._host.native.event_generate("<Enter>", x=20, y=16)
    btn._host.native.event_generate("<ButtonPress-1>", x=20, y=16)
    btn._host.native.event_generate("<ButtonRelease-1>", x=20, y=16)
    root.update()
    assert clicks == [1]

    tog_accent = nav.content.content.children[0].children[3].children[2]
    tog_accent._host.native.event_generate("<Enter>", x=10, y=10)
    tog_accent._host.native.event_generate("<ButtonPress-1>", x=10, y=10)
    tog_accent._host.native.event_generate("<ButtonRelease-1>", x=10, y=10)
    root.update()
    assert btn.accent is False

    # Mouse wheel on child widget scrolls ancestor ScrollViewer
    btn._host.native.event_generate("<Button-5>", x=10, y=10)
    root.update()
    assert nav.content.vertical_offset > 0.0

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
