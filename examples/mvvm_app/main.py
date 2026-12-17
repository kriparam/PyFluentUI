"""MVVM application example with ViewModel, RelayCommand, and ObservableCollection."""

from __future__ import annotations

from pyfluentui import Application, Window
from pyfluentui.binding import Binding, BindingMode, ObservableCollection
from pyfluentui.controls import Button, ListView, TextBlock, TextBox
from pyfluentui.layout import StackPanel
from pyfluentui.mvvm import RelayCommand, ViewModel


class TaskViewModel(ViewModel):
    def __init__(self) -> None:
        super().__init__(title="Fluent Tasks")
        self._new_task = ""
        self.tasks = ObservableCollection(["Design Core Architecture", "Build Controls Gallery"])
        self.add_command = RelayCommand(
            execute=lambda _p: self._add_task(),
            can_execute=lambda _p: bool(self.new_task.strip()),
        )

    @property
    def new_task(self) -> str:
        return self._new_task

    @new_task.setter
    def new_task(self, value: str) -> None:
        if self.set_property("_new_task", value, "new_task"):
            self.add_command.notify_can_execute_changed()

    def _add_task(self) -> None:
        self.tasks.append(self.new_task.strip())
        self.new_task = ""


def create_mvvm_window() -> Window:
    vm = TaskViewModel()
    win = Window(title="MVVM Tasks App", width=680, height=520, data_context=vm)

    root = StackPanel(spacing=12, padding=24)
    root.add_child(TextBlock().bind("text", Binding("title")))
    row = StackPanel(orientation="horizontal", spacing=8)
    row.add_child(TextBox(placeholder_text="New task...", width=360).bind("text", Binding("new_task", mode=BindingMode.TWO_WAY)))
    row.add_child(Button(content="Add Task", accent=True, command=vm.add_command))
    root.add_child(row)
    root.add_child(ListView(items_source=vm.tasks, height=320))

    win.content = root
    return win


if __name__ == "__main__":
    Application().run(create_mvvm_window())
