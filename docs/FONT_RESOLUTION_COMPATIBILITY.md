# PyFluentUI — Conda and Tkinter Font Resolution Compatibility

## 1. Root Cause Investigation

Direct inspection of `tkinter.font`, `_tkinter`, and shared-library dependencies (`ldd`) across both Python environments on Ubuntu Linux revealed the exact cause of missing `Noto Sans` / `DejaVu Sans` fonts under Conda:

| Property | Environment A (`/home/robotics/miniconda3/bin/python`) | Environment B (`/usr/bin/python3` & `.venv`) |
|---|---|---|
| **Tk Version** | `8.6.15` (`x11`) | `8.6.14` (`x11`) |
| **`libtk8.6.so` Linkage** | `libX11.so.6` only (**NO `libXft.so.2`, NO `libfontconfig.so.1`, NO `libfreetype.so.6`**) | Linked with `libXft.so.2`, `libfontconfig.so.1`, `libfreetype.so.6`, `libXrender.so.1` |
| **Font Discovery Mechanism** | Legacy core X11 XLFD fonts (`52` families total) | Fontconfig + Xft (`333` families total) |
| **`Noto Sans` Lookup** | Absent from `families()`; requesting `"Noto Sans"` directly degrades inside Tk to `actual={'family': 'fixed', 'fixed': 1}` | Present in `families()`; `actual={'family': 'Noto Sans', 'fixed': 0}` (`ascent=15, descent=5, linespace=20`) |
| **`Segoe UI` Request** | Rejected by XLFD -> resolves via PyFluentUI `FontFamilyResolver` to `"nimbus sans l"` (`fixed: 0`) | Resolves via PyFluentUI `FontFamilyResolver` / Fontconfig to `"Noto Sans"` (`fixed: 0`) |

**Key Conclusion:** No Fontconfig environment variable (`FONTCONFIG_PATH`, `FONTCONFIG_FILE`, etc.) can make Environment A's Conda `libtk8.6.so` discover `Noto Sans` because Conda's `tk` package was compiled without `--enable-xft`. Switching primary Linux visual development/testing to a system Python virtual environment (`/usr/bin/python3 -m venv .venv`) provides full Xft + Fontconfig anti-aliased `Noto Sans` rendering without modifying system fonts or hardcoding any Python interpreter path inside PyFluentUI.

---

## 2. Safeguards Implemented in PyFluentUI

1. **Strict Rejection of Bitmap `fixed` Font (`REJECTED_BITMAP_FONTS`)**:
   - Implemented in `src/pyfluentui/platforms/common/interfaces.py` (`pick_installed_font`), `src/pyfluentui/styling/typography.py` (`FontFamilyResolver`), and `src/pyfluentui/backend/tkinter_backend.py` (`TkinterBackend._get_font`).
   - PyFluentUI never silently accepts `"fixed"`, `"cursor"`, `"clean"`, or `"terminal"` as a primary UI fallback. Both static candidate resolution and live Tk `.actual()` / `.metrics("fixed")` probes reject `"fixed"` and fall through the platform fallback chain (`Noto Sans` -> `Ubuntu` -> `DejaVu Sans` -> `Liberation Sans` -> `Nimbus Sans L`).
2. **Linux Candidate Priority (`LinuxFontProvider` & `FontFallbackProvider`)**:
   - Prioritizes `"Noto Sans"` on Xft/Fontconfig systems and cleanly falls back to `"nimbus sans l"` (proportional `'fixed': 0`) on X11 XLFD-only runtimes such as default Miniconda Tk.
3. **Configurable Per-Platform Fallback Chains**:
   - Applications can customize platform fallback order via `FontFallbackProvider.configure_platform_candidates(platform_name, ui_candidates=..., mono_candidates=...)` and `FontFamilyResolver.configure_preferred_fonts(...)`.
4. **Structured Font Resolution Diagnostics (`FontDiagnostics` & `FontResolutionDiagnostic`)**:
   - Every resolution records and logs (`pyfluentui.typography` logger): `requested_family`, `resolved_family`, `actual_family`, `requested_weight`, `resolved_weight`, `actual_weight`, `size_px`, `ascent`, `descent`, `linespace`, `is_fixed_metric`, `fallback_used`, `rejected_fixed`, and `font_backend` (`"xft/fontconfig"`, `"x11-xlfd"`, `"native"`).
5. **Single Source of Truth Between Measurement and Rendering**:
   - `TkinterBackend.measure_text()` and `CanvasRenderer.draw_text_aligned()` resolve through `make_tk_font()` + `FontFamilyResolver._runtime_verified_map`, ensuring a runtime-verified non-`fixed` family is shared identically by layout measurement and canvas drawing.
6. **Weights Support (`Regular`, `Medium`, `SemiBold`, `Bold`)**:
   - `resolve_font_weight()` preserves logical weight names in diagnostics while mapping consistently to Tk's `normal` and `bold` weights without Tcl errors.
7. **Gallery Live Font Reporting**:
   - `ControlInspectorPanel` and the **Typography & Spacing** page report live resolved `actual_family`, `requested_weight -> actual_weight`, and active `font_backend`.

---

## 3. Recommended Linux Development Environment Setup

```bash
/usr/bin/python3 -m venv .venv
.venv/bin/pip install -e ".[imaging,dev]"
.venv/bin/python -m pytest -v
.venv/bin/python examples/controls_gallery/main.py
```

Both `.venv` (system Python + Tk Xft/Fontconfig) and Conda Python remain fully supported cleanly without any hardcoded interpreter assumptions.
