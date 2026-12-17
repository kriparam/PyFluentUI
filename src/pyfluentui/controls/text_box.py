"""Fluent TextBox control combining a CanvasRenderer Fluent frame with native text editing."""

from __future__ import annotations

from typing import Any

from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core.control import Control, VisualState
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import RoutedEventArgs, TextChangedEventArgs
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import TypographyTokenResolver, get_font_metrics, make_tk_font
from pyfluentui.utilities.geometry import (
    CornerRadius,
    HorizontalAlignment,
    Size,
    TextWrapping,
    Thickness,
    VerticalAlignment,
)
from pyfluentui.utilities.validation import coerce_bool, coerce_int


class TextBox(Control):
    """Fluent single-line or multi-line text input control."""

    text_property = DependencyProperty.register(
        "text",
        str,
        object,
        PropertyMetadata(
            default_value="",
            coerce_value_callback=lambda o, v: o._coerce_text(v),
            property_changed_callback=lambda o, a: o._on_text_property_changed(a.old_value, a.new_value),
            affects_render=True,
        ),
    )
    placeholder_text_property = DependencyProperty.register(
        "placeholder_text",
        str,
        object,
        PropertyMetadata(default_value="", coerce_value_callback=lambda _o, v: "" if v is None else str(v), affects_render=True),
    )
    max_length_property = DependencyProperty.register(
        "max_length",
        int,
        object,
        PropertyMetadata(default_value=0, coerce_value_callback=lambda _o, v: max(0, coerce_int(v))),
    )
    is_read_only_property = DependencyProperty.register(
        "is_read_only",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )
    is_password_property = DependencyProperty.register(
        "is_password",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )
    accepts_return_property = DependencyProperty.register(
        "accepts_return",
        bool,
        object,
        PropertyMetadata(default_value=False, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_measure=True),
    )
    text_wrapping_property = DependencyProperty.register(
        "text_wrapping",
        TextWrapping,
        object,
        PropertyMetadata(default_value=TextWrapping.NO_WRAP, coerce_value_callback=lambda _o, v: TextWrapping.coerce(v), affects_measure=True),
    )
    selection_start_property = DependencyProperty.register(
        "selection_start",
        int,
        object,
        PropertyMetadata(default_value=0, coerce_value_callback=lambda _o, v: max(0, coerce_int(v))),
    )
    selection_length_property = DependencyProperty.register(
        "selection_length",
        int,
        object,
        PropertyMetadata(default_value=0, coerce_value_callback=lambda _o, v: max(0, coerce_int(v))),
    )
    character_casing_property = DependencyProperty.register(
        "character_casing",
        str,
        object,
        PropertyMetadata(default_value="normal"),
    )
    header_property = DependencyProperty.register(
        "header",
        str,
        object,
        PropertyMetadata(default_value="", coerce_value_callback=lambda _o, v: "" if v is None else str(v), affects_measure=True, affects_render=True),
    )
    description_property = DependencyProperty.register(
        "description",
        str,
        object,
        PropertyMetadata(default_value="", coerce_value_callback=lambda _o, v: "" if v is None else str(v), affects_measure=True, affects_render=True),
    )
    clear_button_enabled_property = DependencyProperty.register(
        "clear_button_enabled",
        bool,
        object,
        PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v), affects_render=True),
    )
    input_scope_property = DependencyProperty.register(
        "input_scope",
        str,
        object,
        PropertyMetadata(default_value="default"),
    )
    validation_state_property = DependencyProperty.register(
        "validation_state",
        str,
        object,
        PropertyMetadata(
            default_value="normal",
            coerce_value_callback=lambda _o, v: str(v or "normal").lower(),
            affects_measure=True,
            affects_render=True,
        ),
    )
    error_message_property = DependencyProperty.register(
        "error_message",
        str,
        object,
        PropertyMetadata(
            default_value="",
            coerce_value_callback=lambda _o, v: "" if v is None else str(v),
            affects_measure=True,
            affects_render=True,
        ),
    )

    text: str = text_property  # type: ignore[assignment]
    placeholder_text: str = placeholder_text_property  # type: ignore[assignment]
    max_length: int = max_length_property  # type: ignore[assignment]
    is_read_only: bool = is_read_only_property  # type: ignore[assignment]
    is_password: bool = is_password_property  # type: ignore[assignment]
    accepts_return: bool = accepts_return_property  # type: ignore[assignment]
    text_wrapping: TextWrapping = text_wrapping_property  # type: ignore[assignment]
    selection_start: int = selection_start_property  # type: ignore[assignment]
    selection_length: int = selection_length_property  # type: ignore[assignment]
    character_casing: str = character_casing_property  # type: ignore[assignment]
    header: str = header_property  # type: ignore[assignment]
    description: str = description_property  # type: ignore[assignment]
    clear_button_enabled: bool = clear_button_enabled_property  # type: ignore[assignment]
    input_scope: str = input_scope_property  # type: ignore[assignment]
    validation_state: str = validation_state_property  # type: ignore[assignment]
    error_message: str = error_message_property  # type: ignore[assignment]

    @property
    def selected_text(self) -> str:
        """Return currently selected substring based on selection_start and selection_length."""
        start = max(0, int(self.selection_start))
        length = max(0, int(self.selection_length))
        return self.text[start : start + length]

    @selected_text.setter
    def selected_text(self, replacement: str) -> None:
        start = min(len(self.text), max(0, int(self.selection_start)))
        end = min(len(self.text), start + max(0, int(self.selection_length)))
        rep = "" if replacement is None else str(replacement)
        self.text = self.text[:start] + rep + self.text[end:]
        self.select(start, len(rep))

    text_changed: Event[TextChangedEventArgs] = Event()
    selection_changed: Event[RoutedEventArgs] = Event()

    def __init__(self, text: str = "", placeholder_text: str = "", **kwargs: Any) -> None:
        geom = GeometryResolver.resolve("text_box")
        if "padding" not in kwargs:
            kwargs["padding"] = geom.padding
        if "corner_radius" not in kwargs:
            kwargs["corner_radius"] = geom.corner_radius
        if "cursor" not in kwargs:
            kwargs["cursor"] = "ibeam"
        self._syncing_native = False
        self._entry_handle: Any = None
        super().__init__(placeholder_text=placeholder_text, text=text, **kwargs)

    def _coerce_text(self, value: Any) -> str:
        s = "" if value is None else str(value)
        casing = (self.character_casing or "normal").lower()
        if casing == "upper":
            s = s.upper()
        elif casing == "lower":
            s = s.lower()
        if self.max_length > 0 and len(s) > self.max_length:
            s = s[: self.max_length]
        return s

    def _on_text_property_changed(self, old_text: str, new_text: str) -> None:
        if not self._syncing_native:
            self._push_text_to_native()
        self.text_changed(TextChangedEventArgs(source=self, original_source=self, old_text=old_text, new_text=new_text))

    def _is_multiline(self) -> bool:
        return self.accepts_return or self.text_wrapping != TextWrapping.NO_WRAP

    def _create_backend_host(self, backend: Any) -> Any:
        host = backend.create_widget("canvas", self)
        kind = "text" if self._is_multiline() else "entry"
        if hasattr(host.native, "winfo_exists"):
            opts: dict[str, Any] = {"master": host.native}
            if kind == "entry" and self.is_password:
                opts["show"] = "•"
            self._entry_handle = backend.create_widget(kind, self, **opts)
            self._wire_native_input(self._entry_handle.native, kind)
            self._push_text_to_native()
        return host

    def _detach_tree(self) -> None:
        if self._entry_handle is not None and self._backend is not None:
            self._backend.destroy_widget(self._entry_handle)
            self._entry_handle = None
        super()._detach_tree()

    def _wire_native_input(self, widget: Any, kind: str) -> None:
        def _pull(_ev: Any = None) -> None:
            if self._syncing_native:
                return
            self._syncing_native = True
            try:
                if kind == "text":
                    raw = widget.get("1.0", "end-1c")
                else:
                    raw = widget.get()
                coerced = self._coerce_text(raw)
                if coerced != raw:
                    self._set_native_text(coerced)
                if coerced != self.text:
                    self.text = coerced
                self._sync_selection_from_native()
                self.invalidate_visual()
            finally:
                self._syncing_native = False

        def _on_focus_in(_ev: Any = None) -> None:
            if self._window is not None:
                self._window._set_focused_element(self, reason="pointer")
            else:
                self._set_focus_state(True, reason="pointer")
            self.invalidate_visual()

        def _on_focus_out(_ev: Any = None) -> None:
            self._set_focus_state(False, reason="native")
            self.invalidate_visual()

        widget.bind("<KeyRelease>", _pull, add="+")
        widget.bind("<ButtonRelease-1>", lambda _e: self._sync_selection_from_native(), add="+")
        widget.bind("<FocusIn>", _on_focus_in, add="+")
        widget.bind("<FocusOut>", _on_focus_out, add="+")

    def _sync_selection_from_native(self) -> None:
        if self._entry_handle is None:
            return
        w = self._entry_handle.native
        try:
            if self._entry_handle.kind == "entry":
                if w.selection_present():
                    start = int(w.index("sel.first"))
                    end = int(w.index("sel.last"))
                else:
                    start = int(w.index("insert"))
                    end = start
                self.select(start, max(0, end - start))
        except Exception:
            pass

    def select(self, start: int, length: int) -> None:
        """Set text selection range."""
        old = (self.selection_start, self.selection_length)
        self.selection_start = max(0, start)
        self.selection_length = max(0, length)
        if old != (self.selection_start, self.selection_length):
            self.selection_changed(RoutedEventArgs(source=self, original_source=self))

    def select_all(self) -> None:
        """Select all text in the TextBox."""
        self.select(0, len(self.text))
        if self._entry_handle is not None:
            w = self._entry_handle.native
            try:
                if self._entry_handle.kind == "entry":
                    w.select_range(0, "end")
                else:
                    w.tag_add("sel", "1.0", "end")
            except Exception:
                pass

    def clear(self) -> None:
        """Clear all text in the TextBox."""
        self.text = ""
        self.focus()

    def _set_native_text(self, value: str) -> None:
        if self._entry_handle is None:
            return
        w = self._entry_handle.native
        try:
            prev_state = str(w.cget("state"))
            if prev_state in {"disabled", "readonly"}:
                w.configure(state="normal")
            if self._entry_handle.kind == "text":
                w.delete("1.0", "end")
                w.insert("1.0", value)
            else:
                w.delete(0, "end")
                w.insert(0, value)
            if not self.is_enabled:
                w.configure(state="disabled")
            elif self.is_read_only and self._entry_handle.kind == "entry":
                w.configure(state="readonly")
        except Exception:
            pass

    def _push_text_to_native(self) -> None:
        if self._entry_handle is None:
            return
        self._syncing_native = True
        try:
            self._set_native_text(self.text)
        finally:
            self._syncing_native = False

    def _layout_metrics(self) -> tuple[float, float]:
        header_h = 22.0 if self.header else 0.0
        has_msg = bool(self.description) or (self.validation_state != "normal" and bool(self.error_message))
        desc_h = 18.0 if has_msg else 0.0
        return header_h, desc_h

    def measure_override(self, available_size: Size) -> Size:
        geom = GeometryResolver.resolve("text_box")
        header_h, desc_h = self._layout_metrics()
        box_h = 84.0 if self._is_multiline() else geom.default_height
        measured = measure_text_with_backend(
            self, self.text or self.placeholder_text or "Sample text", self.font_family, self.font_size, self.font_weight
        )
        return Size(max(geom.min_width, measured.width + self.padding.horizontal + 28.0), header_h + box_h + desc_h)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        parent_bg = resolve_parent_background(self)
        header_h, desc_h = self._layout_metrics()
        box_y = header_h
        box_h = max(24.0, self.actual_height - header_h - desc_h)

        renderer.clear(canvas)
        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        if self.header:
            hdr_tok = TypographyTokenResolver.resolve("text_box_header", self.font_family)
            renderer.draw_text_aligned(
                canvas,
                text=self.header,
                x=0,
                y=0,
                width=self.actual_width,
                height=header_h - 2,
                color=palette.text_primary if self.is_enabled else palette.text_disabled,
                font=make_tk_font(hdr_tok.font_family, hdr_tok.font_size, hdr_tok.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

        state = self.current_visual_state
        if not self.is_enabled:
            bg = palette.control_fill_disabled
            border = palette.border
            bottom_line = palette.border
        elif self.is_focused:
            bg = resolve_brush_color(self.background, palette.input_background_focused)
            border = palette.control_border
            bottom_line = palette.accent
        elif state == VisualState.POINTER_OVER:
            bg = resolve_brush_color(self.background, palette.input_background_hover)
            border = palette.control_border
            bottom_line = palette.input_bottom_border
        else:
            bg = resolve_brush_color(self.background, palette.input_background)
            border = palette.control_border
            bottom_line = palette.input_bottom_border

        vstate = (self.validation_state or "normal").lower()
        if self.is_enabled and vstate in {"error", "warning", "valid"}:
            v_color = (
                palette.system_error
                if vstate == "error"
                else (palette.system_warning if vstate == "warning" else palette.system_success)
            )
            border = v_color
            bottom_line = v_color

        usable_w = max(1.0, self.actual_width - 1.0)
        renderer.draw_rounded_rect(
            canvas,
            0.0,
            box_y,
            usable_w,
            box_h,
            radius=self.corner_radius,
            fill=bg,
            outline=border,
            outline_width=1.0,
        )
        # WinUI 3 bottom accent / focus / validation indicator clipped cleanly to bottom corner inset
        line_w = 2.0 if (self.is_focused and self.is_enabled) or vstate in {"error", "warning", "valid"} else 1.0
        r_bl = self.corner_radius.bottom_left if isinstance(self.corner_radius, CornerRadius) else float(self.corner_radius)
        bx_inset = max(3.0, r_bl * 0.75)
        canvas.create_line(
            bx_inset,
            box_y + box_h - (1.0 if line_w > 1.0 else 0.5),
            max(bx_inset + 1.0, usable_w - bx_inset),
            box_y + box_h - (1.0 if line_w > 1.0 else 0.5),
            fill=bottom_line,
            width=line_w,
            tags=("fluent",),
        )

        # Position inner native input widget using measured font metrics so live text matches placeholder baseline
        show_clear = self.clear_button_enabled and bool(self.text) and self.is_enabled and not self.is_read_only
        right_reserve = self._right_reserve(show_clear)
        show_native_entry = bool(self.text) or self.is_focused
        metrics = get_font_metrics(self.font_family, self.font_size, self.font_weight, backend=self._backend)
        if self._entry_handle is not None:
            w = self._entry_handle.native
            fg = resolve_brush_color(self.foreground, palette.text_primary if self.is_enabled else palette.text_disabled)
            try:
                w.configure(
                    bg=bg,
                    fg=fg,
                    insertbackground=palette.text_primary,
                    font=make_tk_font(self.font_family, self.font_size, self.font_weight),
                )
                if self._entry_handle.kind == "entry":
                    w.configure(show="•" if self.is_password else "")
                    w.configure(state="disabled" if not self.is_enabled else ("readonly" if self.is_read_only else "normal"))
                else:
                    w.configure(state="disabled" if (not self.is_enabled or self.is_read_only) else "normal")
            except Exception:
                pass
            if show_native_entry:
                ix = int(round(self.padding.left))
                iw = max(10, int(round(usable_w - self.padding.left - right_reserve)))
                if self._entry_handle.kind == "entry":
                    ih = min(max(16, int(round(box_h - 6.0))), max(18, int(round(metrics.linespace + 2.0))))
                    iy = int(round(box_y + (box_h - ih) / 2.0))
                else:
                    iy = int(round(box_y + 5.0))
                    ih = max(14, int(round(box_h - 10.0)))
                try:
                    w.place(x=ix, y=iy, width=iw, height=ih)
                except Exception:
                    pass
            else:
                try:
                    w.place_forget()
                except Exception:
                    pass

        # Placeholder when empty (aligned directly to inner input bounds)
        if not self.text and self.placeholder_text:
            ph_item = renderer.draw_text_aligned(
                canvas,
                text=self.placeholder_text,
                x=self.padding.left + 1.0,
                y=box_y if not self._is_multiline() else box_y + 5.0,
                width=max(0.0, usable_w - self.padding.left - right_reserve),
                height=box_h if not self._is_multiline() else max(0.0, box_h - 10.0),
                color=palette.text_secondary if self.is_enabled else palette.text_disabled,
                font=make_tk_font(self.font_family, self.font_size, "normal"),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER if not self._is_multiline() else VerticalAlignment.TOP,
            )
            if ph_item is not None and self._entry_handle is not None:
                canvas.tag_bind(ph_item, "<Button-1>", lambda _e: self._focus_native_entry())

        # Clear button
        if show_clear:
            cx = self.actual_width - 21.0
            cy = box_y + box_h / 2.0 - 6.0
            renderer.draw_vector_icon(canvas, "cancel", cx, cy, 12.0, palette.text_secondary)
            clear_hit = canvas.create_rectangle(
                self.actual_width - 28.0, box_y + 2.0, self.actual_width - 2.0, box_y + box_h - 2.0,
                fill="", outline="", tags=("fluent", "fluent_clear"),
            )
            canvas.tag_bind(clear_hit, "<Button-1>", lambda _e: self.clear())

        footer_msg = ""
        footer_color = palette.text_secondary
        if vstate in {"error", "warning", "valid"} and self.error_message:
            footer_msg = self.error_message
            footer_color = (
                palette.system_error
                if vstate == "error"
                else (palette.system_warning if vstate == "warning" else palette.system_success)
            )
        elif self.description:
            footer_msg = self.description

        if footer_msg:
            renderer.draw_text_aligned(
                canvas,
                text=footer_msg,
                x=0,
                y=box_y + box_h + 2,
                width=self.actual_width,
                height=desc_h - 2,
                color=footer_color,
                font=make_tk_font(self.font_family, 12.0, "normal"),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

    def _right_reserve(self, show_clear: bool) -> float:
        return 26.0 if show_clear else 8.0

    def _focus_native_entry(self) -> None:
        if self._entry_handle is not None and self.is_enabled:
            self._set_focus_state(True, reason="pointer")
            self.render()
            try:
                self._entry_handle.native.focus_set()
            except Exception:
                pass

    def _handle_pointer_press(self, args: Any = None) -> None:
        super()._handle_pointer_press(args)
        if self.is_enabled:
            self._focus_native_entry()


for _attr_val in TextBox.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = TextBox
        DependencyProperty._registry[(TextBox, _attr_val.name)] = _attr_val
