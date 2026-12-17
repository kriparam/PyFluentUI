"""Centralized per-control Fluent Design geometry specifications and resolver."""

from __future__ import annotations

from dataclasses import dataclass

from pyfluentui.utilities.geometry import CornerRadius, Thickness


@dataclass(frozen=True, slots=True)
class ControlGeometrySpec:
    """Explicit WinUI 3-inspired geometry specification for an individual control family."""

    name: str
    default_height: float
    min_width: float
    corner_radius: CornerRadius
    border_thickness: Thickness
    padding: Thickness
    icon_size: float = 16.0
    icon_spacing: float = 8.0
    indicator_size: float = 20.0
    track_height: float = 4.0
    focus_stroke_thickness: float = 2.0


class GeometryResolver:
    """Registry resolving individual control geometry tokens (never a single universal shape)."""

    SPECS: dict[str, ControlGeometrySpec] = {
        "button": ControlGeometrySpec(
            name="button",
            default_height=32.0,
            min_width=32.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(11.0, 5.0, 11.0, 6.0),
            icon_size=16.0,
            icon_spacing=8.0,
        ),
        "hyperlink_button": ControlGeometrySpec(
            name="hyperlink_button",
            default_height=32.0,
            min_width=32.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(0.0),
            padding=Thickness(11.0, 5.0, 11.0, 6.0),
            icon_size=16.0,
            icon_spacing=6.0,
        ),
        "text_box": ControlGeometrySpec(
            name="text_box",
            default_height=32.0,
            min_width=180.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(10.0, 5.0, 10.0, 6.0),
            icon_size=12.0,
            icon_spacing=6.0,
        ),
        "password_box": ControlGeometrySpec(
            name="password_box",
            default_height=32.0,
            min_width=180.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(10.0, 5.0, 32.0, 6.0),
            icon_size=16.0,
            icon_spacing=6.0,
        ),
        "combo_box": ControlGeometrySpec(
            name="combo_box",
            default_height=32.0,
            min_width=120.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(11.0, 5.0, 32.0, 5.0),
            icon_size=10.0,
            icon_spacing=8.0,
        ),
        "check_box": ControlGeometrySpec(
            name="check_box",
            default_height=32.0,
            min_width=28.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(1.5),
            padding=Thickness(0.0, 4.0, 4.0, 4.0),
            indicator_size=20.0,
            icon_spacing=8.0,
        ),
        "radio_button": ControlGeometrySpec(
            name="radio_button",
            default_height=32.0,
            min_width=28.0,
            corner_radius=CornerRadius(10.0),
            border_thickness=Thickness(1.5),
            padding=Thickness(0.0, 4.0, 4.0, 4.0),
            indicator_size=20.0,
            icon_spacing=8.0,
        ),
        "toggle_switch": ControlGeometrySpec(
            name="toggle_switch",
            default_height=32.0,
            min_width=44.0,
            corner_radius=CornerRadius(10.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(0.0, 4.0, 4.0, 4.0),
            indicator_size=40.0,
            track_height=20.0,
            icon_spacing=12.0,
        ),
        "slider": ControlGeometrySpec(
            name="slider",
            default_height=32.0,
            min_width=120.0,
            corner_radius=CornerRadius(2.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(0.0),
            indicator_size=20.0,
            track_height=4.0,
        ),
        "progress_bar": ControlGeometrySpec(
            name="progress_bar",
            default_height=3.0,
            min_width=100.0,
            corner_radius=CornerRadius(1.5),
            border_thickness=Thickness(0.0),
            padding=Thickness(0.0),
            track_height=3.0,
        ),
        "progress_ring": ControlGeometrySpec(
            name="progress_ring",
            default_height=32.0,
            min_width=32.0,
            corner_radius=CornerRadius(16.0),
            border_thickness=Thickness(3.5),
            padding=Thickness(0.0),
            indicator_size=32.0,
        ),
        "navigation_item": ControlGeometrySpec(
            name="navigation_item",
            default_height=36.0,
            min_width=40.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(0.0),
            padding=Thickness(12.0, 6.0, 12.0, 6.0),
            icon_size=16.0,
            icon_spacing=14.0,
        ),
        "tab_item": ControlGeometrySpec(
            name="tab_item",
            default_height=38.0,
            min_width=120.0,
            corner_radius=CornerRadius(4.0, 4.0, 0.0, 0.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(12.0, 8.0, 10.0, 8.0),
            icon_size=14.0,
            icon_spacing=8.0,
        ),
        "content_dialog": ControlGeometrySpec(
            name="content_dialog",
            default_height=200.0,
            min_width=320.0,
            corner_radius=CornerRadius(8.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(24.0, 20.0, 24.0, 20.0),
        ),
        "flyout": ControlGeometrySpec(
            name="flyout",
            default_height=48.0,
            min_width=160.0,
            corner_radius=CornerRadius(8.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(12.0, 12.0, 12.0, 12.0),
        ),
        "menu_flyout": ControlGeometrySpec(
            name="menu_flyout",
            default_height=32.0,
            min_width=200.0,
            corner_radius=CornerRadius(6.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(12.0, 4.0, 12.0, 4.0),
            icon_size=16.0,
            icon_spacing=10.0,
        ),
        "tool_tip": ControlGeometrySpec(
            name="tool_tip",
            default_height=28.0,
            min_width=40.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(8.0, 5.0, 8.0, 5.0),
        ),
        "info_bar": ControlGeometrySpec(
            name="info_bar",
            default_height=48.0,
            min_width=200.0,
            corner_radius=CornerRadius(4.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(16.0, 12.0, 16.0, 12.0),
            icon_size=16.0,
            icon_spacing=12.0,
        ),
        "card": ControlGeometrySpec(
            name="card",
            default_height=48.0,
            min_width=80.0,
            corner_radius=CornerRadius(8.0),
            border_thickness=Thickness(1.0),
            padding=Thickness(16.0),
        ),
    }

    @classmethod
    def resolve(cls, control_key: str) -> ControlGeometrySpec:
        return cls.SPECS.get(control_key.lower(), cls.SPECS["button"])
