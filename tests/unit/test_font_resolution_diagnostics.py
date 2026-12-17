"""Unit and live-Tk tests for font resolution diagnostics, weight mapping, fallback config, and fixed-font rejection."""

from __future__ import annotations

import logging
import os
import pytest

from pyfluentui.backend.tkinter_backend import TkinterBackend
from pyfluentui.platforms.common.interfaces import REJECTED_BITMAP_FONTS, pick_installed_font
from pyfluentui.styling import (
    FontDiagnostics,
    FontFallbackProvider,
    FontFamilyResolver,
    FontResourceManager,
    detect_tk_font_backend,
    get_font_metrics,
    make_tk_font,
    resolve_font_weight,
)


def test_pick_installed_font_rejects_bitmap_fixed_when_scalable_exists() -> None:
    chosen = pick_installed_font(["NonExistentFont", "Noto Sans"], {"fixed", "nimbus sans l"}, "Noto Sans")
    assert chosen.lower() not in REJECTED_BITMAP_FONTS
    assert chosen == "nimbus sans l"

    # Explicit request for "fixed" is never accepted while another non-fixed family exists
    chosen_fixed = pick_installed_font(["fixed", "clean"], {"fixed", "Nimbus Sans L"}, "Noto Sans")
    assert chosen_fixed == "Nimbus Sans L"

    # If literally only "fixed" exists, returns fallback candidate rather than "fixed"
    chosen_only_fixed = pick_installed_font(["Noto Sans", "Ubuntu"], {"fixed"}, "Noto Sans")
    assert chosen_only_fixed == "Noto Sans"


def test_font_resolver_rejects_fixed_and_emits_diagnostics() -> None:
    FontFamilyResolver.clear_cache()
    diag_store = FontDiagnostics.instance()
    diag_store.clear()

    resolved, diag = FontFamilyResolver.resolve_with_diagnostic(
        "fixed",
        available={"fixed", "Noto Sans", "Ubuntu"},
        platform_name="linux",
        size=14.0,
        weight="semibold",
    )
    assert resolved == "Noto Sans"
    assert diag.rejected_fixed is True
    assert diag.fallback_used is True
    assert diag.is_fixed_metric is False
    assert diag.requested_weight == "semibold"
    assert diag.resolved_weight == "bold"
    assert "fixed" in diag.warning.lower()

    # Standard missing font resolves via Linux chain and reports fallback
    resolved2, diag2 = FontFamilyResolver.resolve_with_diagnostic(
        "CompletelyMissingFont",
        available={"fixed", "Nimbus Sans L"},
        platform_name="linux",
        size=14.0,
        weight="normal",
    )
    assert resolved2 == "Nimbus Sans L"
    assert diag2.font_backend == "x11-xlfd"
    assert diag2.fallback_used is True
    assert diag2.is_fixed_metric is False


def test_configurable_platform_font_fallback_candidates() -> None:
    FontFamilyResolver.clear_cache()
    FontFallbackProvider.reset_platform_candidates()
    try:
        FontFallbackProvider.configure_platform_candidates(
            "linux",
            ui_candidates=["Ubuntu", "Noto Sans"],
            mono_candidates=["Ubuntu Mono", "DejaVu Sans Mono"],
        )
        assert FontFallbackProvider.get_ui_chain("linux") == ("Ubuntu", "Noto Sans")
        assert FontFallbackProvider.get_mono_chain("linux") == ("Ubuntu Mono", "DejaVu Sans Mono")

        resolved_ui = FontFamilyResolver.resolve(
            "Segoe UI",
            available={"Noto Sans", "Ubuntu"},
            platform_name="linux",
        )
        resolved_mono = FontFamilyResolver.resolve(
            "Consolas",
            available={"DejaVu Sans Mono", "Ubuntu Mono"},
            platform_name="linux",
        )
        assert resolved_ui == "Ubuntu"
        assert resolved_mono == "Ubuntu Mono"
    finally:
        FontFallbackProvider.reset_platform_candidates()
        FontFamilyResolver.clear_cache()


def test_regular_medium_semibold_bold_weights_and_make_tk_font() -> None:
    expected = {
        "regular": ("regular", "normal"),
        "normal": ("normal", "normal"),
        "medium": ("medium", "bold"),
        "semibold": ("semibold", "bold"),
        "bold": ("bold", "bold"),
    }
    for req, (exp_logical, exp_tk) in expected.items():
        logical, tk_w = resolve_font_weight(req)
        assert (logical, tk_w) == (exp_logical, exp_tk)
        fam, sz, font_w = make_tk_font("Segoe UI", 14.0, req)
        assert fam.lower() not in REJECTED_BITMAP_FONTS
        assert sz == -14
        assert font_w == exp_tk


def test_detect_tk_font_backend_classification() -> None:
    assert detect_tk_font_backend({"Noto Sans", "Ubuntu"}, platform_name="linux") == "xft/fontconfig"
    assert detect_tk_font_backend({"fixed", "nimbus sans l", "helvetica"}, platform_name="linux") == "x11-xlfd"
    assert detect_tk_font_backend(set(), platform_name="win32") == "native"
    assert detect_tk_font_backend(set(), platform_name="darwin") == "native"


@pytest.mark.skipif(
    os.name != "nt" and not os.environ.get("DISPLAY"),
    reason="No GUI display available",
)
def test_live_tkinter_font_resolution_metrics_and_no_fixed_fallback(caplog: pytest.LogCaptureFixture) -> None:
    FontFamilyResolver.clear_cache()
    FontDiagnostics.instance().clear()
    caplog.set_level(logging.DEBUG, logger="pyfluentui.typography")

    backend = TkinterBackend()
    try:
        from pyfluentui.core.window import Window

        win = Window(title="Font Diag Test", width=320, height=200)
        handle = backend.create_window(win, "Font Diag Test", 320, 200, is_primary=True)
        try:
            diag = backend.get_resolved_font_info("Segoe UI", 14.0, "normal")
            assert diag.actual_family.lower() != "fixed"
            assert diag.is_fixed_metric is False
            assert diag.linespace >= diag.ascent + diag.descent > 0

            # If running under Xft/Fontconfig on Linux, Noto Sans must resolve natively to Noto Sans
            if diag.font_backend == "xft/fontconfig":
                noto_diag = backend.get_resolved_font_info("Noto Sans", 14.0, "normal")
                assert noto_diag.actual_family.lower() == "noto sans"
                assert noto_diag.is_fixed_metric is False

            # Requesting a non-existent font on any Tk backend must never silently return "fixed"
            missing_diag = backend.get_resolved_font_info("NoSuchFont_PyFluentTest_XYZ", 14.0, "semibold")
            assert missing_diag.actual_family.lower() != "fixed"
            assert missing_diag.is_fixed_metric is False
            assert missing_diag.fallback_used is True

            # Verify Regular, Medium, SemiBold, and Bold all resolve and produce valid metrics
            for req_weight in ("regular", "medium", "semibold", "bold"):
                w_diag = backend.get_resolved_font_info("Segoe UI", 14.0, req_weight)
                assert w_diag.actual_family.lower() != "fixed"
                assert w_diag.requested_weight == req_weight
                assert w_diag.actual_weight in {"normal", "bold"}
                assert w_diag.linespace > 0

            # Measurement and font metrics use the same resolved family and positive dimensions
            measured = backend.measure_text("PyFluentUI", "Segoe UI", 14.0, "normal")
            metrics = get_font_metrics("Segoe UI", 14.0, "normal", backend=backend)
            assert measured.width > 0
            assert measured.height == pytest.approx(float(metrics.linespace), rel=0.05)

            # Diagnostics history & summary populated and logger captured diagnostics
            summary = FontDiagnostics.instance().summary()
            assert summary["total_resolutions"] >= 2
            assert FontDiagnostics.instance().latest() is not None
            assert any("Font resolved" in rec.message or "fixed" in rec.message.lower() for rec in caplog.records)
        finally:
            backend.close_window(handle)
    finally:
        FontFamilyResolver.clear_cache()
        FontResourceManager.instance().reset()
