# PyFluentUI

**PyFluentUI** is a reusable, extensible Python desktop UI framework inspired by **Microsoft WinUI 3** and **Fluent Design**, built on Python 3.12+ and Tkinter.

> **Disclosure:** PyFluentUI is *inspired by* Microsoft WinUI 3 and reproduces its developer experience, component hierarchy, dependency property system, two-pass layout engine, data binding, MVVM support, and Fluent Design aesthetic on Tkinter. It is not Microsoft WinUI 3 or a wrapper over the Windows App SDK. See [TECHNICAL_LIMITATIONS.md](TECHNICAL_LIMITATIONS.md) and [docs/PLATFORM_CAPABILITIES.md](docs/PLATFORM_CAPABILITIES.md).

## Supported Platforms

| OS | Status | Notes |
|---|---|---|
| **Linux (X11 / Tk 8.6)** | **Tested & Verified** | Verified interactively & via 58 automated tests on Ubuntu X11 (`DISPLAY=:1`). |
| **Windows 10 / 11** | Adapter implemented; not yet run on a Windows host | Includes optional `ctypes` DPI, DWM dark titlebar/Mica, and `winreg` theme detection in `platforms/windows/`. |
| **macOS** | Adapter implemented; not yet run on a macOS host | Includes `AppleInterfaceStyle` dark-mode detection and `SF Pro`/`Helvetica Neue` font resolution in `platforms/macos/`. |

## Key Capabilities

- **WinUI 3 Gallery-Inspired Controls Gallery**: Searchable grouped `NavigationView` with Back navigation, Hero Home Page with Favorites/Recent/Quick Links, 17 category/control pages, interactive `PropertyExplorer` (sliders, color chips, Reset), scrollable syntax-highlighted `CodeViewer`, responsive `< 680px` stacking, and live theme switching.
- **Custom Rendering Engine (`rendering/` & `CanvasRenderer`)**: Retained `RenderNode` / `DrawingContext`, render signature caching, soft elevation shadows, 12-step rounded rectangles, pixel-exact DIP font sizing, and 49 geometric 24x24 vector icons (`icons/`).
- **Fluent Design System (`styling/`)**: Light, Dark, HighContrast, and System themes; semantic color tokens; `SpacingScale` (4px..64px); `TypographyRamp`; `SurfaceMaterial` (`Solid`, `Subtle`, `Elevated`, `Acrylic`, `Mica`, `Card`, `Dialog`).
- **Cross-Platform Abstraction (`platforms/`)**: Capability-based adapters cleanly separated from framework core.
- **48+ Controls (`ItemsRepeater`, `CalendarDatePicker`, `MenuFlyoutSubItem`, etc.), 9 Layout Containers (`SplitView`, `Grid`, `StackPanel`, etc.), Binding, MVVM, Navigation & Safe XAML**.

## Installation

```bash
pip install -e .
```

Optional extras:
```bash
pip install -e ".[imaging,dev]"
```

## Running the Controls Gallery

```bash
python3 examples/controls_gallery/main.py
```

## Running Tests

```bash
python3 -m pytest
```
