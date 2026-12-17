# PyFluentUI — Control Visual Regression Report (Precision Milestone)

## 1. Test Environment

- **Operating System**: Ubuntu Linux (X11 `DISPLAY=:1`)
- **Python**: `3.13.13` (`/home/robotics/miniconda3/bin/python3`)
- **Tk Runtime / Rendering**: Tk `8.6` (`Canvas` custom renderer; `Nimbus Sans L` / `Nimbus Mono L` scalable XLFD resolution), `Pillow 11.3.0` (`ImageGrab`)
- **DPI Context**: `1.0x` physical X11 capture (`DpiScaleContext` verified unit-wise at `1.0x`, `1.25x`, `1.5x`, `2.0x`)
- **Dimensions Tested**: Standard (`1240x820`), Narrow responsive (`640x720`)
- **Themes Tested**: Fluent Light, Fluent Dark

---

## 2. Control-by-Control Visual Comparison & Corrections Applied

| Screenshot | Controls Verified | Previous Defect & Root Cause | Applied Correction | Verification Result |
|---|---|---|---|---|
| `gallery_buttons_light.png`, `gallery_home_light.png` | `Button`, `AutoSuggestBox`, `GalleryTileCard`, `HeroIllustration` | `CornerRadius(r)` and `Thickness(t)` dataclasses only populated `top_left`/`left`, leaving the other 3 corners/sides at `0` (`(4, 0, 0, 0)`). | Added WinUI-compatible 1/2/4-arg `__init__` constructors on `CornerRadius` and `Thickness` in `utilities/geometry.py`. | **Verified**: All 4 corners and 4 borders render uniformly across every Button, card, input box, and badge. |
| `gallery_buttons_light.png`, `gallery_text_light.png` | `Button`, `TextBox`, `ComboBox`, `CalendarDatePicker` | Right & bottom 1px borders clipped at `Canvas` integer boundary (`x2 = width`); focus shrank control frame inward by `2px`. | Updated `CanvasRenderer.draw_fluent_surface` and control outlines to `usable_w = width - 1.0`, `steps=16` arc curves, and edge-aligned `2px` focus stroke without shrinking inner geometry. | **Verified**: 4 crisp outer borders visible; labels never jitter on focus. |
| `gallery_text_light.png` | `TextBox`, `PasswordBox` | `tk.Entry` used fixed `iy = box_y + 4` offset slightly misaligned from Canvas placeholder; `PasswordBox` used raw Unicode circles. | Used `get_font_metrics()` linespace for vertical centering + symmetric `VerticalAlignment.CENTER` placeholder; replaced Unicode reveal icon with crisp Canvas vector eye + slash. | **Verified**: Placeholder and active input share identical vertical baseline and left padding. |
| `gallery_selection_light.png` | `CheckBox`, `RadioButton`, `ToggleSwitch` | `CheckBox` was `18x18` (`28px` touch); `RadioButton` `18x18` lacked hover thumb scaling; `ToggleSwitch` lacked pressed pill elongation. | Applied WinUI 3 `GeometryResolver` specs: `CheckBox` `20x20` (`32px` min height, `1.5px` stroke), `RadioButton` `20x20` concentric thumb (`5->6->4` radius), `ToggleSwitch` `40x20` track with `12->14->17x12` pill thumb. | **Verified**: All selection controls display distinct Fluent proportions and contrast. |
| `gallery_buttons_light.png`, `gallery_menus_light.png`, `gallery_menus_dark.png` | `MenuFlyout`, `ContentDialog`, `Flyout`, `ToolTip` | `MenuFlyout` formatted `Symbol` enums as text strings (`"copy Copy"`) and hardcoded `"Ubuntu"`; `ContentDialog` used `tk.Button(bd=1)` and `"Ubuntu"`; `Flyout` lacked left/right placement coords. | `MenuFlyout` now renders vector icons via `CanvasRenderer.draw_vector_icon`, vector checkmarks, chevrons, and `TypographyTokenResolver`. `ContentDialog` now uses Fluent custom-drawn Canvas footer buttons (`Accent` + `Default`), hairline divider, and `DialogTitle`/`DialogBody` tokens. | **Verified**: Consistent cross-platform Fluent dialogs, tooltips, and cascading menus in Light and Dark themes. |
| `gallery_navigation_light.png`, `gallery_collections_light.png`, `gallery_layout_light.png`, `gallery_themes_light.png`, `gallery_narrow_640x720.png` | `NavigationView`, `TabView`, `DataGrid`, `ItemsRepeater`, `SplitView`, `InfoBar` | Hardcoded font sizes/item heights (`34px` nav items, `12px` tab labels), bottom-corner rounding on tabs, border clip on DataGrid/InfoBar. | Applied `GeometryResolver` & `TypographyTokenResolver` (`36px` nav items + `14px` Body, `38px` tabs + top-only `CornerRadius(4,4,0,0)` + active top accent accent indicator, `usable_w` bounds on `DataGrid`/`InfoBar`). | **Verified**: Balanced visual hierarchy in both `1240x820` Light/Dark and `640x720` collapsed narrow layouts. |

---

## 3. Remaining Known Differences & Limitations

- Native Windows 10/11 (`Segoe UI Variable` / DirectWrite subpixel rendering + Windows DWM Mica) and macOS (`SF Pro Text` / CoreGraphics) hosts were not executed directly on physical Windows/macOS machines; cross-platform fallback selection (`FontFamilyResolver` & `FontFallbackProvider`) and DPI scaling (`DpiScaleContext`) were verified through unit tests and Linux X11 Tk runtime.
- Miniconda's bundled Linux Tk 8.6 lacks Xft subpixel font anti-aliasing, producing slightly sharper bitmap hinting on small labels than Windows DirectWrite.
