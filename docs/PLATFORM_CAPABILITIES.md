# PyFluentUI — Platform Capabilities Matrix

| Capability | Windows 10/11 | Linux (X11/Tk) | macOS (Tk) |
|---|---|---|---|
| Native Titlebar Dark Theme | Supported (Win32 DWM) | Fallback (OS WM) | Fallback (OS WM) |
| Native Mica/Acrylic Blur | Supported (Win11 >= 22621) | Simulated Layer | Simulated Layer |
| Window Transparency | Supported | Supported | Supported |
| System Theme Detection | `winreg` (`AppsUseLightTheme`) | `gsettings` / `GTK_THEME` | `defaults AppleInterfaceStyle` |
| High-DPI Scaling | `SetProcessDpiAwareness(2)` | Tk/X11 DPI scale | Tk Retina scaling |
| Clipboard & File Dialogs | Tkinter adapters | Tkinter adapters | Tkinter adapters |
| **Live Runtime Tested Here** | Not tested on Windows host | **Tested on Ubuntu X11** | Not tested on macOS host |
