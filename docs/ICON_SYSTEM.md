# PyFluentUI — Vector Icon System

`src/pyfluentui/icons/` provides 49+ built-in 24x24 geometric vector icons (`Symbol`, `VectorIconSource`, `VectorPrimitive`, `PathIconSource`, `FontIconSource`, `ImageIconSource`) registered in `IconRegistry`.

Icons render directly via `CanvasRenderer.draw_vector_icon` as resolution-independent vector lines, ovals, rectangles, and polygons—eliminating missing-glyph tofu boxes (`▯`) across Linux, macOS, and Windows.
