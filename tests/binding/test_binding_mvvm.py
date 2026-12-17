"""Unit tests for data binding, TwoWay binding, converters, ObservableCollection, and MVVM."""

from __future__ import annotations

from pyfluentui.binding import (
    Binding,
    BindingMode,
    BoolToVisibilityConverter,
    InverseBoolConverter,
    ObservableCollection,
    ObservableObject,
    StringFormatConverter,
)
from pyfluentui.controls import Button, CheckBox, ListView, TextBlock, TextBox
from pyfluentui.layout import StackPanel
from pyfluentui.mvvm import RelayCommand, ViewModel, ViewModelLocator
from pyfluentui.utilities import Visibility


class UserViewModel(ViewModel):
    def __init__(self) -> None:
        super().__init__(title="Profile")
        self._username = "alice"
        self._is_active = True
        self.users = ObservableCollection(["Alice", "Bob"])
        self.submitted: list[str] = []
        self.submit_command = RelayCommand(
            execute=lambda _p: self.submitted.append(self.username),
            can_execute=lambda _p: bool(self.username.strip()),
        )

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, value: str) -> None:
        if self.set_property("_username", value, "username"):
            self.submit_command.notify_can_execute_changed()

    @property
    def is_active(self) -> bool:
        return self._is_active

    @is_active.setter
    def is_active(self, value: bool) -> None:
        self.set_property("_is_active", value, "is_active")


def test_one_way_two_way_and_converters() -> None:
    vm = UserViewModel()
    root = StackPanel()
    root.data_context = vm

    tb = TextBox().bind("text", Binding("username", mode=BindingMode.TWO_WAY))
    lbl = TextBlock().bind("text", Binding("username", converter=StringFormatConverter("Hi, {}!")))
    badge = TextBlock(text="Active").bind("visibility", Binding("is_active", converter=BoolToVisibilityConverter()))
    chk = CheckBox().bind("is_checked", Binding("is_active", mode=BindingMode.TWO_WAY, converter=InverseBoolConverter()))

    root.add_child(tb)
    root.add_child(lbl)
    root.add_child(badge)
    root.add_child(chk)

    # Initial pull from inherited DataContext
    assert tb.text == "alice"
    assert lbl.text == "Hi, alice!"
    assert badge.visibility == Visibility.VISIBLE
    assert chk.is_checked is False  # inverted True -> False

    # TwoWay update from UI control -> ViewModel -> OneWay label
    tb.text = "bob"
    assert vm.username == "bob"
    assert lbl.text == "Hi, bob!"

    # ViewModel -> UI control
    vm.is_active = False
    assert badge.visibility == Visibility.COLLAPSED
    assert chk.is_checked is True


def test_one_time_and_one_way_to_source_and_fallback() -> None:
    vm = UserViewModel()
    once_lbl = TextBlock().bind("text", Binding("username", mode=BindingMode.ONE_TIME, source=vm))
    assert once_lbl.text == "alice"
    vm.username = "charlie"
    assert once_lbl.text == "alice"

    missing = TextBlock().bind("text", Binding("nonexistent", source=vm, fallback_value="N/A"))
    assert missing.text == "N/A"

    src_box = TextBox(text="pushed")
    src_box.bind("text", Binding("username", mode=BindingMode.ONE_WAY_TO_SOURCE, source=vm))
    assert vm.username == "pushed"


def test_observable_collection_and_listview_mvvm() -> None:
    vm = UserViewModel()
    lv = ListView(items_source=vm.users)
    assert len(lv.items) == 2

    events: list[str] = []
    vm.users.collection_changed += lambda _s, e: events.append(e.action)
    vm.users.append("Charlie")
    assert events == ["add"]
    assert len(lv.items) == 3

    btn = Button(content="Submit", command=vm.submit_command)
    assert btn.is_enabled is True
    btn.invoke_click()
    assert vm.submitted == ["alice"]

    vm.username = ""
    assert btn.is_enabled is False

    locator = ViewModelLocator()
    locator.register("MainView", UserViewModel)
    panel = StackPanel()
    panel.data_context = locator.resolve("MainView")
    assert isinstance(panel.data_context, UserViewModel)
