"""Comprehensive tests for WinUI 3 CheckBox, RadioButton, and ProgressRing controls."""

from __future__ import annotations

import os
import pytest

from pyfluentui import Application, ThemeMode, Window
from pyfluentui.backend.backend import MockBackend
from pyfluentui.backend.tkinter_backend import TkinterBackend
from pyfluentui.controls import CheckBox, ProgressRing, RadioButton
from pyfluentui.events.input_events import KeyEventArgs, PointerEventArgs
from pyfluentui.layout import StackPanel
from pyfluentui.rendering.control_renderers import ProgressRingRenderer, clear_indicator_cache
from pyfluentui.styling import ThemeManager
from pyfluentui.utilities import Size, Visibility


def _click_control(ctrl: object) -> None:
    ctrl._handle_pointer_enter(PointerEventArgs())  # type: ignore[attr-defined]
    ctrl._handle_pointer_press(PointerEventArgs())  # type: ignore[attr-defined]
    ctrl._handle_pointer_release(PointerEventArgs())  # type: ignore[attr-defined]


# ---------------------------------------------------------------------------
# CheckBox Tests
# ---------------------------------------------------------------------------

def test_checkbox_initial_states_and_indeterminate_preserved() -> None:
    c_false = CheckBox(content="Off")
    c_true = CheckBox(content="On", is_checked=True)
    c_ind = CheckBox(content="Mixed", is_checked=None, is_three_state=True)

    assert c_false.is_checked is False
    assert c_true.is_checked is True
    assert c_ind.is_checked is None


def test_checkbox_callbacks_keyboard_pointer_and_disabled() -> None:
    cb = CheckBox(content="Accept", is_three_state=True)
    log: list[object] = []
    clicks: list[int] = []
    cb.checked += lambda: log.append(True)
    cb.unchecked += lambda: log.append(False)
    cb.indeterminate += lambda: log.append(None)
    cb.click += lambda: clicks.append(1)

    # Mouse click cycles False -> True -> None -> False
    _click_control(cb)
    _click_control(cb)
    _click_control(cb)
    assert log == [True, None, False]
    assert len(clicks) == 3

    # Spacebar toggles
    ev_space = KeyEventArgs(key="space")
    cb._handle_key_down(ev_space)
    assert ev_space.handled is True
    assert cb.is_checked is True
    assert len(clicks) == 4

    # Disabled blocks pointer, keyboard, and toggle()
    cb.is_enabled = False
    _click_control(cb)
    ev_disabled = KeyEventArgs(key="space")
    cb._handle_key_down(ev_disabled)
    cb.toggle()
    assert cb.is_checked is True
    assert len(clicks) == 4


# ---------------------------------------------------------------------------
# RadioButton Tests
# ---------------------------------------------------------------------------

def test_radiobutton_group_exclusivity_and_independent_groups() -> None:
    a1 = RadioButton(content="A1", group_name="alpha", is_checked=True)
    a2 = RadioButton(content="A2", group_name="alpha")
    b1 = RadioButton(content="B1", group_name="beta", is_checked=True)
    b2 = RadioButton(content="B2", group_name="beta")

    assert a1.is_checked is True and a2.is_checked is False
    assert b1.is_checked is True and b2.is_checked is False

    a2.select()
    assert a2.is_checked is True and a1.is_checked is False
    # Independent group untouched
    assert b1.is_checked is True and b2.is_checked is False

    # Container-based implicit group when group_name is empty
    panel = StackPanel()
    p1 = RadioButton(content="P1", is_checked=True)
    p2 = RadioButton(content="P2", is_checked=True)
    panel.add_child(p1)
    panel.add_child(p2)
    assert p2.is_checked is True
    assert p1.is_checked is False


def test_radiobutton_callbacks_keyboard_arrows_and_disabled() -> None:
    r1 = RadioButton(content="First", group_name="nav_g", is_checked=True)
    r2 = RadioButton(content="Second", group_name="nav_g", is_enabled=False)
    r3 = RadioButton(content="Third", group_name="nav_g")

    events: list[tuple[str, bool]] = []
    r1.unchecked += lambda: events.append(("r1", False))
    r3.checked += lambda: events.append(("r3", True))

    # Down arrow skips disabled r2 and selects r3
    ev_down = KeyEventArgs(key="Down")
    r1._handle_key_down(ev_down)
    assert ev_down.handled is True
    assert r3.is_checked is True
    assert r1.is_checked is False
    assert r2.is_checked is False
    assert events == [("r1", False), ("r3", True)]

    # Up arrow moves back from r3 to r1
    ev_up = KeyEventArgs(key="Up")
    r3._handle_key_down(ev_up)
    assert ev_up.handled is True
    assert r1.is_checked is True
    assert r3.is_checked is False

    # Disabled item ignores pointer & select()
    _click_control(r2)
    r2.select()
    assert r2.is_checked is False
    assert r1.is_checked is True

    # Clicking already selected stays selected
    _click_control(r1)
    assert r1.is_checked is True


# ---------------------------------------------------------------------------
# ProgressRing Tests
# ---------------------------------------------------------------------------

def test_progress_ring_indeterminate_arc_continuity() -> None:
    s0, w0 = ProgressRingRenderer.compute_indeterminate_arc(0.0)
    s1, w1 = ProgressRingRenderer.compute_indeterminate_arc(1.0)
    assert (s0 % 360.0) == pytest.approx(s1 % 360.0, abs=1e-6)
    assert w0 == pytest.approx(w1, abs=1e-6)

    # Mid-cycle grows arc significantly
    _, w_mid = ProgressRingRenderer.compute_indeterminate_arc(0.5)
    assert abs(w_mid) > abs(w0) + 150.0


def test_progress_ring_lifecycle_no_callback_accumulation_and_multi_instance() -> None:
    backend = MockBackend()
    app = Application(backend=backend)
    win = Window(width=300, height=200)

    r1 = ProgressRing(is_active=True, is_indeterminate=True, width=32, height=32)
    r2 = ProgressRing(is_active=True, is_indeterminate=True, width=48, height=48)
    win.content = StackPanel(children=[r1, r2])
    app.register_window(win, is_primary=True)

    assert r1.is_animating is True
    assert r2.is_animating is True
    # Only 2 scheduled callbacks initially (1 per active ring), no duplicates on repeated _start_anim()
    initial_count = len(backend.scheduled)
    r1._start_anim()
    assert len(backend.scheduled) == initial_count

    phase_before = r1._phase
    backend.flush_scheduled(max_rounds=1)
    assert r1._phase != phase_before
    assert r2.is_animating is True

    # Pausing via visibility stops timer
    r1.visibility = Visibility.COLLAPSED
    assert r1.is_animating is False
    r1.visibility = Visibility.VISIBLE
    assert r1.is_animating is True

    # Stopping via is_active=False and closing cleans up all animations
    r1.is_active = False
    assert r1.is_animating is False
    win.close()
    assert r2.is_animating is False


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_live_tkinter_render_reuse_and_theme_switch() -> None:
    clear_indicator_cache()
    app = Application(theme_mode=ThemeMode.LIGHT)
    win = Window(title="Controls Fidelity", width=480, height=360)

    cb_checked = CheckBox(content="Checked Box", is_checked=True)
    cb_ind = CheckBox(content="Indeterminate", is_checked=None, is_three_state=True)
    rb1 = RadioButton(content="Choice 1", group_name="live_g", is_checked=True)
    rb2 = RadioButton(content="Choice 2", group_name="live_g")
    pr_active = ProgressRing(is_active=True, is_indeterminate=True, width=40, height=40)
    pr_det = ProgressRing(is_active=True, is_indeterminate=False, value=75, width=32, height=32)

    win.content = StackPanel(spacing=8, children=[cb_checked, cb_ind, rb1, rb2, pr_active, pr_det])
    app.register_window(win, is_primary=True)
    win.activate()
    root = win._window_handle.native
    root.update()

    # Verify ProgressRing reuses Canvas items cleanly without accumulating objects across ticks
    pr_canvas = pr_active._host.native
    count_t0 = len(pr_canvas.find_withtag("fluent"))
    assert count_t0 == 2
    track_id_t0 = pr_active._ring_track_id
    arc_id_t0 = pr_active._ring_arc_id

    pr_active._tick()
    root.update()
    assert len(pr_canvas.find_withtag("fluent")) == 2
    assert pr_active._ring_track_id == track_id_t0
    assert pr_active._ring_arc_id == arc_id_t0

    # Verify Dark theme updates live controls cleanly
    app.set_theme(ThemeMode.DARK)
    root.update()
    palette = ThemeManager.instance().palette
    assert pr_canvas.itemcget(pr_active._ring_arc_id, "fill") == palette.progress_ring_stroke
    assert len(pr_canvas.find_withtag("fluent")) == 2

    # Clean teardown cancels ProgressRing animation immediately
    app.shutdown()
    assert pr_active.is_animating is False
