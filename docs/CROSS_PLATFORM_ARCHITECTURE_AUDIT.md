# PyFluentUI — Cross-Platform Architecture Audit

## 1. Current State & Platform Dependencies
Inspecting the existing codebase (`src/pyfluentui/`):
- `utilities/dpi.py` mixes Windows `ctypes` calls (`SetProcessDpiAwareness`, `DwmSetWindowAttribute`, `winreg`) with generic font selection (`get_system_font_family`).
- `backend/tkinter_backend.py` directly imports `apply_windows_titlebar_theme` and `enable_high_dpi_awareness` from `utilities/dpi.py`, and hardcodes a `tk.call("tk", "windowingsystem") == "win32"` check in tooltip font setup.
- Several controls (`menu_flyout.py`, `content_dialog.py`, `teaching_tip.py`, `controls_gallery/main.py`) hardcoded `"Ubuntu"` or `"Consolas"` font strings instead of querying a `PlatformFontProvider`.
- Mousewheel bindings (`<MouseWheel>` vs `<Button-4>`/`<Button-5>`) work across X11/Win32/macOS, though clipboard, file dialogs, reduced-motion detection, and window effects are not yet abstracted behind platform interfaces.

## 2. Target Cross-Platform Architecture (`pyfluentui/platforms/`)
Introduce a clean capability-driven platform layer:
- `platforms/common/`:
  - `PlatformCapabilities` dataclass (`native_titlebar_theme`, `window_transparency`, `native_blur`, `system_theme_detection`, `high_dpi`, `native_file_dialog`, `clipboard`, `accessibility_api`, `reduced_motion`).
  - Abstract interfaces: `PlatformWindow`, `PlatformDispatcher`, `PlatformClipboard`, `PlatformFileDialog`, `PlatformSystemTheme`, `PlatformFontProvider`, `PlatformDpiProvider`, `PlatformAccessibility`, `PlatformWindowEffects`, `PlatformInputProvider`.
  - `PlatformProvider` / `get_platform()` selecting backend via `sys.platform` and capability probing.
- `platforms/windows/`: `ctypes` DPI awareness, `winreg` `AppsUseLightTheme` detection, DWM dark titlebar & Mica/Acrylic attribute hooks (all guarded inside the Windows module).
- `platforms/linux/`: X11/GTK/GNOME `gsettings` color-scheme & reduced-motion detection (safe subprocess/env fallback), scalable X11/Tk font probing (`Nimbus Sans L`, `Noto Sans`, `DejaVu Sans`, `Liberation Sans`), and `Button-4`/`Button-5` scroll semantics.
- `platforms/macos/`: `NSAppearance` / `defaults read -g AppleInterfaceStyle` dark-mode detection, `SF Pro Text` / `Helvetica Neue` font fallback, and macOS Tk window attributes.

## 3. Honest Platform Verification Policy
- PyFluentUI core never imports Windows, Linux, or macOS modules unconditionally.
- **Verified on this machine**: Linux X11 (`DISPLAY=:1`, Python 3.13.13, Tk 8.6).
- **Windows and macOS**: Platform adapters and capability fallbacks will be unit-tested via mocks/capability contracts, and explicitly documented as untested on live Windows/macOS hosts until executed on those OSes.
