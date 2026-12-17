"""Modern Dashboard example using Grid, NavigationView, DataGrid, ProgressRing, and InfoBar."""

from __future__ import annotations

from pyfluentui import Application, ThemeMode, Window
from pyfluentui.controls import (
    Button,
    DataGrid,
    DataGridColumn,
    InfoBar,
    InfoBarSeverity,
    NavigationView,
    NavigationViewItem,
    ProgressBar,
    ProgressRing,
    TextBlock,
)
from pyfluentui.icons import Symbol
from pyfluentui.layout import ColumnDefinition, Grid, RowDefinition, ScrollViewer, StackPanel
from pyfluentui.styling import ThemeManager
from pyfluentui.utilities import CornerRadius


def metric_card(title: str, value: str, subtitle: str) -> StackPanel:
    palette = ThemeManager.instance().palette
    card = StackPanel(
        spacing=6,
        padding=16,
        background=palette.card_background,
        border_brush=palette.card_border,
        border_thickness=1,
        corner_radius=CornerRadius(8),
    )
    card.add_child(TextBlock(text=title, font_size=12, foreground=palette.text_secondary))
    card.add_child(TextBlock(text=value, font_size=26, font_weight="semibold"))
    card.add_child(TextBlock(text=subtitle, font_size=12, foreground=palette.system_success))
    return card


def create_dashboard_window() -> Window:
    win = Window(title="PyFluentUI Analytics Dashboard", width=1100, height=720)
    body = StackPanel(spacing=16, padding=20)
    body.add_child(InfoBar(title="System Healthy", message="All worker nodes operating normally.", severity=InfoBarSeverity.SUCCESS))

    kpi_grid = Grid(column_definitions=[ColumnDefinition("*"), ColumnDefinition("*"), ColumnDefinition("*")], column_spacing=12)
    kpi_grid.add_child(metric_card("Active Sessions", "1,428", "+12.4% vs last week"), row=0, column=0)
    kpi_grid.add_child(metric_card("Build Pass Rate", "99.4%", "40/40 checks green"), row=0, column=1)
    kpi_grid.add_child(metric_card("Avg Latency", "18 ms", "-3 ms improvement"), row=0, column=2)
    body.add_child(kpi_grid)

    status_row = StackPanel(orientation="horizontal", spacing=16)
    status_row.add_child(ProgressRing(is_active=True, is_indeterminate=False, value=82, width=40, height=40))
    status_row.add_child(ProgressBar(value=82, show_progress_text=True, width=280))
    status_row.add_child(Button(content="Export Report", accent=True))
    body.add_child(status_row)

    body.add_child(
        DataGrid(
            columns=[DataGridColumn("Service", "svc", 200), DataGridColumn("Region", "reg", 150), DataGridColumn("Uptime", "up", 120)],
            items_source=[
                {"svc": "Auth Gateway", "reg": "us-west", "up": "99.99%"},
                {"svc": "Layout Engine", "reg": "eu-central", "up": "100.0%"},
                {"svc": "Telemetry Sync", "reg": "ap-south", "up": "99.95%"},
            ],
        )
    )

    overview = NavigationViewItem("Overview", icon=Symbol.HOME, tag="overview")
    nav = NavigationView(
        pane_title="Telemetry Hub",
        header="Overview",
        menu_items=[overview, NavigationViewItem("Services", icon=Symbol.GRID, tag="services")],
        selected_item=overview,
        content=ScrollViewer(content=body),
    )
    win.content = nav
    return win


if __name__ == "__main__":
    app = Application(theme_mode=ThemeMode.LIGHT)
    app.run(create_dashboard_window())
