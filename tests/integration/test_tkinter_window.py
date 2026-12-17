"""Integration tests verifying real TkinterBackend window creation, layout, and shutdown."""

from __future__ import annotations

import os
import pytest

from pyfluentui import Application, ContentControl, Window


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_real_tkinter_window_lifecycle() -> None:
    app = Application()
    win = Window(title="Integration Smoke", width=480, height=320)
    root = ContentControl(name="main_root")
    win.content = root

    # Schedule automatic close right after startup so mainloop exits cleanly
    win.activated += lambda: app.dispatcher.invoke_after(50, app.shutdown)
    exit_code = app.run(win)

    assert exit_code == 0
    assert win.is_closed is True
    assert root.actual_width > 0
    assert root.actual_height > 0
