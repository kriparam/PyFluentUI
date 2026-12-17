"""Unit tests for themes, resource dictionaries, styles, and color tokens."""

from __future__ import annotations

from pyfluentui.core import Control
from pyfluentui.styling import (
    LIGHT_PALETTE,
    DARK_PALETTE,
    ResourceDictionary,
    SolidColorBrush,
    Style,
    ThemeManager,
    ThemeMode,
)


def test_theme_manager_switching() -> None:
    ThemeManager.reset_for_tests()
    tm = ThemeManager.instance()
    assert tm.current_theme.is_dark is False
    assert tm.palette.background == LIGHT_PALETTE.background

    events: list[bool] = []
    tm.theme_changed += lambda _s, e: events.append(e.new_theme.is_dark)

    tm.set_theme(ThemeMode.DARK)
    assert tm.current_theme.is_dark is True
    assert tm.palette.background == DARK_PALETTE.background
    assert events == [True]


def test_resource_dictionary_merged_and_element_lookup() -> None:
    ThemeManager.reset_for_tests()
    base = ResourceDictionary({"PrimaryBrush": SolidColorBrush("#112233")})
    override = ResourceDictionary({"PrimaryBrush": SolidColorBrush("#445566"), "Secondary": "#778899"})
    base.merged_dictionaries.append(override)

    # Local key wins over merged
    assert base["PrimaryBrush"] == SolidColorBrush("#112233")
    assert base["Secondary"] == "#778899"

    parent = Control()
    parent.resources["BrandAccent"] = "#00aaff"
    child = Control()
    child.set_parent(parent)

    assert child.try_find_resource("BrandAccent") == "#00aaff"
    assert child.try_find_resource("Accent") == LIGHT_PALETTE.accent


def test_style_based_on_inheritance() -> None:
    base_style = Style(Control, {"FontSize": 16.0, "Foreground": "#111111"})
    derived = Style(Control, {"FontWeight": "bold"}, based_on=base_style)

    ctrl = Control(style=derived)
    assert ctrl.font_size == 16.0
    assert ctrl.font_weight == "bold"
    assert ctrl.foreground == SolidColorBrush("#111111")
