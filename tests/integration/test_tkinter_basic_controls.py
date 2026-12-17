"""Integration and visual rendering verification for basic controls in Light and Dark themes."""

from __future__ import annotations

import os
import pytest

from pyfluentui import Application, ThemeMode, Window
from pyfluentui.controls import (
    Button,
    CheckBox,
    ComboBox,
    HyperlinkButton,
    Image,
    PasswordBox,
    ProgressBar,
    ProgressRing,
    RadioButton,
    RepeatButton,
    ScrollBar,
    Separator,
    Slider,
    TextBlock,
    TextBox,
    ToggleButton,
    ToggleSwitch,
)
from pyfluentui.layout import ScrollViewer, StackPanel


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_real_tkinter_basic_controls_and_theme_switch() -> None:
    app = Application(theme_mode=ThemeMode.LIGHT)
    win = Window(title="Basic Controls Verification", width=720, height=640)

    stack = StackPanel(orientation="vertical", spacing=8, padding=16)
    controls = [
        TextBlock(text="Fluent Typography", font_size=24, font_weight="semibold"),
        Button(content="Accent Button", accent=True),
        Button(content="Standard Button"),
        RepeatButton(content="Repeat"),
        ToggleButton(content="Toggle", is_checked=True),
        HyperlinkButton(content="Documentation"),
        TextBox(header="Username", placeholder_text="Enter name", text="Alice", description="Required"),
        PasswordBox(header="Password", password="secret"),
        CheckBox(content="Remember me", is_checked=True),
        RadioButton(content="Option A", group_name="g", is_checked=True),
        ToggleSwitch(header="Dark Mode", is_on=False),
        ComboBox(header="Channel", items=["Stable", "Beta", "Canary"], selected_index=0),
        Slider(header="Volume", minimum=0, maximum=100, value=60, tick_frequency=25),
        ProgressBar(value=72, show_progress_text=True),
        ProgressRing(is_active=True, is_indeterminate=False, value=65),
        Image(width=48, height=48),
        Separator(),
        ScrollBar(orientation="horizontal", value=40),
    ]
    for ctrl in controls:
        stack.add_child(ctrl)

    win.content = ScrollViewer(content=stack)

    def _switch_and_close() -> None:
        app.set_theme(ThemeMode.DARK)
        app.dispatcher.invoke_after(60, app.shutdown)

    win.activated += lambda: app.dispatcher.invoke_after(60, _switch_and_close)
    code = app.run(win)

    assert code == 0
    assert app.theme_manager.current_theme.is_dark is True
    for ctrl in controls:
        assert ctrl.actual_width > 0
        assert ctrl.actual_height > 0
