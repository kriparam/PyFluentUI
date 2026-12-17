"""Multi-page Navigation example using NavigationFrame, Page, and NavigationService."""

from __future__ import annotations

from pyfluentui import Application, Window
from pyfluentui.controls import BreadcrumbBar, Button, TextBlock
from pyfluentui.layout import StackPanel
from pyfluentui.navigation import NavigationEventArgs, NavigationFrame, NavigationService, Page


class HomePage(Page):
    def __init__(self, nav: NavigationService) -> None:
        panel = StackPanel(spacing=12, padding=24)
        panel.add_child(TextBlock(text="Home Page", font_size=24, font_weight="semibold"))
        panel.add_child(TextBlock(text="Navigate to Details with parameter passing."))
        panel.add_child(Button(content="Go to Details", accent=True, on_click=lambda: nav.navigate("details", parameter="Item #42")))
        super().__init__(title="Home", content=panel)


class DetailsPage(Page):
    def __init__(self, nav: NavigationService) -> None:
        self._info = TextBlock(text="")
        panel = StackPanel(spacing=12, padding=24)
        panel.add_child(TextBlock(text="Details Page", font_size=24, font_weight="semibold"))
        panel.add_child(self._info)
        panel.add_child(Button(content="Back", on_click=nav.go_back))
        super().__init__(title="Details", content=panel)

    def on_navigated_to(self, args: NavigationEventArgs) -> None:
        self._info.text = f"Received parameter: {args.parameter!r}"
        super().on_navigated_to(args)


def create_app_window() -> Window:
    win = Window(title="Navigation App Example", width=760, height=500)
    frame = NavigationFrame()
    nav = NavigationService(frame)
    nav.register_route("home", lambda: HomePage(nav))  # type: ignore[arg-type]
    nav.register_route("details", lambda: DetailsPage(nav))  # type: ignore[arg-type]

    breadcrumb = BreadcrumbBar(items_source=["Home"])
    frame.navigated += lambda _s, e: setattr(
        breadcrumb, "items_source", ["Home"] if isinstance(e.content, HomePage) else ["Home", "Details"]
    )

    root = StackPanel(spacing=8, padding=12)
    root.add_child(breadcrumb)
    root.add_child(frame)
    nav.navigate("home")
    win.content = root
    return win


if __name__ == "__main__":
    Application().run(create_app_window())
