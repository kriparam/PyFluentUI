"""Two-way data binding example using ObservableObject and Converters."""

from __future__ import annotations

from pyfluentui import Application, Window
from pyfluentui.binding import Binding, BindingMode, ObservableObject, StringFormatConverter
from pyfluentui.controls import Slider, TextBlock, TextBox
from pyfluentui.layout import StackPanel


class ProfileModel(ObservableObject):
    def __init__(self) -> None:
        super().__init__()
        self._name = "Ada Lovelace"
        self._score = 85.0

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self.set_property("_name", value, "name")

    @property
    def score(self) -> float:
        return self._score

    @score.setter
    def score(self, value: float) -> None:
        self.set_property("_score", float(value), "score")


def create_binding_window() -> Window:
    win = Window(title="Data Binding Example", width=640, height=400)
    model = ProfileModel()
    root = StackPanel(spacing=12, padding=24, data_context=model)

    root.add_child(TextBlock(text="Two-Way Binding Demo", font_size=22, font_weight="semibold"))
    root.add_child(TextBox(header="Name").bind("text", Binding("name", mode=BindingMode.TWO_WAY)))
    root.add_child(TextBlock().bind("text", Binding("name", converter=StringFormatConverter("Live Greeting: Hello, {}!"))))
    root.add_child(Slider(header="Score", minimum=0, maximum=100).bind("value", Binding("score", mode=BindingMode.TWO_WAY)))
    root.add_child(TextBlock().bind("text", Binding("score", converter=StringFormatConverter("Score: {:.0f}%"))))

    win.content = root
    return win


if __name__ == "__main__":
    Application().run(create_binding_window())
