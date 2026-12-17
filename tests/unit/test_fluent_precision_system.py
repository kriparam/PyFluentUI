"""Precision unit tests for Typography, Geometry, Templates, DPI scaling, and Control Inspector."""

from __future__ import annotations

from pyfluentui.backend.backend import MockBackend
from pyfluentui.backend.canvas_renderer import CanvasRenderer, rounded_rect_points
from pyfluentui.controls import (
    Button,
    CheckBox,
    ComboBox,
    PasswordBox,
    ProgressBar,
    ProgressRing,
    RadioButton,
    Slider,
    TextBox,
    ToggleSwitch,
)
from pyfluentui.core import Control, VisualState
from pyfluentui.styling import (
    ControlStyle,
    ControlTypography,
    FontFallbackProvider,
    FontFamilyResolver,
    FontResourceManager,
    GeometryResolver,
    StyleResolver,
    ThemeManager,
    ThemeMode,
    ThemeResourceResolver,
    TypographyRamp,
    TypographyTokenResolver,
    VisualStateManager,
    get_font_metrics,
)
from pyfluentui.utilities.dpi import DpiScaleContext, get_dpi_context, set_dpi_scale_factor
from pyfluentui.utilities.geometry import CornerRadius, Rect, Size


def test_font_fallback_and_resolver_per_platform() -> None:
    FontFamilyResolver.clear_cache()
    assert FontFamilyResolver.resolve("Segoe UI", available={"Segoe UI", "Arial"}, platform_name="win32") == "Segoe UI"
    assert FontFamilyResolver.resolve("Segoe UI", available={"Noto Sans", "Ubuntu"}, platform_name="linux") == "Noto Sans"
    assert FontFamilyResolver.resolve("Segoe UI", available={"SF Pro Text", "Helvetica Neue"}, platform_name="darwin") == "SF Pro Text"
    assert FontFamilyResolver.resolve("Consolas", available={"DejaVu Sans Mono", "Ubuntu"}, platform_name="linux") == "DejaVu Sans Mono"
    assert "Cascadia Mono" in FontFallbackProvider.get_mono_chain("win32")

    mgr = FontResourceManager.instance()
    mgr.register_font("dialog_title", "Ubuntu")
    resolved = TypographyTokenResolver.resolve("dialog_title")
    assert resolved.font_size == 20.0
    assert resolved.font_weight == "semibold"
    mgr.reset()


def test_control_typography_and_font_metrics() -> None:
    tt = TypographyTokenResolver.resolve("tool_tip")
    dlg = TypographyTokenResolver.resolve("dialog_title")
    nav = TypographyTokenResolver.resolve("navigation_item")
    btn = TypographyTokenResolver.resolve("button")
    assert tt.font_size == 12.0
    assert dlg.font_size == 20.0 and dlg.font_weight == "semibold"
    assert nav.font_size == 14.0
    assert btn.font_size == 14.0
    assert "Body" in TypographyRamp.ALL and "tool_tip" in ControlTypography.ROLES

    metrics = get_font_metrics("Segoe UI", 14.0, "normal")
    assert metrics.linespace >= metrics.ascent + metrics.descent
    assert isinstance(metrics.optical_center_offset, float)


def test_per_control_geometry_distinctness_and_templates() -> None:
    g_btn = GeometryResolver.resolve("button")
    g_chk = GeometryResolver.resolve("check_box")
    g_rad = GeometryResolver.resolve("radio_button")
    g_sw = GeometryResolver.resolve("toggle_switch")
    g_pb = GeometryResolver.resolve("progress_bar")
    g_dlg = GeometryResolver.resolve("content_dialog")
    g_tab = GeometryResolver.resolve("tab_item")

    assert g_btn.default_height == 32.0 and g_btn.corner_radius.top_left == 4.0
    assert g_chk.indicator_size == 20.0 and g_chk.border_thickness.left == 1.5
    assert g_rad.corner_radius.top_left == 10.0 and g_rad.indicator_size == 20.0
    assert g_sw.indicator_size == 40.0 and g_sw.track_height == 20.0
    assert g_pb.track_height == 3.0 and g_pb.corner_radius.top_left == 1.5
    assert g_dlg.corner_radius.top_left == 8.0 and g_dlg.padding.left == 24.0
    assert g_tab.corner_radius.top_left == 4.0 and g_tab.corner_radius.bottom_left == 0.0

    b = Button(content="OK")
    style = StyleResolver.resolve(b, "button")
    assert isinstance(style, ControlStyle)
    assert style.geometry == g_btn
    ThemeManager.instance().set_theme(ThemeMode.DARK)
    fg = ThemeResourceResolver.resolve_color(b, "text_primary")
    assert fg == ThemeManager.instance().palette.text_primary
    ThemeManager.instance().set_theme(ThemeMode.LIGHT)


def test_dpi_scale_context_and_canvas_bounds_precision() -> None:
    ctx = DpiScaleContext(1.5)
    assert ctx.to_physical(32.0) == 48
    assert ctx.to_logical(48.0) == 32.0
    assert ctx.scale_thickness(1.0) == 2.0
    set_dpi_scale_factor(1.25)
    assert get_dpi_context().scale_factor == 1.25
    set_dpi_scale_factor(1.0)

    pts = rounded_rect_points(0.0, 0.0, 99.0, 31.0, CornerRadius(4.0), steps=16)
    assert len(pts) > 16
    assert max(pts[0::2]) <= 99.0 and max(pts[1::2]) <= 31.0

    class FakeCanvas:
        def __init__(self) -> None:
            self.calls: list[tuple[str, tuple[float, ...]]] = []

        def delete(self, _tag: str) -> None:
            pass

        def configure(self, **_kw) -> None:
            pass

        def create_polygon(self, pts_arg, **_kw) -> int:
            self.calls.append(("poly", tuple(pts_arg)))
            return 1

        def create_line(self, *coords, **_kw) -> int:
            self.calls.append(("line", tuple(float(c) for c in coords)))
            return 2

    fc = FakeCanvas()
    CanvasRenderer().draw_fluent_surface(
        fc, width=120.0, height=32.0, fill="#FFFFFF", border_color="#CCCCCC",
        elevation_bottom_color="#AAAAAA", is_focused=True, focus_stroke_color="#000000",
    )
    # Every drawn x coordinate stays strictly within usable_w = 119.0, y within 31.0
    for _kind, coords in fc.calls:
        assert max(coords[0::2]) <= 119.0
        assert max(coords[1::2]) <= 31.0


def test_visual_state_manager_and_gallery_inspector() -> None:
    from examples.controls_gallery.components import ControlInspectorPanel

    tb = TextBox(text="Hello", validation_state="error", error_message="Bad")
    tb._set_focus_state(True, reason="programmatic")
    states = VisualStateManager.get_active_states(tb)
    assert "Focused" in states and "Error" in states

    btn = Button(content="Inspect Me", accent=True)
    btn.measure(Size(300, 100))
    btn.arrange(Rect(0, 0, 120, 32))
    inspector = ControlInspectorPanel(btn)
    assert "14px" in inspector._value_blocks["font"].text
    assert "120.0 x 32.0 px" == inspector._value_blocks["bounds"].text
    assert "4, 4, 4, 4" in inspector._value_blocks["radius"].text
    assert isinstance(CheckBox(), Control)
    assert isinstance(RadioButton(), Control)
    assert isinstance(ToggleSwitch(), Control)
    assert isinstance(Slider(), Control)
    assert isinstance(ProgressBar(), Control)
    assert isinstance(ProgressRing(), Control)
    assert isinstance(ComboBox(), Control)
    assert isinstance(PasswordBox(), Control)
    _ = MockBackend()
