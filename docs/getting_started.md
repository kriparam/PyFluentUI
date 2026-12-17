# Getting Started & Installation Guide

## Installation

PyFluentUI requires **Python 3.12+** with Tkinter (`tkinter` standard library module).

```bash
pip install -e .
```

Optional extras:
- `pip install -e ".[imaging]"` — Pillow for high-quality image resampling (`JPEG`, `WEBP`, etc.)
- `pip install -e ".[webview]"` — `pywebview` for native WebView2 window integration
- `pip install -e ".[dev]"` — `pytest` and test coverage tools

## First Application

```python
from pyfluentui import Application, Window
from pyfluentui.controls import Button, TextBlock, TextBox
from pyfluentui.layout import StackPanel


class MainWindow(Window):
    def __init__(self) -> None:
        super().__init__(title="PyFluentUI Application", width=1000, height=700)

        self.panel = StackPanel(orientation="vertical", spacing=12, padding=24)
        self.title_text = TextBlock(
            text="Welcome to PyFluentUI",
            font_size=28,
            font_weight="semibold",
        )
        self.name_input = TextBox(placeholder_text="Enter your name")
        self.submit_button = Button(content="Submit", accent=True, on_click=self.submit)

        self.panel.add_child(self.title_text)
        self.panel.add_child(self.name_input)
        self.panel.add_child(self.submit_button)
        self.content = self.panel

    def submit(self) -> None:
        print(self.name_input.text)


if __name__ == "__main__":
    app = Application()
    app.run(MainWindow())
```

## Running Examples

```bash
python examples/hello_world/main.py
python examples/controls_gallery/main.py
python examples/dashboard/main.py
```
