# PyFluentUI — Visual Regression Report

## 1. Capture Environment

- **Operating System**: Ubuntu Linux (X11 `DISPLAY=:1`)
- **Python**: `3.13.13` (`/home/robotics/miniconda3/bin/python3`)
- **Windowing / Rendering**: Tk `8.6` (bundled without Xft; core X11 XLFD scalable fonts `"nimbus sans l"` and `"nimbus mono l"`), `Pillow 11.3.0` (`ImageGrab`)
- **Window Sizes**:
  - Standard desktop: `1240x820`
  - Narrow responsive: `640x720`
- **Themes**: Fluent Light, Fluent Dark

---

## 2. Captured Screenshots & Inspection Summary

| Screenshot | Theme | Dimensions | Visual Observations & Verified Behavior |
|---|---|---|---|
| `docs/screenshots/gallery_home_light.png` | Light | `1240x820` | Hero card renders custom geometric `_HeroIllustration` beside title and action buttons; Quick Links (`Guide`, `Themes`, `Docs`, `MVVM`), Favorites (`Pinned`), Recent (`Recent`), and All Control Categories align cleanly in responsive `WrapPanel` rows; sidebar search renders `AutoSuggestBox` with magnifying glass icon and Back + Hamburger header. |
| `docs/screenshots/gallery_home_dark.png` | Dark | `1240x820` | Dark surface hierarchy (`#1C1C1C` window, `#202020` nav layer, `#2B2B2B` card surfaces, crisp subtle hairline borders, high-contrast white typography and accent pills). Average luminance verified `< 75`. |
| `docs/screenshots/gallery_buttons_light.png` | Light | `1240x820` | Shows `BreadcrumbBar`, `Pinned` favorite toggle button, live preview `Button`, full `PropertyExplorer` (`TextBox`, `CheckBox`, `ComboBox`, `Slider`, `NumberBox`, `Color` chips, `Reset to default`), and expanded scrollable syntax-highlighted `CodeViewer` with `Copy` button. |
| `docs/screenshots/gallery_text_light.png` | Light | `1240x820` | `TextBox` displays crisp 4-sided borders (fixed 1px right-edge Canvas clip), header, placeholder, live character echo, and `ValidationState` / `ValidationMessage` Property Explorer options. |
| `docs/screenshots/gallery_selection_light.png` | Light | `1240x820` | `CheckBox` (3-state), `RadioButton` group, animated `ToggleSwitch`, `ComboBox`, `RatingControl`, and `SelectorBar` render with sharp vector icons and balanced padding. |
| `docs/screenshots/gallery_selection_dark.png` | Dark | `1240x820` | Consistent dark surface contrast across selection controls and explorer panels. |
| `docs/screenshots/gallery_collections_light.png` | Light | `1240x820` | `ListView` (`ObservableCollection`), `ItemsRepeater` stacked Fluent card rows (`Fluent Typography`, `Acrylic Fallback Surfaces`, `Two-Way Binding` + live Append/Remove buttons), `GridView`, `TreeView`, and sortable `DataGrid`. |
| `docs/screenshots/gallery_layout_light.png` | Light | `1240x820` | Interactive `SplitView` (bordered container with live pane + `IsPaneOpen`/`DisplayMode`/`PanePlacement` options), `Grid` (Auto/Star/ColumnSpan), `WrapPanel`, `DockPanel`, `RelativePanel`, and `Viewbox`. |
| `docs/screenshots/gallery_navigation_light.png` | Light | `1240x820` | `BreadcrumbBar`, closable/addable `TabView`, and `Pivot` tabs render cleanly without blank bands. |
| `docs/screenshots/gallery_menus_light.png` | Light | `1240x820` | Reconstructed 6-section layout: `CommandBar` with secondary overflow and Delete enablement toggle, `MenuFlyout` with `MenuFlyoutSubItem` cascading status, `Flyout` placement explorer, modal `ContentDialog` result readout, `Expander`, and `ToolTipService`. |
| `docs/screenshots/gallery_menus_dark.png` | Dark | `1240x820` | Dark-theme cache invalidation verified: `CommandBar` + `AppBarButton`s, `MenuFlyout`, `Flyout`, and card containers adapt cleanly to dark surface tokens with zero stale light surfaces. |
| `docs/screenshots/gallery_datetime_light.png` | Light | `1240x820` | Displays `CalendarDatePicker` with calendar vector icon and Property Explorer beside `DatePicker`, `TimePicker`, and `CalendarView`. |
| `docs/screenshots/gallery_themes_light.png` | Light | `1240x820` | Theme switcher pills (`Light` active accent), uniform `88px` tall `MaterialCard`s (`Solid`, `Subtle`, `Elevated`, `Acrylic`, `Mica`, `Card`, `Dialog`), 12px monospace hex readouts, and `1px`-bordered color swatches (preserving light/white swatches against white cards). |
| `docs/screenshots/gallery_narrow_640x720.png` | Light | `640x720` | `NavigationView` auto-collapses to compact `48px` icon rail with Back & Hamburger cleanly stacked inside the rail; `ControlExample` stacks `PropertyExplorer` beneath the control preview (`< 680px` breakpoint). |

---

## 3. Defects Found and Resolved During Screenshot Inspection

1. **Compact Sidebar Back/Hamburger Overlap (`gallery_narrow_640x720.png`)**: Horizontal placement placed Hamburger into column `42..78`, overlapping the collapsed `48px` pane edge and `Basic Input` header. Resolved in `NavigationView.render_control` by stacking Back (`y=8`) above Hamburger (`y=42`) when collapsed.
2. **Stale Dark-Theme Cached Pages & `AppBarButton` Background (`gallery_menus_dark.png`)**: Switching themes invalidated only the visible page while cached `pages_cache` entries kept light surface colors, and `AppBarButton` walked past `CommandBar` for its background. Resolved by invalidating `pages_cache` on `ThemeManager.theme_changed` and reading `palette.layer` inside `AppBarButton` when parented to `CommandBar`.
3. **Zero-Height `ItemsRepeater` Default Rows (`gallery_collections_light.png`)**: `ItemsRepeater._default_item_element` previously wrapped row text in base `Panel` (which does not lay out children). Switched to `StackPanel`, rendering crisp bounded rows.
4. **Right-Edge 1px Clip on `TextBox` (`gallery_text_light.png`)**: Drawing to `actual_width` clipped the rightmost 1px border in Tk Canvas (`0..w-1`). Adjusted border box width to `actual_width - 1.0`.
5. **Uneven Material Cards & Invisible White Swatches (`gallery_themes_light.png`)**: Unified material cards to `88px` height and added `1px` `palette.border` outline around swatch tiles.

---

## 4. Remaining Known Visual Differences vs. Native WinUI 3

- Linux X11 Tk 8.6 bundled in Miniconda lacks Xft subpixel anti-aliasing (glyph hinting follows core XLFD scalable fonts rather than DirectWrite).
- Acrylic and Mica materials render as calibrated tinted surface layers unless running on Windows 11 with optional DWM window effects enabled.
- Windows 10/11 and macOS live GUI screenshots have not yet been captured on those host operating systems.
