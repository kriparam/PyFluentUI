"""Theme switching demonstration (Light, Dark, System)."""

from __future__ import annotations

from pyfluentui import Application, ThemeMode, Window
from pyfluentui.controls import Button, CheckBox, InfoBar, Slider, TextBlock, ToggleSwitch
from pyfluentui.layout import StackPanel


def create_theme_demo_window(app: Application) -> Window:
    win = Window(title="PyFluentUI Theme Demo", width=640, height=480)
    panel = StackPanel(spacing=14, padding=24)
    panel.add_child(TextBlock(text="Fluent Light & Dark Themes", font_size=24, font_weight="semibold"))
    panel.add_child(
        StackPanel(
            orientation="horizontal",
            spacing=8,
            children=[
                Button(content="Light", accent=True, on_click=lambda: app.set_theme(ThemeMode.LIGHT)),
                Button(content="Dark", on_click=lambda: app.set_theme(ThemeMode.DARK)),
                Button(content="System", on_click=lambda: app.set_theme(ThemeMode.SYSTEM)),
            ],
        )
    )
    panel.add_child(InfoBar(title="Live Theme", message="Switching themes updates every surface immediately."))
    panel.add_child(ToggleSwitch(header="Dark Mode", on_toggled=lambda s, _e: app.set_theme(ThemeMode.DARK if s.is_on else ThemeMode.LIGHT)))
    panel.add_child(CheckBox(content="Accent Highlight", is_checked=True))
    panel.add_child(Slider(header="Intensity", value=70))
    win.content = panel
    return win


if __name__ == "__main__":
    app = Application(theme_mode=ThemeMode.LIGHT)
    app.run(create_theme_demo_window(app))
