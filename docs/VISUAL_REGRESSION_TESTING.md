# PyFluentUI — Visual Regression Testing

Automated visual capture and verification live in [tests/integration/test_visual_regression.py](file:///home/robotics/TFS/Projects/PyFluentUI/tests/integration/test_visual_regression.py), saving reference screenshots to `docs/screenshots/`:
- `gallery_home_light.png` (1240x820, Light theme)
- `gallery_buttons_light.png` (1240x820, Buttons + PropertyExplorer + expanded CodeViewer)
- `gallery_collections_light.png` (1240x820, ListView + GridView)
- `gallery_home_dark.png` (1240x820, Dark theme)
- `gallery_selection_dark.png` (1240x820, Dark Selection controls)
- `gallery_narrow_700x600.png` (700x600, compact responsive sidebar)

## Capture Environment
- Verified on Ubuntu Linux X11 (`DISPLAY=:1`), Python 3.13.13, Tk 8.6, Pillow 11.3.0 `ImageGrab`.
- Pixel luminance assertions verify Light (>195) vs Dark (<75) theme rendering and exact dimensions.
