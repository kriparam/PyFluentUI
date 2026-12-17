"""Unit tests for all PyFluentUI layout panels."""

from __future__ import annotations

from pyfluentui.core import FrameworkElement
from pyfluentui.layout import (
    Canvas,
    ColumnDefinition,
    DockPanel,
    Grid,
    RelativePanel,
    RowDefinition,
    ScrollViewer,
    StackPanel,
    Viewbox,
    WrapPanel,
)
from pyfluentui.utilities import Dock, Orientation, Rect, Size, Stretch, Visibility


def test_stack_panel_vertical_and_horizontal() -> None:
    sp = StackPanel(orientation=Orientation.VERTICAL, spacing=10, padding=12)
    a = FrameworkElement(height=30)
    b = FrameworkElement(height=40)
    c = FrameworkElement(height=50, visibility=Visibility.COLLAPSED)
    sp.add_child(a)
    sp.add_child(b)
    sp.add_child(c)

    desired = sp.measure(Size(300, 400))
    # padding 24 + 30 + 10 + 40 = 104
    assert desired.height == 104.0

    sp.arrange(Rect(0, 0, 300, 400))
    assert a.layout_rect == Rect(12.0, 12.0, 276.0, 30.0)
    assert b.layout_rect == Rect(12.0, 52.0, 276.0, 40.0)
    assert c.actual_height == 0.0


def test_grid_auto_pixel_star_and_spans() -> None:
    grid = Grid(
        row_definitions=[RowDefinition("Auto"), RowDefinition("*")],
        column_definitions=[ColumnDefinition(100), ColumnDefinition("*"), ColumnDefinition("2*")],
        row_spacing=10,
        column_spacing=10,
    )
    header = FrameworkElement(height=40)
    sidebar = FrameworkElement()
    main = FrameworkElement()

    grid.add_child(header, row=0, column=0, column_span=3)
    grid.add_child(sidebar, row=1, column=0)
    grid.add_child(main, row=1, column=1, column_span=2)

    grid.measure(Size(420, 300))
    grid.arrange(Rect(0, 0, 420, 300))

    # Width = 420; col_spacing = 20; col0 = 100 -> remaining 300 split 1*:2* = 100, 200
    assert header.layout_rect == Rect(0.0, 0.0, 420.0, 40.0)
    assert sidebar.layout_rect == Rect(0.0, 50.0, 100.0, 250.0)
    assert main.layout_rect == Rect(110.0, 50.0, 310.0, 250.0)


def test_canvas_left_top_right_bottom() -> None:
    canvas = Canvas()
    el1 = FrameworkElement(width=50, height=20)
    el2 = FrameworkElement(width=60, height=30)
    canvas.add_child(el1, left=15, top=25)
    canvas.add_child(el2, right=10, bottom=10)

    canvas.measure(Size(200, 100))
    canvas.arrange(Rect(0, 0, 200, 100))

    assert el1.layout_rect == Rect(15.0, 25.0, 50.0, 20.0)
    assert el2.layout_rect == Rect(130.0, 60.0, 60.0, 30.0)


def test_wrap_panel_wrapping() -> None:
    wp = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=10, line_spacing=8)
    items = [FrameworkElement(width=60, height=20) for _ in range(4)]
    for item in items:
        wp.add_child(item)

    # Width 150 fits 2 items per line (60 + 10 + 60 = 130 <= 150; 3rd would exceed)
    desired = wp.measure(Size(150, 300))
    assert desired.height == 48.0  # 20 + 8 + 20

    wp.arrange(Rect(0, 0, 150, 300))
    assert items[0].layout_rect == Rect(0.0, 0.0, 60.0, 20.0)
    assert items[1].layout_rect == Rect(70.0, 0.0, 60.0, 20.0)
    assert items[2].layout_rect == Rect(0.0, 28.0, 60.0, 20.0)


def test_dock_panel() -> None:
    dp = DockPanel(last_child_fill=True)
    top = FrameworkElement(height=40)
    left = FrameworkElement(width=80)
    body = FrameworkElement()

    dp.add_child(top, dock=Dock.TOP)
    dp.add_child(left, dock=Dock.LEFT)
    dp.add_child(body)

    dp.measure(Size(400, 300))
    dp.arrange(Rect(0, 0, 400, 300))

    assert top.layout_rect == Rect(0.0, 0.0, 400.0, 40.0)
    assert left.layout_rect == Rect(0.0, 40.0, 80.0, 260.0)
    assert body.layout_rect == Rect(80.0, 40.0, 320.0, 260.0)


def test_relative_panel() -> None:
    rp = RelativePanel()
    a = FrameworkElement(name="a", width=80, height=30)
    b = FrameworkElement(name="b", width=100, height=30)
    RelativePanel.set_align_left_with_panel(a, True)
    RelativePanel.set_right_of(b, a)
    rp.add_child(a)
    rp.add_child(b)

    rp.measure(Size(300, 200))
    rp.arrange(Rect(0, 0, 300, 200))

    assert a.layout_rect == Rect(0.0, 0.0, 80.0, 30.0)
    assert b.layout_rect == Rect(80.0, 0.0, 100.0, 30.0)


def test_scroll_viewer_and_viewbox() -> None:
    inner = FrameworkElement(width=200, height=800)
    sv = ScrollViewer(content=inner)
    sv.measure(Size(200, 300))
    sv.arrange(Rect(0, 0, 200, 300))
    assert sv.scrollable_height == 500.0

    sv.scroll_to_vertical_offset(120)
    sv.arrange(Rect(0, 0, 200, 300))
    assert inner.layout_rect.y == -120.0

    child = FrameworkElement(width=100, height=50)
    vb = Viewbox(child=child, stretch=Stretch.UNIFORM)
    vb.measure(Size(400, 400))
    vb.arrange(Rect(0, 0, 400, 400))
    assert child.layout_rect == Rect(0.0, 100.0, 400.0, 200.0)
