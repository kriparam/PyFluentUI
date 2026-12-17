# PyFluentUI — Architectural Decisions Record (ADR)

## ADR-001: Python `snake_case` Primary API with XAML PascalCase Mapping
- **Context**: WinUI 3 uses `PascalCase` (`IsEnabled`, `CornerRadius`), while PEP 8 mandates `snake_case` (`is_enabled`, `corner_radius`).
- **Decision**: Use `snake_case` throughout Python public APIs, constructors, properties, and events. Support `PascalCase` in XAML attributes and via `get_value`/`set_value` lookup helpers.
- **Consequences**: Idiomatic Python experience while remaining familiar to WinUI 3 developers.

## ADR-002: Custom Canvas Fluent Surfaces + Hybrid Native Inputs
- **Context**: Default `tk` and `ttk` widgets lack rounded borders, Fluent elevation strokes, smooth hover/pressed fills, inner focus rings, and consistent Dark/Light theming across platforms.
- **Decision**: Render interactive controls via `CanvasRenderer` (`tk.Canvas`) and host borderless `tk.Entry`/`tk.Text` inside Fluent `CanvasRenderer` frames for text input controls.
- **Consequences**: High visual fidelity, consistent cross-platform Fluent appearance, and full native text editing/clipboard/IME behavior.

## ADR-003: Two-Pass Measure/Arrange Layout Engine over `place` Backend Bounds
- **Context**: Tkinter's `pack` and `grid` cannot coexist cleanly inside arbitrary nested WinUI `Grid` (Auto/Pixel/Star + spans), `StackPanel`, `WrapPanel`, `DockPanel`, `RelativePanel`, `Canvas`, and `Viewbox` semantics.
- **Decision**: Implement WinUI's `measure(available_size)` and `arrange(final_rect)` in pure Python and apply resolved `Rect`s to backend hosts via `place(x, y, width, height)`.
- **Consequences**: 100% deterministic WinUI-like layout math, testable headlessly without GUI widgets, and zero Tkinter geometry-manager conflicts.

## ADR-004: Dual Event Subscription API (`+=`/`-=` and `on_<event>` kwargs)
- **Context**: Developers expect `button.click += handler` (WinUI/C#-style) and `Button(on_click=handler)` (Pythonic constructor).
- **Decision**: Provide `Event` descriptors supporting `+=` / `-=` and accept `on_<event>=callable` in constructors. Dispatch supports 0-arg, 1-arg (`args`), and 2-arg (`sender, args`) handlers.

## ADR-005: MockBackend for Headless Deterministic Testing
- **Context**: Core property, layout, binding, MVVM, and event tests should run fast in any CI environment, supplemented by real `TkinterBackend` GUI/visual tests.
- **Decision**: Separate `Backend` interface into `TkinterBackend` and `MockBackend`.

## ADR-006: Pixel-Sized Tk Fonts & Geometric 24x24 Vector Icons
- **Context**: Hardcoded font names missing from `tkfont.families()` caused X11 Tk to fall back to jagged bitmap `fixed` fonts, and Unicode symbol glyphs rendered as tofu boxes.
- **Decision**: Resolve fonts via `PlatformFontProvider.get_ui_font_family(available_families)` with negative pixel sizes (`-px`) matching WinUI DIPs, and draw all 49 UI icons as normalized 24x24 geometric vector primitives in `CanvasRenderer`.

## ADR-007: Capability-Driven `platforms/` Package
- **Context**: Direct `ctypes`/`winreg` imports in shared modules leak OS assumptions.
- **Decision**: Isolate OS logic into `platforms/{common,windows,linux,macos}` and expose `PlatformCapabilities` via `get_platform()`.
