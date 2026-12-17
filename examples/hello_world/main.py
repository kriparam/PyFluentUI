"""Hello World example matching the PyFluentUI developer experience specification."""

from __future__ import annotations

from pyfluentui import Application, Window
from pyfluentui.controls import Button, TextBlock, TextBox
from pyfluentui.layout import StackPanel


class MainWindow(Window):
    """Minimal Hello World window demonstrating StackPanel, TextBlock, TextBox, and Button."""

    def __init__(self) -> None:
        super().__init__(
            title="PyFluentUI Application",
            width=1000,
            height=700,
        )

        self.panel = StackPanel(
            orientation="vertical",
            spacing=12,
            padding=24,
        )

        self.title_text = TextBlock(
            text="Welcome to PyFluentUI",
            font_size=28,
            font_weight="semibold",
        )

        self.name_input = TextBox(
            placeholder_text="Enter your name",
        )

        self.greeting_text = TextBlock(
            text="",
            font_size=16,
        )

        self.submit_button = Button(
            content="Submit",
            accent=True,
            on_click=self.submit,
        )

        self.panel.add_child(self.title_text)
        self.panel.add_child(self.name_input)
        self.panel.add_child(self.submit_button)
        self.panel.add_child(self.greeting_text)

        self.content = self.panel

    def submit(self) -> None:
        name = self.name_input.text.strip() or "World"
        self.greeting_text.text = f"Hello, {name}!"
        print(self.name_input.text)


if __name__ == "__main__":
    app = Application()
    app.run(MainWindow())
