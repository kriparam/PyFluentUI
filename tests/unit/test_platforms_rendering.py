"""Unit tests for cross-platform capabilities, rendering engine, materials, and vector icons."""

from __future__ import annotations

from pyfluentui.icons import IconRegistry, Symbol
from pyfluentui.platforms import detect_capabilities, get_platform, reset_platform_for_tests
from pyfluentui.platforms.linux import create_linux_platform
from pyfluentui.platforms.macos import create_macos_platform
from pyfluentui.platforms.windows import create_windows_platform
from pyfluentui.rendering import AnimationManager, DrawingContext, ImageRenderer, RenderTarget, Renderer
from pyfluentui.styling import (
    DARK_PALETTE,
    HIGH_CONTRAST_PALETTE,
    LIGHT_PALETTE,
    MaterialKind,
    SpacingScale,
    ThemeManager,
    ThemeMode,
    resolve_material,
)


def test_platform_capability_models_and_font_selection() -> None:
    win_p = create_windows_platform()
    lin_p = create_linux_platform()
    mac_p = create_macos_platform()

    assert win_p.capabilities.os_name == "windows"
    assert win_p.capabilities.native_blur is True
    assert lin_p.capabilities.os_name == "linux"
    assert mac_p.capabilities.os_name == "macos"

    # Font provider selects installed scalable font over missing font
    assert lin_p.font_provider.get_ui_font_family({"nimbus sans l", "fixed"}) == "nimbus sans l"
    assert lin_p.font_provider.get_mono_font_family({"nimbus mono l", "fixed"}) == "nimbus mono l"
    assert win_p.font_provider.get_ui_font_family({"Segoe UI", "Arial"}) == "Segoe UI"
    assert mac_p.font_provider.get_ui_font_family({"SF Pro Text", "Helvetica"}) == "SF Pro Text"

    caps = detect_capabilities()
    assert caps.os_name in {"windows", "linux", "macos"}
    assert get_platform() is not None
    reset_platform_for_tests(None)


def test_materials_spacing_and_high_contrast_theme() -> None:
    assert SpacingScale.SPACE_4 == 4.0
    assert SpacingScale.SPACE_48 == 48.0

    mica = resolve_material(MaterialKind.MICA, LIGHT_PALETTE)
    acrylic = resolve_material(MaterialKind.ACRYLIC, DARK_PALETTE)
    card = resolve_material(MaterialKind.CARD, LIGHT_PALETTE)
    assert mica.is_simulated is True
    assert acrylic.is_simulated is True
    assert card.fill == LIGHT_PALETTE.card_background

    ThemeManager.reset_for_tests()
    tm = ThemeManager.instance()
    tm.set_theme(ThemeMode.HIGH_CONTRAST)
    assert tm.palette.background == HIGH_CONTRAST_PALETTE.background
    assert tm.current_theme.is_dark is True
    ThemeManager.reset_for_tests()


def test_rendering_cache_drawing_context_and_animations() -> None:
    r = Renderer()
    obj = object()
    assert r.should_redraw(obj, ("Normal", 100, 32)) is True
    assert r.should_redraw(obj, ("Normal", 100, 32)) is False
    assert r.should_redraw(obj, ("PointerOver", 100, 32)) is True
    r.invalidate(obj)
    assert r.should_redraw(obj, ("PointerOver", 100, 32)) is True

    ctx = DrawingContext(RenderTarget(native=None, width=200, height=100), renderer=None)
    ctx.draw_rounded_rectangle(0, 0, 100, 40, radius=6, fill="#ffffff", outline="#cccccc")
    ctx.draw_text("Hello", 10, 10, 80, 20, color="#000000")
    ctx.draw_icon(Symbol.HOME, 4, 4, 16, "#005fb8")
    assert len(ctx.nodes) == 3

    cache = ImageRenderer(capacity=2)
    assert cache.get_or_put(("a",), lambda: 1) == 1
    assert cache.get_or_put(("b",), lambda: 2) == 2
    assert cache.get_or_put(("c",), lambda: 3) == 3
    assert ("a",) not in cache._cache

    frames: list[float] = []
    am = AnimationManager()
    am.start("test", duration_ms=50, on_frame=frames.append, scheduler=None)
    assert frames[-1] == 1.0


def test_vector_icon_registry() -> None:
    reg = IconRegistry.instance()
    assert len(reg.available_names()) >= 45
    assert reg.resolve(Symbol.HOME) is not None
    assert reg.resolve(Symbol.CODE) is not None
    assert reg.resolve(Symbol.SLIDERS) is not None
