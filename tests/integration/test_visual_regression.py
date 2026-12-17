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
        root.update()
        time.sleep(0.08)
        root.update()
        x, y, w, h = root.winfo_rootx(), root.winfo_rooty(), root.winfo_width(), root.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(SCREENSHOT_DIR / filename)
        return img

    home_light = capture("gallery_home_light.png")
    assert home_light.size == (1240, 820)
    assert _avg_luminance(home_light) > 200.0

    nav = win.content
    nav.selected_item = [m for m in nav.menu_items if getattr(m, "tag", "") == "buttons"][0]
    root.update()
    exp = nav.content.content.children[1].children[-1]
    exp.is_expanded = True
    buttons_light = capture("gallery_buttons_light.png")
    assert buttons_light.size == (1240, 820)
    assert _avg_luminance(buttons_light) > 195.0

    nav.selected_item = [m for m in nav.menu_items if getattr(m, "tag", "") == "collections"][0]
    capture("gallery_collections_light.png")

    app.set_theme(ThemeMode.DARK)
    nav.selected_item = [m for m in nav.menu_items if getattr(m, "tag", "") == "home"][0]
    home_dark = capture("gallery_home_dark.png")
    assert _avg_luminance(home_dark) < 75.0

    nav.selected_item = [m for m in nav.menu_items if getattr(m, "tag", "") == "selection"][0]
    sel_dark = capture("gallery_selection_dark.png")
    assert _avg_luminance(sel_dark) < 75.0

    root.geometry("700x600")
    narrow = capture("gallery_narrow_700x600.png")
    assert narrow.size == (700, 600)

    app.shutdown()
