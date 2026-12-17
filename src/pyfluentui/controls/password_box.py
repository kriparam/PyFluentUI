"""Fluent PasswordBox control with masking character and optional reveal toggle."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.controls.text_box import TextBox
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.validation import coerce_bool


class PasswordBox(TextBox):
    """Fluent masked password input control."""

    password_property = DependencyProperty.register(
        "password",
        str,
        object,
        PropertyMetadata(
            default_value="",
            coerce_value_callback=lambda _o, v: "" if v is None else str(v),
            property_changed_callback=lambda o, a: o._on_password_changed(a.new_value),
        ),
    )
    password_char_property = DependencyProperty.register(
        "password_char",
        str,
        object,
        PropertyMetadata(
            default_value="•",
            coerce_value_callback=lambda _o, v: (str(v)[0] if v else "•"),
            affects_render=True,
        ),
    )
    is_password_revealed_property = DependencyProperty.register(
        "is_password_revealed",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )

    password: str = password_property  # type: ignore[assignment]
    password_char: str = password_char_property  # type: ignore[assignment]
    is_password_revealed: bool = is_password_revealed_property  # type: ignore[assignment]

    password_changed: Event[RoutedEventArgs] = Event()

    def __init__(self, password: str = "", placeholder_text: str = "", **kwargs: Any) -> None:
        geom = GeometryResolver.resolve("password_box")
        kwargs.setdefault("padding", geom.padding)
        kwargs.setdefault("corner_radius", geom.corner_radius)
        self._syncing_pwd = False
        kwargs.setdefault("clear_button_enabled", False)
        kwargs["is_password"] = True
        super().__init__(text=password, placeholder_text=placeholder_text, **kwargs)
        self.password = self.text

    def _on_text_property_changed(self, old_text: str, new_text: str) -> None:
        super()._on_text_property_changed(old_text, new_text)
        if not self._syncing_pwd:
            self._syncing_pwd = True
            try:
                self.password = new_text
            finally:
                self._syncing_pwd = False

    def _on_password_changed(self, new_val: str) -> None:
        if not self._syncing_pwd:
            self._syncing_pwd = True
            try:
                self.text = new_val
            finally:
                self._syncing_pwd = False
        self.password_changed(RoutedEventArgs(source=self, original_source=self))

    def render_control(self, backend: Any, host: Any) -> None:
        # Temporarily set is_password based on reveal toggle
        self._local_values[TextBox.is_password_property] = not self.is_password_revealed
        super().render_control(backend, host)
        if self._entry_handle is not None:
            try:
                self._entry_handle.native.configure(
                    show="" if self.is_password_revealed else self.password_char
                )
            except Exception:
                pass
        if self.text and self.is_enabled:
            canvas = host.native
            palette = self.theme_palette
            header_h, desc_h = self._layout_metrics()
            box_h = max(24.0, self.actual_height - header_h - desc_h)
            cx = self.actual_width - 17.0
            cy = header_h + box_h / 2.0
            reveal_tag = "fluent_pwd_reveal"
            stroke = palette.accent if self.is_password_revealed else palette.text_secondary
            # Crisp vector eye contour + pupil
            canvas.create_arc(cx - 7.0, cy - 5.5, cx + 7.0, cy + 5.5, start=15, extent=150, style="arc", outline=stroke, width=1.4, tags=("fluent", reveal_tag))
            canvas.create_arc(cx - 7.0, cy - 5.5, cx + 7.0, cy + 5.5, start=195, extent=150, style="arc", outline=stroke, width=1.4, tags=("fluent", reveal_tag))
            canvas.create_oval(cx - 2.3, cy - 2.3, cx + 2.3, cy + 2.3, fill=stroke, outline="", tags=("fluent", reveal_tag))
            if self.is_password_revealed:
                canvas.create_line(cx - 6.0, cy + 5.0, cx + 6.0, cy - 5.0, fill=stroke, width=1.5, capstyle="round", tags=("fluent", reveal_tag))
            hit = canvas.create_rectangle(cx - 11.0, cy - 10.0, cx + 11.0, cy + 10.0, fill="", outline="", tags=("fluent", reveal_tag))
            canvas.tag_bind(reveal_tag, "<Button-1>", lambda _e: self._toggle_reveal())
            _ = hit

    def _right_reserve(self, show_clear: bool) -> float:
        return 32.0 if (show_clear or (bool(self.text) and self.is_enabled)) else 8.0

    def _toggle_reveal(self) -> None:
        self.is_password_revealed = not self.is_password_revealed


for _attr_val in PasswordBox.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = PasswordBox
        DependencyProperty._registry[(PasswordBox, _attr_val.name)] = _attr_val
