"""Visual regression screenshot capture and pixel luminance/contrast verification."""

from __future__ import annotations

import os
import time
from pathlib import Path
import pytest

from pyfluentui import Application, ThemeMode
from examples.controls_gallery.main import create_gallery_window

try:
    from PIL import ImageGrab

    HAS_GRAB = True
except ImportError:
    HAS_GRAB = False

SCREENSHOT_DIR = Path(__file__).resolve().parents[2] / "docs" / "screenshots"


def _avg_luminance(img) -> float:
    small = img.convert("L").resize((64, 64))
    pixels = list(small.getdata())
    return sum(pixels) / len(pixels)


@pytest.mark.skipif(
    (os.name != "nt" and not os.environ.get("DISPLAY")) or not HAS_GRAB,
    reason="GUI display or Pillow ImageGrab unavailable",
)
def test_visual_regression_gallery_light_dark_and_responsive() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    app = Application(theme_mode=ThemeMode.LIGHT)
    win = create_gallery_window(app)
    app.register_window(win, is_primary=True)
    win.activate()
    root = win._window_handle.native
    root.update()
    time.sleep(0.3)

    def capture(filename: str):
        try:
            root.attributes("-topmost", True)
            root.lift()
        except Exception:
            pass
        root.update()
        time.sleep(0.1)
        root.update()
        x, y, w, h = root.winfo_rootx(), root.winfo_rooty(), root.winfo_width(), root.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(SCREENSHOT_DIR / filename)
        try:
            root.attributes("-topmost", False)
        except Exception:
            pass
        return img

    nav = win.content
    nav_by_tag = {getattr(m, "tag", ""): m for m in nav.menu_items if getattr(m, "tag", "")}

    # Light Theme screenshots across all 10 key categories (Standard 1240x820)
    home_light = capture("gallery_home_light.png")
    assert home_light.size == (1240, 820)
    assert _avg_luminance(home_light) > 195.0

    nav.selected_item = nav_by_tag["buttons"]
    root.update()
    ex_btn = nav.content.content.children[1]
    ex_btn.children[-1].is_expanded = True
    buttons_light = capture("gallery_buttons_light.png")
    assert _avg_luminance(buttons_light) > 190.0

    for tag, fname in [
        ("text", "gallery_text_light.png"),
        ("selection", "gallery_selection_light.png"),
        ("range", "gallery_range_light.png"),
        ("collections", "gallery_collections_light.png"),
        ("layout", "gallery_layout_light.png"),
        ("navigation", "gallery_navigation_light.png"),
        ("menus", "gallery_menus_light.png"),
        ("datetime", "gallery_datetime_light.png"),
        ("themes", "gallery_themes_light.png"),
    ]:
        nav.selected_item = nav_by_tag[tag]
        img = capture(fname)
        assert img.size == (1240, 820)
        assert _avg_luminance(img) > 185.0

    # Dark Theme verification
    app.set_theme(ThemeMode.DARK)
    nav.selected_item = nav_by_tag["home"]
    home_dark = capture("gallery_home_dark.png")
    assert _avg_luminance(home_dark) < 75.0

    nav.selected_item = nav_by_tag["menus"]
    menus_dark = capture("gallery_menus_dark.png")
    assert _avg_luminance(menus_dark) < 75.0

    nav.selected_item = nav_by_tag["selection"]
    sel_dark = capture("gallery_selection_dark.png")
    assert _avg_luminance(sel_dark) < 75.0

    # Narrow responsive layout (640x720 -> compact collapsed pane + stacked ControlExample)
    app.set_theme(ThemeMode.LIGHT)
    nav.selected_item = nav_by_tag["buttons"]
    root.geometry("640x720")
    narrow = capture("gallery_narrow_640x720.png")
    assert narrow.size == (640, 720)
    assert nav.is_pane_open is False

    app.shutdown()
