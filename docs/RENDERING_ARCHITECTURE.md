# PyFluentUI — Rendering Architecture

PyFluentUI separates UI state, layout, and drawing commands across:
- `Renderer` & `DrawingContext` (`src/pyfluentui/rendering/__init__.py`) — Retained `RenderNode` list + dirty-signature caching (`should_redraw`, `invalidate`).
- `RenderTarget` — Surface dimensions and DPI metadata.
- `TextRenderer` & `ImageRenderer` — Cross-platform text measurement and LRU `PhotoImage` caching.
- `ThemeResolver` & `ResourceResolver` — Centralized palette/resource lookup.
- `CanvasRenderer` (`src/pyfluentui/backend/canvas_renderer.py`) — Draws 12-step rounded rectangles, soft elevation shadows (`draw_elevation_shadow`), focus rings, and 24x24 geometric vector icons (`draw_vector_icon`) on Tkinter `Canvas`.
- Hybrid text inputs (`TextBox`, `PasswordBox`, `NumberBox`, `AutoSuggestBox`, `RichEditBox`) host borderless `tk.Entry`/`tk.Text` widgets inside Fluent `Canvas` frames while keeping placeholder text visible on the canvas when empty and unfocused.
