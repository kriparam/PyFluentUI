# PyFluentUI — Cross-Platform Guide

Platform integrations live exclusively under `src/pyfluentui/platforms/`:
- `platforms/common/` — `PlatformCapabilities`, abstract interfaces (`PlatformWindow`, `PlatformDispatcher`, `PlatformClipboard`, `PlatformFileDialog`, `PlatformSystemTheme`, `PlatformFontProvider`, `PlatformDpiProvider`, `PlatformAccessibility`, `PlatformWindowEffects`, `PlatformInputProvider`), and Tkinter clipboard/file-dialog adapters.
- `platforms/windows/` — Optional `ctypes` DPI awareness, `winreg` theme/reduced-motion detection, DWM dark titlebar & Mica/Acrylic attributes.
- `platforms/linux/` — `gsettings`/`GTK_THEME` dark-mode & reduced-motion detection, scalable X11/Tk font probing (`Nimbus Sans L`, `Noto Sans`, `DejaVu Sans`, `Liberation Sans`), and `Button-4`/`Button-5` scroll normalization.
- `platforms/macos/` — `defaults read -g AppleInterfaceStyle` dark-mode detection and `SF Pro Text`/`Helvetica Neue` font fallback.

## Future Web & Mobile Backends
To target browser (WASM/WebCanvas), Android, or iOS in a future milestone, implement a concrete `Backend` + `DrawingContext` renderer (e.g., HTML5 Canvas/DOM, Skia/Android Canvas, or CoreGraphics/Metal) and matching `PlatformProvider` without changing `core/`, `layout/`, `binding/`, or `mvvm/`. Tkinter itself does not support browser or mobile execution.
