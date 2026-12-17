# PyFluentUI — Fluent Control Visual Audit (Phase A)

This audit compares the current PyFluentUI control rendering implementation against Microsoft WinUI 3 / Fluent 2 design specifications (`microsoft/WinUI-Gallery` and Microsoft Learn Fluent Design guidelines) across typography, geometry, visual states, and text metrics.

---

## 1. System-Wide Typography & Rendering Audit

| Property | Current Implementation | Target WinUI 3 / Fluent Specification | Difference / Root Cause |
|---|---|---|---|
| **Font family** | `get_system_font_family()` returns single OS font; `MenuFlyout` & `ContentDialog` hardcode `"Ubuntu"`; `CodeViewer` hardcodes `"Consolas"` without `FontFamilyResolver` | `Segoe UI` (Windows), `Noto Sans` / `Ubuntu` / `Nimbus Sans L` (Linux), `SF Pro Text` / `Helvetica Neue` (macOS) via centralized `FontFamilyResolver`, `FontResourceManager`, `FontFallbackProvider` | Missing formal resolver abstractions; hardcoded font names in popup/dialog widgets |
| **Font tokens** | `TypographyRamp` exists (`12px`..`68px`), but controls set `font_size=14` generically without `TypographyTokenResolver` roles | Role-mapped typography (`Caption 12`, `Body 14`, `BodyStrong 14 semibold`, `Subtitle 20 semibold`, `Title 28 semibold`) per control part | Navigation items, tabs, tooltips, dialog titles, menu items diverge or hardcode sizes |
| **Font weight** | `bold`/`semibold`/`medium` all map to Tk `"bold"` without metric-aware fallback tracking | Explicit logical weight metadata (`normal`, `medium`, `semibold`, `bold`) preserved in tokens and mapped to platform weights | Consistent, though dialog `tk.Label` uses literal `"bold"` outside `TypographyResolver` |
| **Line height & Alignment** | Vertical center uses `y + height / 2.0` uniformly; multi-line measurement uses fixed `1.4 * size` multiplier outside backend | Metric-driven line height via `font.metrics("ascent", "descent", "linespace")` with cap-height visual alignment | Slight 1–2px baseline offset between `tk.Entry` text and `Canvas` placeholder text |
| **Canvas 1px Right/Bottom Clip** | `draw_rounded_rect` / `draw_fluent_surface` passes `x2 = width` | `x2 = width - 1.0` inside `0..w-1` Canvas pixel space (matching `1px` border inset) | Right and bottom `1px` strokes clipped by 0.5–1px in `ButtonBase`, `ComboBox`, `CalendarDatePicker` |
| **Focus Ring Behavior** | `draw_fluent_surface` shrinks inner rectangle by `pad=2.0` on focus | Outer `FocusStrokeOuter` (`2px`) + inner contrast reveal (`1px`) without shifting internal label geometry | Focusing currently shrinks button/combobox visual bounds by 4px (`2px` per side) |
| **DPI Scaling** | Logical DIPs passed straight to Canvas without explicit `DpiScaleContext` physical pixel conversion table | Logical DIP stored in DPs; physical pixel conversion applied cleanly once via `DpiScaleContext` | Mixed implicit scaling relies on Tk font points/pixels only |

---

## 2. Control-by-Control Audit Matrix

### 2.1 Basic Input & Action Controls

| Control | Font (Family / Size / Weight / LineH) | Target Width / Height | CornerRadius / Border | Padding | Text & Icon Alignment | Visual States (Normal / Hover / Pressed / Focus / Disabled) | Identified Differences |
|---|---|---|---|---|---|---|---|
| **`Button`** | Sys UI / `14` (`Body`) / `normal` / `20` | `min_w >= 32` (`min_w 64` w/ text), **`h = 32`** | `4px` / `1px` + bottom elevation (`accent`: `0px`) | `(11, 5, 11, 6)` | H: `CENTER`, V: `CENTER`, icon `16px`, gap `8px` | `ControlFillDefault/Secondary/Tertiary`, outer `FocusStroke`, `ControlFillDisabled` | Padding currently `(12,6)`, icon `15px` gap `6px`, 1px right/bottom border clip, inner shrink on focus |
| **`HyperlinkButton`** | Sys UI / `14` (`Body`) / `normal` / `20` | Auto / `h = 32` | `4px` / `0px` | `(11, 5, 11, 6)` | H: `LEFT` or `CENTER` | Accent text normal, subtle fill on hover, pressed darken, disabled text | Needs exact `(11,5)` geometry token & underline hover option |
| **`TextBox`** | Sys UI / `14` (`Body`) / `normal` / `20` | `min_w = 180` / `h = 32` (multiline `80+`) | `4px` / `1px` + bottom stroke (`1px` normal, **`2px` focus accent**) | `(10, 5, 10, 6)` | H: `LEFT`, V: exact baseline center | `TextControlBackground`, hover lighter/darker border, focused surface + 2px accent bar clipped cleanly inside bottom radius, error/warning/valid border | `tk.Entry` `iy = box_y + 4` misaligns 1–2px vs Canvas placeholder; bottom accent line ignores corner inset |
| **`PasswordBox`** | Sys UI / `14` (`Body`) / `normal` / `20` | `min_w = 180` / `h = 32` | `4px` / `1px` + bottom accent focus stroke | `(10, 5, 32, 6)` | Mask `•` centered vertically, reveal eye icon `16x16` right-aligned | Same as `TextBox` + reveal button hover highlight | Currently renders raw Unicode `"◉"/"◎"` text glyph instead of a vector eye icon + hover state |
| **`ComboBox`** | Sys UI / `14` (`Body`) / `normal` / `20` | `min_w = 120` / `h = 32` | `4px` / `1px` + elevation | `(11, 5, 30, 5)` | Selected value `LEFT`, `10px` chevron `RIGHT` | Match `Button` surface + floating Fluent popup (`4px` corner radius, `36px` rows, `3x16` accent selection pill) | Popup currently uses `32px` rows without corner rounding or `FontFallbackProvider`; chevron vertical alignment slightly high |

### 2.2 Selection Controls

| Control | Font & Label | Target Dimensions | Geometry (Shape / Radius / Border) | Padding & Spacing | State & Indicator Behavior | Identified Differences |
|---|---|---|---|---|---|---|
| **`CheckBox`** | Sys UI / `14` (`Body`) / `20` | Min touch `h = 32`, box **`20x20`** | Box `4px` radius, `1.5px` stroke unchecked, `0px` when checked | `8px` box-to-label gap | Checked: solid accent + `12px` crisp checkmark; Indeterminate: `10x2` pill; Hover: `AccentHover` / `ControlFillSecondary` | Currently `18x18` box instead of `20x20`, `28px` min height instead of `32px`, outline width `1.0` instead of `1.5` |
| **`RadioButton`** | Sys UI / `14` (`Body`) / `20` | Min touch `h = 32`, outer ring **`20x20`** (`r=10`) | Circular ring `1.5px` stroke unchecked | `8px` circle-to-label gap | Checked inner thumb scales by state: **Normal `r=5`, Hover `r=6`, Pressed `r=4`** | Currently `r=9` (`18x18`) and thumb `r=4` (no hover expand to `r=6`) |
| **`ToggleSwitch`** | Header/State `14` (`Body`) | Min touch `h = 32` (plus `22px` header), track **`40x20`** | Pill radius `10px`, `1px` strong border when Off | `12px` track-to-label gap | Thumb scales/elongates: **Normal `12x12`, Hover `14x14`, Pressed pill `17x12`**; smooth 120ms slide | Currently only `knob_r = 6.5` hover without pressed pill stretch; label spacing slightly tight (`10px`) |

### 2.3 Range & Progress Controls

| Control | Font & Labels | Target Dimensions | Geometry & Appearance | State / Animation Details | Identified Differences |
|---|---|---|---|---|---|
| **`Slider`** | Header `14` (`Body`) | Min `h = 32` (or w/ header) | Track `4px` height (`2px` radius); outer thumb `20x20` (`#FFFFFF`/`#454545` + subtle border), inner dot `10px` -> **`12px` hover / `8px` pressed** | Active accent fill, tick marks (`top_left`, `bottom_right`, `outside`, `inline`), disabled gray | Currently thumb `outer_r=9` (`18x18`), inner thumb `5->6->4` (`10->12->8`); bump outer to `r=10` (`20x20`) matching WinUI 3 spec |
| **`ProgressBar`** | Caption text `12` when shown | Width stretch, track **`3px` height** | `1.5px` pill track (`ControlStrongStroke` subtle rail), `3px` active bar fill | Determinate ratio, smooth indeterminate pill, `ShowError` (`#C42B1C`), `ShowPaused` (`#9D5D00`) | Currently `4px` bar in `8px` frame using `control_border`; align track to `3px` height & subtle rail |
| **`ProgressRing`** | Optional label | Default **`32x32`** | Circular track + `3.5px` stroke arc | Determinate `0..max` sweep or animated indeterminate sweep | Needs track background subtle circle (`control_border`) and `3.5px` stroke geometry precision |

### 2.4 Navigation, Tabs, Menus & Dialogs

| Control | Font Tokens | Target Geometry | Surfaces, Indicators & Interactive Behavior | Identified Differences |
|---|---|---|---|---|
| **`NavigationView`** | Group header `CaptionStrong 12`, item `Body 14`, header `Subtitle/Title` | Item `h = 36`, compact rail `w = 48`, pane `w = 260`, icon `16x16` | `4px` rounded item pill, `3x16` left accent bar, `14px` icon-text gap, chevron `8px` | Item height currently `34px`, font `13px`, header font `11px` — upgrade to WinUI `36px` item & `14px` Body / `12px` CaptionStrong |
| **`TabView`** | Tab header `Body 14` (inactive) / `14 semibold` (active), `12` compact | Strip `h = 38`, top corner radius `CornerRadius(4, 4, 0, 0)`, tab width `152..200` | Selected tab merges smoothly into content area, subtle divider between unselected tabs, hover highlight + hoverable `16x16` close button + optional icon | Currently bottom corners rounded slightly + close button lacks hover pill; upgrade top-only corner radii & close hover |
| **`ContentDialog`** | Title `Subtitle 20 semibold`, body `Body 14`, buttons `Body 14` | Min `w = 320`, max `w = 548`, corner radius `8px`, body padding `24px`, footer padding `24px 16px` | Surface `#FFFFFF`/`#2B2B2B`, Footer `#F3F3F3`/`#202020`, `1px` hairline divider, **custom Fluent buttons** (Accent Primary + Default Secondary/Close, `32px` height) | Currently renders native `tk.Label("Ubuntu", 16)` + native `tk.Button` with `bd=1`! Must use custom Canvas Fluent buttons and `TypographyTokenResolver`! |
| **`MenuFlyout`** | Items `Body 14`, shortcuts `Caption 12` | Width `200..260`, row `h = 32`, corner radius `6px`, padding `4px` | `FlyoutSurface`, hover rounded highlight, **vector icon rendering** via `draw_vector_icon`, checkmark for `ToggleMenuFlyoutItem`, chevron for `MenuFlyoutSubItem` | Currently hardcodes `"Ubuntu"` and formats `Symbol` enums as text prefixes (`f"{item.icon} "`) instead of drawing vector icons! |
| **`Flyout`** | Body `14` | Content-driven + `(12, 12)` padding, `6px`–`8px` corner radius | `FlyoutSurface` + border + light-dismiss + placement (`bottom`, `top`, `left`, `right`) | Missing rounded surface border & left/right placement coordinate math on `show_at` |
| **`ToolTip`** | `Caption 12` normal | Max `w = 320`, padding `(8, 5, 8, 5)`, `4px` corner radius | `FlyoutSurface` with `1px` border & `Elevation` shadow/outline | Currently `tk.Label` uses unstyled box without `TypographyTokenResolver` & consistent padding |
| **`InfoBar` / `Expander` / `DataGrid`** | Title `BodyStrong 14`, body `Body 14`, cell `Body 14` | `InfoBar` `min_h=48`, `Expander` header `h=48`, `DataGrid` header `h=36`, row `h=34`, `CornerRadius=4..6` | Semantic severity icon/fill, smooth expand toggle, column header sort glyph | Standardize against centralized `GeometryResolver` & `TypographyTokenResolver` tokens |

---

## 3. Phase Implementation Plan

1. **Phase B (`styling/typography.py`)**: Add `FontFamilyResolver`, `FontFallbackProvider`, `FontResourceManager`, `TypographyTokenResolver`, and per-control role map (`ControlTypography`) with platform fallbacks (`Segoe UI` -> `Noto Sans` / `Ubuntu` / `Nimbus Sans L` / `SF Pro Text`).
2. **Phase C–D (`styling/geometry_tokens.py`, `styling/control_templates.py`, `backend/canvas_renderer.py`, `utilities/dpi.py`)**: Add `ControlGeometrySpec`, `GeometryResolver`, `VisualStateManager`, `ControlStyle`, `StyleResolver`, `ThemeResourceResolver`, `ControlRenderer`, `DpiScaleContext`, and fix Canvas `1px` boundary clipping, smooth `rounded_rect_points`, non-shrinking outer+inner focus stroke, and metric-based text centering.
3. **Phase E–I (Controls Precision Redesign)**:
   - Family 1: `Button`, `HyperlinkButton`, `TextBox`, `PasswordBox`, `ComboBox`.
   - Family 2: `CheckBox`, `RadioButton`, `ToggleSwitch`.
   - Family 3: `Slider`, `ProgressBar`, `ProgressRing`.
   - Family 4: `NavigationView`, `TabView`, `ContentDialog`, `MenuFlyout`, `Flyout`, `ToolTip`, plus remaining controls (`DatePicker`, `CalendarDatePicker`, `TimePicker`, `Expander`, `InfoBar`, `DataGrid`).
4. **Phase J (`examples/controls_gallery/`)**: Add live **Control Inspector Panel** (`Resolved Inspection` showing live font family, size, weight, W×H, corner radius, border thickness, padding, bg/fg, and live `VisualState`) + **Visual States Strip** (`Normal`, `PointerOver`, `Pressed`, `Focused`, `Disabled`).
5. **Phase K–L**: Add precision tests for typography, geometry, visual states, DPI scaling, and templates; capture and manually inspect Light/Dark screenshots in `docs/CONTROL_VISUAL_REGRESSION_REPORT.md`.
