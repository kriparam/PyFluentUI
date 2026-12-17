"""Unit tests for all 17 basic Fluent controls."""

from __future__ import annotations

from pyfluentui.backend.backend import MockBackend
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
from pyfluentui.core import Application, Window
from pyfluentui.events import DelegateCommand
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.layout import StackPanel
from pyfluentui.utilities import Orientation, Point, Size, TextTrimming, TextWrapping


def test_button_click_command_and_keyboard() -> None:
    clicks: list[object] = []
    can_run = True
    cmd = DelegateCommand(lambda p: clicks.append(p), lambda _p: can_run)

    btn = Button(content="Save", command=cmd, command_parameter="doc1", accent=True)
    btn.click += lambda: clicks.append("event")

    assert btn.is_enabled is True
    btn.invoke_click()
    assert clicks == ["event", "doc1"]

    can_run = False
    cmd.raise_can_execute_changed()
    assert btn.is_enabled is False

    btn.is_enabled = True
    btn._handle_key_down(KeyEventArgs(key="Return"))
    assert clicks.count("event") == 2


def test_repeat_toggle_and_hyperlink_buttons() -> None:
    backend = MockBackend()
    app = Application(backend=backend)
    win = Window(width=400, height=300)

    repeats = 0
    rep = RepeatButton(content="+", delay=200, interval=50)
    rep.click += lambda: nonlocal_inc()

    def nonlocal_inc() -> None:
        nonlocal repeats
        repeats += 1

    tog = ToggleButton(content="Bold", is_three_state=True)
    states: list[object] = []
    tog.checked += lambda: states.append(True)
    tog.indeterminate += lambda: states.append(None)
    tog.unchecked += lambda: states.append(False)

    link = HyperlinkButton(content="Docs", navigate_uri="https://example.com")

    panel = StackPanel(children=[rep, tog, link])
    win.content = panel
    app.register_window(win, is_primary=True)

    rep._handle_pointer_enter()
    rep._handle_pointer_press()
    backend.flush_scheduled()
    rep._handle_pointer_release()
    assert repeats >= 1

    tog.invoke_click()
    tog.invoke_click()
    tog.invoke_click()
    assert states == [True, None, False]
    assert link.navigate_uri == "https://example.com"


def test_text_block_wrapping_and_trimming() -> None:
    tb = TextBlock(
        text="Hello Fluent World with a long sentence",
        text_wrapping=TextWrapping.WRAP,
        text_trimming=TextTrimming.WORD_ELLIPSIS,
        max_lines=2,
    )
    size = tb.measure(Size(120, 200))
    assert size.width <= 120.5
    assert size.height > 0


def test_text_box_and_password_box() -> None:
    tb = TextBox(placeholder_text="Username", max_length=10, character_casing="upper")
    events: list[str] = []
    tb.text_changed += lambda _s, e: events.append(e.new_text)

    tb.text = "alice_smith_123"
    assert tb.text == "ALICE_SMIT"
    assert events == ["ALICE_SMIT"]

    tb.clear()
    assert tb.text == ""

    pb = PasswordBox(password="secret", password_char="*")
    pwd_events: list[str] = []
    pb.password_changed += lambda: pwd_events.append(pb.password)
    pb.password = "newpass"
    assert pb.text == "newpass"
    assert pwd_events == ["newpass"]


def test_checkbox_radiobutton_and_toggleswitch() -> None:
    cb = CheckBox(content="Accept", is_three_state=True)
    cb.toggle()
    assert cb.is_checked is True
    cb.toggle()
    assert cb.is_checked is None
    cb.toggle()
    assert cb.is_checked is False

    r1 = RadioButton(content="A", group_name="g1", is_checked=True)
    r2 = RadioButton(content="B", group_name="g1", is_checked=False)
    r2.select()
    assert r2.is_checked is True
    assert r1.is_checked is False

    sw = ToggleSwitch(header="Wi-Fi", is_on=False)
    toggled = []
    sw.toggled += lambda: toggled.append(sw.is_on)
    sw.toggle()
    assert sw.is_on is True
    assert toggled == [True]


def test_combo_box_selection() -> None:
    cb = ComboBox(items=["Light", "Dark", "System"])
    changes: list[tuple[int, object]] = []
    cb.selection_changed += lambda _s, e: changes.append((e.new_index, cb.selected_item))

    cb.selected_index = 1
    assert cb.selected_item == "Dark"
    assert changes == [(1, "Dark")]

    cb.selected_item = "System"
    assert cb.selected_index == 2


def test_slider_progress_image_separator_scrollbar() -> None:
    sl = Slider(minimum=0, maximum=100, value=25, tick_frequency=10, is_snap_to_tick_enabled=True)
    sl.value = 34
    assert sl.value == 30.0  # snapped to tick 30

    pb = ProgressBar(value=45, maximum=100, show_progress_text=True)
    assert pb.measure(Size(300, 100)).height == 24.0

    pr = ProgressRing(is_active=True, is_indeterminate=False, value=75)
    assert pr.measure(Size(100, 100)) == Size(32.0, 32.0)

    img = Image(width=128, height=128)
    assert img.measure(Size(300, 300)) == Size(128.0, 128.0)

    sep = Separator(orientation=Orientation.HORIZONTAL, thickness=2.0)
    assert sep.measure(Size(200, 100)) == Size(1.0, 2.0)

    sb = ScrollBar(orientation=Orientation.VERTICAL, minimum=0, maximum=100, value=50)
    assert sb.value == 50.0
