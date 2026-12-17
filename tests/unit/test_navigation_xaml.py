"""Unit tests for NavigationFrame, NavigationService, Page lifecycle, and safe XAML parser."""

from __future__ import annotations

import pytest

from pyfluentui.binding import ObservableObject
from pyfluentui.controls import Button, TextBlock, TextBox
from pyfluentui.core import Window, XamlParseError
from pyfluentui.layout import Grid, StackPanel
from pyfluentui.navigation import NavigationFrame, NavigationService, Page
from pyfluentui.xaml import load_xaml


class HomePage(Page):
    def __init__(self) -> None:
        super().__init__(title="Home", content=TextBlock("Home Page"))
        self.events: list[str] = []

    def on_navigated_to(self, args) -> None:
        self.events.append(f"to:{args.navigation_mode}:{args.parameter}")
        super().on_navigated_to(args)

    def on_navigated_from(self, args) -> None:
        self.events.append(f"from:{args.navigation_mode}")
        super().on_navigated_from(args)


class DetailsPage(Page):
    def __init__(self) -> None:
        super().__init__(title="Details", content=TextBlock("Details Page"))


def test_navigation_frame_and_service() -> None:
    frame = NavigationFrame()
    svc = NavigationService(frame)
    svc.register_route("home", HomePage)
    svc.register_route("details", DetailsPage)

    svc.navigate("home", parameter=42)
    home = frame.content
    assert isinstance(home, HomePage)
    assert home.events == ["to:new:42"]
    assert svc.can_go_back is False

    svc.navigate("details")
    assert isinstance(frame.content, DetailsPage)
    assert svc.can_go_back is True
    assert "from:new" in home.events

    assert svc.go_back() is True
    assert frame.content is home
    assert svc.can_go_forward is True
    assert svc.go_forward() is True
    assert isinstance(frame.content, DetailsPage)


def test_safe_xaml_loader_and_security() -> None:
    class Controller(ObservableObject):
        def __init__(self) -> None:
            super().__init__()
            self._username = "initial"
            self.clicks = 0

        @property
        def username(self) -> str:
            return self._username

        @username.setter
        def username(self, v: str) -> None:
            self.set_property("_username", v, "username")

        def on_submit(self) -> None:
            self.clicks += 1

    ctrl = Controller()
    xml = """
    <Window Title="XAML App" Width="800" Height="600">
        <StackPanel Orientation="Vertical" Spacing="12" Padding="20">
            <TextBlock Name="heading" Text="Welcome" FontSize="24"/>
            <TextBox Name="input" Text="{Binding username, Mode=TwoWay}"/>
            <Grid>
                <Grid.RowDefinitions>
                    <RowDefinition Height="Auto"/>
                    <RowDefinition Height="*"/>
                </Grid.RowDefinitions>
                <Button Name="submit_btn" Content="Submit" Click="on_submit" Grid.Row="1"/>
            </Grid>
        </StackPanel>
    </Window>
    """
    win = load_xaml(xml, controller=ctrl)
    assert isinstance(win, Window)
    win.data_context = ctrl

    inp = win.find_name("input")
    btn = win.find_name("submit_btn")
    assert isinstance(inp, TextBox)
    assert isinstance(btn, Button)
    assert inp.text == "initial"

    inp.text = "updated"
    assert ctrl.username == "updated"

    btn.invoke_click()
    assert ctrl.clicks == 1
    assert Grid.get_row(btn) == 1

    # Security checks
    with pytest.raises(XamlParseError):
        load_xaml("<UnknownEvilWidget/>")

    with pytest.raises(XamlParseError):
        load_xaml("<!DOCTYPE foo [<!ENTITY xxe 'bad'>]><Window/>")
