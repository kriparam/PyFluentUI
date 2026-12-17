# PyFluentUI — Visual Redesign Plan

## 1. Existing Implementation & Baseline Findings
Inspection of the live `Controls Gallery` on Linux X11 (`baseline_buttons.png`) revealed the primary causes of poor visual fidelity:
- **Font Fallback Failure**: Hardcoded `"Ubuntu"` and `"Consolas"` font names did not exist in `tkfont.families()` on this Tk build, causing X11 to fall back to the jagged bitmap `"fixed"` font. In addition, positive Tk point sizes (`14pt`, `28pt`) inflated line heights by ~33% relative to WinUI pixel/DIP metrics (`-14`, `-28`).
- **Missing Unicode / Emoji Glyphs**: Relying on Unicode characters (`⚙`, `🏠`, `🔍`, etc.) produced tofu boxes (`▯`) and `\u2699` escape overlaps (`u2699ettings`) when glyphs were absent in X11 fonts.
- **Unconstrained Stretching in Galleries**: Wrapping single controls in vertical `StackPanel`s with default `HorizontalAlignment.STRETCH` stretched buttons and switches to full card width (838px).
- **Title/Header Overlap**: `NavigationView` lacked width clipping for `pane_title`, allowing long titles to collide with the page header.
- **Surface Contrast & Depth**: Cards, preview surfaces, and subtle/elevated materials lacked clear layered contrast (`Layer` vs `CardBackground` vs `SurfaceElevated` vs `ControlFill`), subtle shadow borders, and consistent spacing tokens.
- **Missing WinUI Gallery UX**: The baseline gallery lacked a Hero Home Page, global Search, grouped/nested NavigationView categories, side-by-side Live Preview + Interactive Property Explorer cards, and a syntax-highlighted Code Viewer with copy support.

## 2. Components Requiring Redesign
- **Design System (`styling/`)**: Semantic Fluent 2 color tokens (`Background`, `BackgroundSecondary`, `Surface`, `SurfaceSecondary`, `SurfaceElevated`, `CardBackground`, `Border`, `BorderSubtle`, `Accent*`, `ControlFill*`, `Error/Warning/Success`), spacing scale (`4..48`), typography ramp (`Display` through `CaptionStrong`), and material helpers (`SolidSurface`, `SubtleSurface`, `ElevatedSurface`, `AcrylicMaterial`, `MicaMaterial`).
- **Rendering Engine (`rendering/` & `backend/canvas_renderer.py`)**: Formalize `Renderer`, `DrawingContext`, `RenderTarget`, `RenderNode`, `TextRenderer`, `ImageRenderer`, `ThemeResolver`, `ResourceResolver`, and `AnimationManager`. Add soft multi-step shadow borders, crisp rounded rectangles, gradients/striped approximations, and vector icon drawing.
- **Cross-Platform Layer (`platforms/`)**: Abstract OS specifics into `platforms/common/`, `platforms/windows/`, `platforms/linux/`, `platforms/macos/` with capability detection (`PlatformCapabilities`).
- **Icons (`icons/`)**: Replace Unicode/emoji dependence with a built-in geometric vector path catalog (`PathIconSource`) rendered crisply at any size.
- **Controls (`controls/`)**: Refine visual proportions, padding, borders, hover/pressed/focus/disabled states, and alignment across all basic and advanced controls.
- **Controls Gallery (`examples/controls_gallery/`)**: Redesign shell, Home page, grouped sidebar, search, 17+ control pages, interactive Property Explorer, and syntax-highlighted Code Viewer.

## 3. Components Preserved (Reused)
- `DependencyObject`, `DependencyProperty`, `PropertyMetadata`, and precedence engine (`Local > Style > Inherited > Default`).
- `FrameworkElement`, `UIElement`, `Control`, `ContentControl` inheritance hierarchy.
- Two-pass `measure` / `arrange` layout engine (`Grid`, `StackPanel`, `WrapPanel`, `DockPanel`, `RelativePanel`, `Canvas`, `ScrollViewer`, `Viewbox`).
- `Event`, `RoutedEvent`, `ICommand`/`RelayCommand`, `Binding` (`OneWay`/`TwoWay`/`OneTime`/`OneWayToSource`), `ObservableObject`, `ObservableCollection`, `NavigationFrame`/`Page`, and `XamlLoader`.

## 4. Implementation Priorities
1. Design system tokens, typography font-resolution, spacing scale, and materials (Phase 2).
2. Rendering engine abstractions, shadow/surface primitives, and geometric vector icons (Phase 3).
3. Cross-platform abstraction (`platforms/`), capability model, and animation manager (Phases 4, 8, 9).
4. Control visual polish across all basic and advanced controls (Phases 5–6).
5. Full WinUI 3 Gallery-inspired Controls Gallery redesign + Property Explorer + Code Viewer + Search (Phases 4, 7).
6. Visual regression screenshots across Light/Dark/sizes, tests, and documentation (Phases 10–11).
