"""Fluent RichEditBox multi-line rich text editor control."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls.text_box import TextBox
from pyfluentui.utilities.geometry import Size, TextWrapping


class TextDocument:
    """WinUI-inspired TextDocument facade for RichEditBox formatting and text access."""

    def __init__(self, owner: RichEditBox) -> None:
        self._owner = owner

    def get_text(self) -> str:
        return self._owner.text

    def set_text(self, text: str) -> None:
        self._owner.text = text

    def apply_bold_selection(self) -> None:
        self._owner._toggle_tag("bold", font_weight="bold")

    def apply_italic_selection(self) -> None:
        self._owner._toggle_tag("italic", slant="italic")


class RichEditBox(TextBox):
    """Multi-line Fluent rich text editor supporting document text and formatting tags."""

    def __init__(self, text: str = "", placeholder_text: str = "", **kwargs: Any) -> None:
        kwargs["accepts_return"] = True
        kwargs["text_wrapping"] = TextWrapping.WRAP
        kwargs.setdefault("clear_button_enabled", False)
        self.document = TextDocument(self)
        super().__init__(text=text, placeholder_text=placeholder_text, **kwargs)

    def _toggle_tag(self, tag_name: str, **font_opts: Any) -> None:
        if self._entry_handle is None or self._entry_handle.kind != "text":
            return
        w = self._entry_handle.native
        try:
            weight = font_opts.get("font_weight", self.font_weight)
            slant = font_opts.get("slant", "roman")
            w.tag_configure(tag_name, font=(self.font_family, int(self.font_size), weight, slant))
            if w.tag_ranges("sel"):
                w.tag_add(tag_name, "sel.first", "sel.last")
        except Exception:
            pass

    def measure_override(self, available_size: Size) -> Size:
        base = super().measure_override(available_size)
        return Size(max(240.0, base.width), max(120.0, base.height))
