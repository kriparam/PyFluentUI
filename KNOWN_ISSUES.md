# PyFluentUI — Known Issues

1. **Windows 10/11 & macOS Host Validation**: Platform adapters under `src/pyfluentui/platforms/windows/` and `src/pyfluentui/platforms/macos/` are verified by unit tests and interface contracts, but live GUI execution has only been performed on Ubuntu Linux X11 (`DISPLAY=:1`).
2. **X11 Tk Font Anti-Aliasing**: Miniconda's bundled Tk 8.6 on Linux uses core X11 XLFD fonts (`Nimbus Sans L`, `Nimbus Mono L`) without Xft subpixel anti-aliasing; Windows/macOS Tk builds use native OS text rasterizers.
3. **Simulated Backdrop Blur**: True Gaussian per-pixel Acrylic/Mica blur on arbitrary Canvas children is not supported in Tkinter; calibrated tinted layer materials are used outside Windows 11 DWM titlebar effects.
4. **Screen-Reader Bridge**: `PlatformAccessibility` currently exposes focus/keyboard navigation and High-Contrast theme support without native UIA/AT-SPI2/NSAccessibility COM/DBus bindings.
