# PyFluentUI — Controls Gallery Development Guide

Structure of `examples/controls_gallery/`:
- `main.py` — `NavigationView` shell with grouped sections, sidebar search `TextBox`, header theme switcher, and page cache invalidation on theme changes.
- `catalog.py` — `GalleryEntry` metadata for all 17 categories and search indexing.
- `components.py` — `ThemedCard`, `ControlExample` (Preview + `PropertyExplorer` + `CodeViewer`), `GalleryTileCard`, and `make_page_header`.
- `pages.py` — Home page, Getting Started, 14 category/control pages, and live Search Results view.
