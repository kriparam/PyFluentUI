# PyFluentUI — Rendering Engine Audit

## 1. Current Rendering Implementation
- `backend/canvas_renderer.py` exposes stateless methods (`draw_rounded_rect`, `draw_fluent_surface`, `draw_text_aligned`, `draw_checkmark`, `draw_chevron`) directly operating on `tk.Canvas`.
- `backend/ttk_renderer.py` sets `clam` scrollbar/frame styles (unused by most controls because controls draw on `tk.Canvas`).
- Controls implement `render_control(backend, host)` directly against `backend.renderer` and `host.native`.
- Native `tk.Entry` and `tk.Text` are embedded inside `Canvas` hosts for `TextBox`, `PasswordBox`, `NumberBox`, `AutoSuggestBox`, and `RichEditBox`.

## 2. Architectural & Visual Limitations
1. **No Formal Rendering Abstractions**: Missing `Renderer`, `DrawingContext`, `RenderTarget`, `RenderNode`, `TextRenderer`, `ImageRenderer`, `ThemeResolver`, `ResourceResolver`, and `AnimationManager` layers.
2. **Font & Metric Mismatch**: Tk point sizes vs DIP pixel sizes caused oversized text; unverified font family strings caused X11 fallback to bitmap `fixed`.
3. **Lack of Shadow / Material Depth**: `draw_fluent_surface` only drew a 1px bottom line; cards and flyouts lacked soft elevation shadow rings or material surface separation.
4. **Lack of Render Caching / Dirty Optimization**: Every `render_control` unconditionally cleared and recreated all canvas items even when dimensions and visual state had not changed.
5. **Icon Dependence on Missing Font Glyphs**: `IconRegistry` mapped symbols to Unicode emojis/characters unavailable in X11 Type1 fonts.

## 3. Target Rendering Evolution
- Introduce `src/pyfluentui/rendering/` with:
  - `RenderTarget`, `DrawingContext`, `Renderer`, `RenderNode` (retained/declarative draw list supporting dirty-state & signature caching so unchanged controls skip full redraws!).
  - `TextRenderer` (pixel-exact Tk font resolution + line wrapping + ellipsis trimming + font cache).
  - `ImageRenderer` (Pillow + Tk `PhotoImage` cache keyed by `(source_id, width, height, stretch)`).
  - `ThemeResolver` & `ResourceResolver`.
  - `AnimationManager` (centralized cancellable frame scheduler respecting `reduced_motion`).
- Keep `CanvasRenderer` as the Tkinter drawing implementation behind `DrawingContext` so existing controls stay backward-compatible while gaining shadows, crisp vector icons, gradients/tints, and render caching.
