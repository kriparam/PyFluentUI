"""Unit tests for newly added controls and completed WinUI 3 properties."""

from __future__ import annotations

import datetime

from pyfluentui.backend.backend import MockBackend
from pyfluentui.binding import ObservableCollection
from pyfluentui.controls import (
    Button,
    CalendarDatePicker,
    CheckBox,
    ComboBox,
    ItemsRepeater,
    MenuFlyout,
    MenuFlyoutItem,
    MenuFlyoutSubItem,
    ProgressBar,
    RadioButton,
    Slider,
    TextBlock,
    TextBox,
    ToggleSwitch,
)
from pyfluentui.core import Application, Window
from pyfluentui.events import DelegateCommand
from pyfluentui.layout import SplitView, SplitViewDisplayMode, SplitViewPanePlacement, StackPanel
from pyfluentui.styling import SpacingScale
from pyfluentui.utilities import Orientation, Size, Visibility
from pyfluentui.xaml import load_xaml


def test_spacing_scale_64() -> None:
    assert SpacingScale.SPACE_64 == 64.0


def test_selection_controls_command_and_can_execute() -> None:
    log: list[object] = []
    allowed = True
    cmd = DelegateCommand(lambda p: log.append(p), lambda _p: allowed)

    cb = CheckBox(content="Opt", command=cmd, command_parameter="cb")
    rb = RadioButton(content="Choice", command=cmd, command_parameter="rb")
    ts = ToggleSwitch(header="Switch", command=cmd, command_parameter="ts")

    cb.toggle()
    rb.select()
    ts.toggle()
    assert log == ["cb", "rb", "ts"]

    allowed = False
    cmd.raise_can_execute_changed()
    assert cb.is_enabled is False
    assert rb.is_enabled is False
    assert ts.is_enabled is False


def test_progress_bar_error_paused_and_slider_tick_placement() -> None:
    pb = ProgressBar(value=45.0, show_error=True, show_paused=False)
    assert pb.show_error is True
    assert pb.show_paused is False
    pb.show_error = False
    pb.show_paused = True
    assert pb.show_paused is True

    sl = Slider(minimum=0, maximum=100, tick_frequency=25, tick_placement="outside")
    assert sl.tick_placement == "outside"
    sl.tick_placement = "inline"
    assert sl.tick_placement == "inline"


def test_combo_box_display_member_path_and_template() -> None:
    items = [{"id": 1, "meta": {"label": "Alpha"}}, {"id": 2, "meta": {"label": "Beta"}}]
    combo = ComboBox(items_source=items, display_member_path="meta.label", selected_index=1)
    assert combo._format_item(items[1]) == "Beta"

    combo.item_template = lambda it: f"#{it['id']}"
    assert combo._format_item(items[0]) == "#1"


def test_text_box_validation_and_selected_text() -> None:
    tb = TextBox(text="Hello PyFluentUI", validation_state="error", error_message="Required field")
    assert tb.validation_state == "error"
    assert tb.error_message == "Required field"
    tb.select(6, 10)
    assert tb.selected_text == "PyFluentUI"
    tb.selected_text = "WinUI"
    assert tb.text == "Hello WinUI"


def test_menu_flyout_sub_item() -> None:
    hits: list[str] = []
    sub = MenuFlyoutSubItem(
        text="Share",
        items=[MenuFlyoutItem(text="Copy link", on_click=lambda: hits.append("copy"))],
    )
    menu = MenuFlyout(items=[sub])
    assert len(menu.items) == 1
    assert isinstance(menu.items[0], MenuFlyoutSubItem)
    sub.items[0].invoke()
    assert hits == ["copy"]


def test_split_view_modes_and_layout() -> None:
    pane = TextBlock(text="Nav")
    body = TextBlock(text="Main")
    sv = SplitView(
        pane=pane,
        content=body,
        display_mode=SplitViewDisplayMode.COMPACT_INLINE,
        open_pane_length=200.0,
        compact_pane_length=48.0,
        is_pane_open=True,
    )
    sv.measure(Size(800, 400))
    from pyfluentui.utilities import Rect

    sv.arrange(Rect(0, 0, 800, 400))
    assert pane.actual_width == 200.0
    assert body.actual_width == 600.0

    sv.is_pane_open = False
    sv.measure(Size(800, 400))
    sv.arrange(Rect(0, 0, 800, 400))
    assert pane.actual_width == 48.0
    assert body.actual_width == 752.0

    sv.display_mode = SplitViewDisplayMode.OVERLAY
    sv.pane_placement = SplitViewPanePlacement.RIGHT
    sv.measure(Size(800, 400))
    sv.arrange(Rect(0, 0, 800, 400))
    assert pane.visibility == Visibility.COLLAPSED
    assert body.actual_width == 800.0


def test_items_repeater_observable_sync_and_layout() -> None:
    col = ObservableCollection(["One", "Two"])
    rep = ItemsRepeater(
        items_source=col,
        orientation=Orientation.VERTICAL,
        spacing=6.0,
        item_template=lambda x: TextBlock(text=f"Item {x}"),
    )
    assert len(rep.children) == 2
    assert isinstance(rep.children[0], TextBlock)
    assert rep.children[0].text == "Item One"

    col.append("Three")
    assert len(rep.children) == 3
    assert rep.children[2].text == "Item Three"  # type: ignore[attr-defined]


def test_calendar_date_picker_and_window_shortcuts() -> None:
    cdp = CalendarDatePicker(header="Due Date", placeholder_text="Choose date")
    chosen: list[datetime.date | None] = []
    cdp.date_changed += lambda: chosen.append(cdp.date)
    d = datetime.date(2026, 12, 25)
    cdp.date = d
    assert cdp.date == d
    assert chosen == [d]

    app = Application(backend=MockBackend())
    win = Window(width=400, height=200)
    calls: list[str] = []
    ok = Button(content="OK", is_default=True, on_click=lambda: calls.append("ok"))
    cancel = Button(content="Cancel", is_cancel=True, on_click=lambda: calls.append("cancel"))
    panel = StackPanel(children=[ok, cancel])
    win.content = panel
    win._attach_backend(app.backend, app, is_primary=True)

    assert win._handle_window_shortcut("Return") is True
    assert win._handle_window_shortcut("Escape") is True
    assert calls == ["ok", "cancel"]


def test_xaml_parses_new_controls() -> None:
    xml = """
    <StackPanel>
        <SplitView DisplayMode="CompactInline" IsPaneOpen="True" />
        <ItemsRepeater Spacing="10" />
        <CalendarDatePicker Header="Arrival" PlaceholderText="Select" />
    </StackPanel>
    """
    panel = load_xaml(xml)
    assert isinstance(panel.children[0], SplitView)
    assert isinstance(panel.children[1], ItemsRepeater)
    assert isinstance(panel.children[2], CalendarDatePicker)
