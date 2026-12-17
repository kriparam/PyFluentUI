"""Fluent ContentDialog modal dialog control."""

from __future__ import annotations

import tkinter as tk
from enum import Enum
from typing import Any

from pyfluentui.backend.canvas_renderer import CanvasRenderer
from pyfluentui.core.dependency_property import DependencyObject
from pyfluentui.core.framework_element import FrameworkElement
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import CancelEventArgs, EventArgs
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import TypographyTokenResolver, make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment


class ContentDialogResult(str, Enum):
    """Result returned by ContentDialog.show()."""

    NONE = "none"
    PRIMARY = "primary"
    SECONDARY = "secondary"


class ContentDialog(DependencyObject):
    """Modal Fluent dialog with title, content, and Primary/Secondary/Close buttons."""

    primary_button_click: Event[CancelEventArgs] = Event()
    secondary_button_click: Event[CancelEventArgs] = Event()
    close_button_click: Event[CancelEventArgs] = Event()
    opened: Event[EventArgs] = Event()
    closed: Event[EventArgs] = Event()

    def __init__(
        self,
        title: str = "",
        content: Any = "",
        primary_button_text: str = "",
        secondary_button_text: str = "",
        close_button_text: str = "Close",
        default_button: ContentDialogResult = ContentDialogResult.PRIMARY,
    ) -> None:
        super().__init__()
        self.title = title
        self.content = content
        self.primary_button_text = primary_button_text
        self.secondary_button_text = secondary_button_text
        self.close_button_text = close_button_text
        self.default_button = default_button
        self._result = ContentDialogResult.NONE
        self._dialog: tk.Toplevel | None = None

    @property
    def result(self) -> ContentDialogResult:
        return self._result

    def select_primary(self) -> ContentDialogResult:
        args = CancelEventArgs()
        self.primary_button_click(args)
        if not args.cancel:
            self._result = ContentDialogResult.PRIMARY
            self.hide()
        return self._result

    def select_secondary(self) -> ContentDialogResult:
        args = CancelEventArgs()
        self.secondary_button_click(args)
        if not args.cancel:
            self._result = ContentDialogResult.SECONDARY
            self.hide()
        return self._result

    def select_close(self) -> ContentDialogResult:
        args = CancelEventArgs()
        self.close_button_click(args)
        if not args.cancel:
            self._result = ContentDialogResult.NONE
            self.hide()
        return self._result

    def show(self, owner_window: Any = None, modal: bool = True) -> ContentDialogResult:
        """Display the dialog relative to owner_window and return ContentDialogResult."""
        self._result = ContentDialogResult.NONE
        palette = ThemeManager.instance().palette
        parent_native = None
        backend = None
        if owner_window is not None and getattr(owner_window, "_window_handle", None) is not None:
            parent_native = owner_window._window_handle.native
            backend = getattr(owner_window, "_backend", None)

        if parent_native is not None and hasattr(parent_native, "winfo_exists"):
            geom = GeometryResolver.resolve("content_dialog")
            title_tok = TypographyTokenResolver.resolve("dialog_title")
            body_tok = TypographyTokenResolver.resolve("dialog_body")
            btn_tok = TypographyTokenResolver.resolve("button")
            renderer = CanvasRenderer()

            dlg = tk.Toplevel(parent_native)
            dlg.title(self.title)
            dlg.transient(parent_native)
            dlg.configure(bg=palette.surface)
            dlg.resizable(False, False)

            pad_x = int(geom.padding.left)
            pad_y = int(geom.padding.top)
            body = tk.Frame(dlg, bg=palette.surface, padx=pad_x, pady=pad_y)
            body.pack(fill="both", expand=True)

            if self.title:
                tk.Label(
                    body,
                    text=self.title,
                    bg=palette.surface,
                    fg=palette.text_primary,
                    font=make_tk_font(title_tok.font_family, title_tok.font_size, title_tok.font_weight),
                    anchor="w",
                ).pack(fill="x", pady=(0, 12))

            if isinstance(self.content, FrameworkElement) and backend is not None:
                desired = self.content.measure(Size(420, 320))
                cw = max(int(geom.min_width), int(desired.width))
                ch = max(48, int(desired.height))
                host_canvas = tk.Canvas(body, width=cw, height=ch, bg=palette.surface, highlightthickness=0, bd=0)
                host_canvas.pack(fill="both", expand=True, pady=(0, 16))
                self.content._backend = backend
                self.content._window = owner_window
                self.content._host = backend.create_widget("canvas", self.content, master=host_canvas)
                self.content.measure(Size(cw, ch))
                self.content.arrange(Rect(0, 0, cw, ch))
            else:
                tk.Label(
                    body,
                    text="" if self.content is None else str(self.content),
                    bg=palette.surface,
                    fg=palette.text_secondary,
                    font=make_tk_font(body_tok.font_family, body_tok.font_size, body_tok.font_weight),
                    wraplength=396,
                    justify="left",
                    anchor="w",
                ).pack(fill="x", pady=(0, 16))

            tk.Frame(dlg, bg=palette.divider, height=1).pack(fill="x")
            footer = tk.Frame(dlg, bg=palette.layer, padx=pad_x, pady=16)
            footer.pack(fill="x")

            buttons: list[tuple[str, Any, bool]] = []
            if self.primary_button_text:
                buttons.append((self.primary_button_text, self.select_primary, self.default_button == ContentDialogResult.PRIMARY))
            if self.secondary_button_text:
                buttons.append((self.secondary_button_text, self.select_secondary, self.default_button == ContentDialogResult.SECONDARY))
            if self.close_button_text:
                buttons.append((self.close_button_text, self.select_close, self.default_button == ContentDialogResult.NONE))

            for text, cmd, is_acc in reversed(buttons):
                bw = max(96, len(text) * 8 + 28)
                bh = 32
                btn_c = tk.Canvas(footer, width=bw, height=bh, bg=palette.layer, highlightthickness=0, bd=0, cursor="hand2")
                btn_c.pack(side="right", padx=(8, 0))
                b_state = {"over": False, "down": False}

                def _draw_btn(c: tk.Canvas = btn_c, lbl: str = text, fn_acc: bool = is_acc, st: dict[str, bool] = b_state, w: int = bw) -> None:
                    if fn_acc:
                        fill = palette.accent_pressed if st["down"] else (palette.accent_hover if st["over"] else palette.accent)
                        border = fill
                        fg = palette.text_on_accent
                        elev = None
                    else:
                        fill = palette.control_fill_tertiary if st["down"] else (palette.control_fill_secondary if st["over"] else palette.control_fill)
                        border = palette.control_border
                        fg = palette.text_primary
                        elev = None if st["down"] else palette.control_elevation_border
                    renderer.draw_fluent_surface(
                        c, width=float(w), height=float(bh), fill=fill, border_color=border,
                        corner_radius=4.0, border_thickness=1.0, elevation_bottom_color=elev, bg_color=palette.layer,
                    )
                    renderer.draw_text_aligned(
                        c, lbl, 8.0, 0.0, float(w - 16), float(bh),
                        color=fg, font=make_tk_font(btn_tok.font_family, btn_tok.font_size, btn_tok.font_weight),
                        h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
                    )

                _draw_btn()
                btn_c.bind("<Enter>", lambda _e, d=_draw_btn, st=b_state: (st.__setitem__("over", True), d()))
                btn_c.bind("<Leave>", lambda _e, d=_draw_btn, st=b_state: (st.__setitem__("over", False), st.__setitem__("down", False), d()))
                btn_c.bind("<ButtonPress-1>", lambda _e, d=_draw_btn, st=b_state: (st.__setitem__("down", True), d()))
                btn_c.bind("<ButtonRelease-1>", lambda _e, fn=cmd, st=b_state: (st.__setitem__("down", False), fn()))

            dlg.protocol("WM_DELETE_WINDOW", self.select_close)
            self._dialog = dlg
            self.opened(EventArgs())
            if modal:
                dlg.grab_set()
                parent_native.wait_window(dlg)
        else:
            self.opened(EventArgs())

        return self._result

    def hide(self) -> None:
        if isinstance(self.content, FrameworkElement) and self.content.is_loaded:
            self.content._detach_tree()
        if self._dialog is not None:
            try:
                self._dialog.destroy()
            except Exception:
                pass
            self._dialog = None
        self.closed(EventArgs())
