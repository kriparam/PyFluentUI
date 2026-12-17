"""ttk Fluent styling helper for native ttk fallback/hybrid widgets."""

from __future__ import annotations

import tkinter.ttk as ttk
from typing import Any

from pyfluentui.styling.theme_manager import ThemeManager


class TtkRenderer:
    """Configures Fluent-inspired ttk styles when ttk widgets are used internally."""

    def __init__(self) -> None:
        self._style: ttk.Style | None = None

    def apply_theme(self, root: Any) -> None:
        if self._style is None:
            self._style = ttk.Style(root)
            try:
                self._style.theme_use("clam")
            except Exception:
                pass

        palette = ThemeManager.instance().palette
        self._style.configure(
            "Fluent.Vertical.TScrollbar",
            background=palette.control_fill_tertiary,
            troughcolor=palette.background,
            bordercolor=palette.background,
            arrowcolor=palette.text_secondary,
        )
        self._style.configure(
            "Fluent.Horizontal.TScrollbar",
            background=palette.control_fill_tertiary,
            troughcolor=palette.background,
            bordercolor=palette.background,
            arrowcolor=palette.text_secondary,
        )
        self._style.configure(
            "Fluent.TFrame",
            background=palette.background,
        )
