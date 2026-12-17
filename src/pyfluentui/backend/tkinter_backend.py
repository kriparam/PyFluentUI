"""Tkinter Backend implementation hiding all tk/ttk details from application developers."""

from __future__ import annotations

import math
import tkinter as tk
import tkinter.font as tkfont
from typing import Any, Callable

from pyfluentui.backend.backend import Backend, WidgetHandle, WindowHandle
from pyfluentui.backend.canvas_renderer import CanvasRenderer
from pyfluentui.backend.ttk_renderer import TtkRenderer
from pyfluentui.core.exceptions import BackendError
from pyfluentui.events.input_events import KeyEventArgs, PointerButton, PointerEventArgs
from pyfluentui.platforms import get_platform
from pyfluentui.rendering import ImageRenderer, Renderer
from pyfluentui.styling.theme_manager import ThemeManager
from pyfluentui.styling.typography import (
    REJECTED_BITMAP_FONTS,
    FontDiagnostics,
    FontFallbackProvider,
    FontFamilyResolver,
    FontResolutionDiagnostic,
    detect_tk_font_backend,
    make_tk_font,
    resolve_font_weight,
)
from pyfluentui.utilities.dpi import (
    apply_windows_titlebar_theme,
    enable_high_dpi_awareness,
    get_available_font_families,
    set_available_font_families,
)
from pyfluentui.utilities.geometry import Point, Rect, Size


class TkinterBackend(Backend):
    """Concrete Tkinter + CanvasRenderer backend for PyFluentUI."""

    def __init__(self) -> None:
        self._root: tk.Tk | None = None
        self._canvas_renderer = CanvasRenderer()
        self._render_engine = Renderer(self._canvas_renderer)
        self._image_cache = ImageRenderer()
        self._ttk_renderer = TtkRenderer()
        self._font_cache: dict[tuple[str, int, str], tkfont.Font] = {}
        self._tooltip_win: tk.Toplevel | None = None
        self._tooltip_job: str | None = None
        self._fonts_discovered = False

    def _discover_fonts(self) -> None:
        if not self._fonts_discovered and self._root is not None:
            try:
                set_available_font_families(set(tkfont.families(self._root)))
                self._fonts_discovered = True
            except Exception:
                pass

    @property
    def renderer(self) -> CanvasRenderer:
        return self._canvas_renderer

    def _ensure_root(self) -> tk.Tk:
        if self._root is None:
            raise BackendError("Primary Tkinter root window has not been created yet")
        return self._root

    def create_window(
        self,
        owner: Any,
        title: str,
        width: float,
        height: float,
        is_primary: bool = True,
    ) -> WindowHandle:
        enable_high_dpi_awareness()
        if self._root is None and is_primary:
            native = tk.Tk()
            self._root = native
            self._discover_fonts()
        elif self._root is None:
            native = tk.Tk()
            self._root = native
            self._discover_fonts()
            is_primary = True
        else:
            native = tk.Toplevel(self._root)
            self._discover_fonts()

        native.title(title)
        native.geometry(f"{max(1, int(round(width)))}x{max(1, int(round(height)))}")

        palette = ThemeManager.instance().palette
        native.configure(bg=palette.background)
        self._ttk_renderer.apply_theme(native)
        apply_windows_titlebar_theme(native, ThemeManager.instance().current_theme.is_dark)

        # Create root canvas container inside window
        root_container = tk.Canvas(
            native,
            bg=palette.background,
            highlightthickness=0,
            bd=0,
        )
        root_container.place(x=0, y=0, relwidth=1.0, relheight=1.0)

        handle = WindowHandle(
            native=native,
            owner=owner,
            is_primary=is_primary,
            title=title,
            bounds=Rect(0, 0, width, height),
        )
        native._pyfluent_container = root_container  # type: ignore[attr-defined]

        def _on_configure(event: tk.Event[Any]) -> None:
            if event.widget is native and hasattr(owner, "_on_native_resize"):
                owner._on_native_resize(float(event.width), float(event.height))

        def _on_close() -> None:
            if hasattr(owner, "close"):
                owner.close()

        def _on_window_shortcut(ev: tk.Event[Any]) -> None:
            if hasattr(owner, "_handle_window_shortcut"):
                owner._handle_window_shortcut(str(getattr(ev, "keysym", "")), getattr(ev, "widget", None))

        native.bind("<Configure>", _on_configure)
        native.bind("<KeyPress-Return>", _on_window_shortcut, add="+")
        native.bind("<KeyPress-KP_Enter>", _on_window_shortcut, add="+")
        native.bind("<KeyPress-Escape>", _on_window_shortcut, add="+")
        native.protocol("WM_DELETE_WINDOW", _on_close)
        self._apply_window_icon(native, getattr(owner, "icon", None), palette)
        return handle

    def _apply_window_icon(self, win: tk.Misc, icon_path: Any, palette: Any) -> None:
        """Apply a custom window icon path or generate a clean Fluent geometric app icon."""
        if icon_path:
            try:
                img = tk.PhotoImage(file=str(icon_path))
                win.iconphoto(True, img)  # type: ignore[attr-defined]
                win._pyfluent_icon = img  # type: ignore[attr-defined]
                return
            except Exception:
                pass
        try:
            size = 32
            img = tk.PhotoImage(width=size, height=size)
            c_bg = palette.accent
            c_hi = palette.accent_light
            c_fg = "#FFFFFF"
            # Base rounded square (radius 6)
            for y in range(2, 30):
                for x in range(2, 30):
                    dx = max(0, 8 - x, x - 23)
                    dy = max(0, 8 - y, y - 23)
                    if dx * dx + dy * dy <= 36:
                        img.put(c_bg, (x, y))
            # Inner Fluent card accent & geometric F mark
            for y in range(6, 13):
                for x in range(7, 25):
                    img.put(c_hi, (x, y))
            for y in range(9, 24):
                for x in range(9, 13):
                    img.put(c_fg, (x, y))
            for y in range(9, 12):
                for x in range(13, 23):
                    img.put(c_fg, (x, y))
            for y in range(15, 18):
                for x in range(13, 20):
                    img.put(c_fg, (x, y))
            win.iconphoto(True, img)  # type: ignore[attr-defined]
            win._pyfluent_icon = img  # type: ignore[attr-defined]
        except Exception:
            pass

    def show_window(self, window_handle: WindowHandle) -> None:
        win = window_handle.native
        win.deiconify()
        win.lift()

    def close_window(self, window_handle: WindowHandle) -> None:
        if window_handle.closed:
            return
        window_handle.closed = True
        try:
            window_handle.native.destroy()
        except tk.TclError:
            pass
        if window_handle.is_primary:
            self._root = None

    def configure_window(self, window_handle: WindowHandle, **options: Any) -> None:
        win = window_handle.native
        if window_handle.closed:
            return
        if "title" in options:
            win.title(str(options["title"]))
        if "background" in options and options["background"]:
            bg = str(options["background"])
            win.configure(bg=bg)
            container = getattr(win, "_pyfluent_container", None)
            if container is not None:
                container.configure(bg=bg)
        if "width" in options or "height" in options:
            w = int(round(options.get("width", window_handle.bounds.width)))
            h = int(round(options.get("height", window_handle.bounds.height)))
            if "x" in options and "y" in options:
                win.geometry(f"{w}x{h}+{int(options['x'])}+{int(options['y'])}")
            else:
                win.geometry(f"{w}x{h}")
        if "min_width" in options or "min_height" in options:
            mw = int(round(options.get("min_width", 0)))
            mh = int(round(options.get("min_height", 0)))
            win.minsize(mw, mh)
        if "max_width" in options or "max_height" in options:
            xw = options.get("max_width", math.inf)
            xh = options.get("max_height", math.inf)
            if not math.isinf(xw) and not math.isinf(xh):
                win.maxsize(int(round(xw)), int(round(xh)))
        if "topmost" in options:
            win.attributes("-topmost", bool(options["topmost"]))
        if "alpha" in options:
            try:
                win.attributes("-alpha", float(options["alpha"]))
            except tk.TclError:
                pass
        if "resizable" in options:
            rx, ry = options["resizable"]
            win.resizable(bool(rx), bool(ry))
        if "dark_titlebar" in options:
            apply_windows_titlebar_theme(win, bool(options["dark_titlebar"]))
        if "theme_refresh" in options:
            self._ttk_renderer.apply_theme(win)

    def _resolve_master(self, owner: Any) -> tk.Misc:
        parent = getattr(owner, "parent", None)
        while parent is not None:
            host = getattr(parent, "_host", None)
            if host is not None and host.native is not None:
                return host.metadata.get("content_container", host.native)
            parent = getattr(parent, "parent", None)
        win = getattr(owner, "_window", None)
        if win is not None and getattr(win, "_window_handle", None) is not None:
            native_win = win._window_handle.native
            return getattr(native_win, "_pyfluent_container", native_win)
        return self._ensure_root()

    def create_widget(self, kind: str, owner: Any, **options: Any) -> WidgetHandle:
        master = options.pop("master", None) or self._resolve_master(owner)
        palette = ThemeManager.instance().palette

        if kind == "entry":
            widget: tk.Widget = tk.Entry(
                master,
                bd=0,
                highlightthickness=0,
                relief="flat",
                bg=palette.input_background,
                fg=palette.text_primary,
                insertbackground=palette.text_primary,
                **options,
            )
        elif kind == "text":
            widget = tk.Text(
                master,
                bd=0,
                highlightthickness=0,
                relief="flat",
                bg=palette.input_background,
                fg=palette.text_primary,
                insertbackground=palette.text_primary,
                wrap="word",
                **options,
            )
        elif kind == "frame":
            widget = tk.Frame(master, bg=palette.background, bd=0, highlightthickness=0, **options)
        else:
            widget = tk.Canvas(
                master,
                bg=palette.background,
                bd=0,
                highlightthickness=0,
                takefocus=0,
                **options,
            )

        handle = WidgetHandle(kind=kind, native=widget, owner=owner)
        self._bind_standard_events(widget, owner)
        return handle

    def _bind_standard_events(self, widget: tk.Widget, owner: Any) -> None:
        def _pointer_args(ev: tk.Event[Any], btn: PointerButton = PointerButton.NONE) -> PointerEventArgs:
            state = int(getattr(ev, "state", 0))
            return PointerEventArgs(
                position=Point(float(getattr(ev, "x", 0)), float(getattr(ev, "y", 0))),
                button=btn,
                shift_pressed=bool(state & 0x1),
                ctrl_pressed=bool(state & 0x4),
                alt_pressed=bool(state & 0x8),
            )

        def _on_enter(ev: tk.Event[Any]) -> None:
            if hasattr(owner, "_handle_pointer_enter"):
                owner._handle_pointer_enter(_pointer_args(ev))
            tip = getattr(owner, "tool_tip", None)
            if tip:
                self._schedule_tooltip(widget, tip)

        def _on_leave(ev: tk.Event[Any]) -> None:
            self._hide_tooltip()
            if hasattr(owner, "_handle_pointer_exit"):
                owner._handle_pointer_exit(_pointer_args(ev))

        def _on_press(ev: tk.Event[Any]) -> None:
            self._hide_tooltip()
            if hasattr(owner, "_handle_pointer_press"):
                owner._handle_pointer_press(_pointer_args(ev, PointerButton.LEFT))

        def _on_release(ev: tk.Event[Any]) -> None:
            if hasattr(owner, "_handle_pointer_release"):
                owner._handle_pointer_release(_pointer_args(ev, PointerButton.LEFT))

        def _on_key_press(ev: tk.Event[Any]) -> None:
            if hasattr(owner, "_handle_key_down"):
                state = int(getattr(ev, "state", 0))
                owner._handle_key_down(
                    KeyEventArgs(
                        key=str(getattr(ev, "keysym", "")),
                        key_code=int(getattr(ev, "keycode", 0)),
                        char=str(getattr(ev, "char", "")),
                        shift_pressed=bool(state & 0x1),
                        ctrl_pressed=bool(state & 0x4),
                        alt_pressed=bool(state & 0x8),
                    )
                )

        def _on_key_release(ev: tk.Event[Any]) -> None:
            if hasattr(owner, "_handle_key_up"):
                state = int(getattr(ev, "state", 0))
                owner._handle_key_up(
                    KeyEventArgs(
                        key=str(getattr(ev, "keysym", "")),
                        key_code=int(getattr(ev, "keycode", 0)),
                        char=str(getattr(ev, "char", "")),
                        shift_pressed=bool(state & 0x1),
                        ctrl_pressed=bool(state & 0x4),
                        alt_pressed=bool(state & 0x8),
                    )
                )

        def _on_focus_in(ev: tk.Event[Any]) -> None:
            if ev.widget is not widget or not getattr(owner, "focusable", False):
                return
            win = getattr(owner, "_window", None)
            if win is not None and hasattr(win, "_set_focused_element"):
                win._set_focused_element(owner, reason="native")
            elif hasattr(owner, "_set_focus_state"):
                owner._set_focus_state(True, reason="native")

        def _on_focus_out(ev: tk.Event[Any]) -> None:
            if ev.widget is not widget:
                return
            if hasattr(owner, "_set_focus_state"):
                owner._set_focus_state(False, reason="native")

        def _route_scroll(delta_units: float) -> None:
            cur = owner
            visited: set[int] = set()
            while cur is not None and id(cur) not in visited:
                visited.add(id(cur))
                if hasattr(cur, "_handle_mouse_scroll"):
                    if cur._handle_mouse_scroll(delta_units):
                        return
                cur = getattr(cur, "parent", None)

        widget.bind("<Enter>", _on_enter, add="+")
        widget.bind("<Leave>", _on_leave, add="+")
        widget.bind("<ButtonPress-1>", _on_press, add="+")
        widget.bind("<ButtonRelease-1>", _on_release, add="+")
        widget.bind("<KeyPress>", _on_key_press, add="+")
        widget.bind("<KeyRelease>", _on_key_release, add="+")
        widget.bind("<FocusIn>", _on_focus_in, add="+")
        widget.bind("<FocusOut>", _on_focus_out, add="+")
        widget.bind("<MouseWheel>", lambda ev: _route_scroll(get_platform().input_provider.normalize_scroll_delta(getattr(ev, "delta", 0))), add="+")
        widget.bind("<Button-4>", lambda _ev: _route_scroll(get_platform().input_provider.normalize_scroll_delta(0, True, 4)), add="+")
        widget.bind("<Button-5>", lambda _ev: _route_scroll(get_platform().input_provider.normalize_scroll_delta(0, True, 5)), add="+")

    def _schedule_tooltip(self, widget: tk.Widget, tip: Any) -> None:
        self._hide_tooltip()
        text = getattr(tip, "content", tip)
        if not text:
            return

        def _show() -> None:
            try:
                if not widget.winfo_exists():
                    return
                from pyfluentui.styling.geometry_tokens import GeometryResolver
                from pyfluentui.styling.typography import TypographyTokenResolver

                palette = ThemeManager.instance().palette
                geom = GeometryResolver.resolve("tool_tip")
                tok = TypographyTokenResolver.resolve("tool_tip")
                tw = tk.Toplevel(widget)
                tw.wm_overrideredirect(True)
                x = widget.winfo_rootx() + 8
                y = widget.winfo_rooty() + widget.winfo_height() + 4
                tw.wm_geometry(f"+{x}+{y}")
                lbl = tk.Label(
                    tw,
                    text=str(text),
                    bg=palette.flyout_background,
                    fg=palette.text_primary,
                    highlightbackground=palette.flyout_border,
                    highlightthickness=1,
                    bd=0,
                    padx=int(geom.padding.left),
                    pady=int(geom.padding.top),
                    font=make_tk_font(tok.font_family, tok.font_size, tok.font_weight),
                )
                lbl.pack()
                self._tooltip_win = tw
            except tk.TclError:
                pass

        try:
            self._tooltip_job = widget.after(500, _show)
        except tk.TclError:
            pass

    def _hide_tooltip(self) -> None:
        if self._tooltip_job is not None and self._root is not None:
            try:
                self._root.after_cancel(self._tooltip_job)
            except tk.TclError:
                pass
            self._tooltip_job = None
        if self._tooltip_win is not None:
            try:
                self._tooltip_win.destroy()
            except tk.TclError:
                pass
            self._tooltip_win = None

    def destroy_widget(self, handle: WidgetHandle) -> None:
        try:
            if handle.native is not None:
                handle.native.destroy()
        except tk.TclError:
            pass

    def set_bounds(self, handle: WidgetHandle, rect: Rect) -> None:
        handle.bounds = rect
        if not handle.visible:
            return
        try:
            w = max(1, int(round(rect.width)))
            h = max(1, int(round(rect.height)))
            handle.native.place(x=int(round(rect.x)), y=int(round(rect.y)), width=w, height=h)
        except tk.TclError:
            pass

    def set_visible(self, handle: WidgetHandle, visible: bool) -> None:
        handle.visible = visible
        try:
            if not visible:
                handle.native.place_forget()
            elif handle.bounds.width > 0 or handle.bounds.height > 0:
                self.set_bounds(handle, handle.bounds)
        except tk.TclError:
            pass

    def focus_widget(self, handle: WidgetHandle) -> None:
        try:
            handle.native.focus_set()
        except tk.TclError:
            pass

    def set_cursor(self, handle: WidgetHandle, cursor: str | None) -> None:
        cursor_map = {
            "hand": "hand2",
            "pointer": "hand2",
            "ibeam": "xterm",
            "text": "xterm",
            "arrow": "arrow",
            "wait": "watch",
            "cross": "crosshair",
        }
        tk_cursor = cursor_map.get((cursor or "").lower(), cursor or "")
        try:
            handle.native.configure(cursor=tk_cursor)
        except tk.TclError:
            pass

    def _get_font(self, font_family: str, font_size: float, font_weight: str) -> tkfont.Font:
        if self._root is None:
            self._root = tk.Tk()
            self._root.withdraw()
        self._discover_fonts()
        req_fam = font_family or ""
        logical_w, tk_w = resolve_font_weight(font_weight)
        resolved_fam, px_size, tk_weight = make_tk_font(req_fam, font_size, font_weight)
        key = (resolved_fam, px_size, tk_weight)
        cached = self._font_cache.get(key)
        if cached is not None:
            return cached

        avail = get_available_font_families()
        backend_kind = detect_tk_font_backend(avail)
        font = tkfont.Font(root=self._root, family=resolved_fam, size=px_size, weight=tk_weight)
        act = font.actual()
        met = font.metrics()
        act_fam = str(act.get("family", resolved_fam))
        rejected_fixed = False
        warning = ""

        # Guard against Tk silently falling back to legacy bitmap 'fixed' when UI font requested
        if act_fam.lower() in REJECTED_BITMAP_FONTS or (bool(met.get("fixed", 0)) and resolved_fam.lower() in REJECTED_BITMAP_FONTS):
            rejected_fixed = True
            for cand in FontFallbackProvider.get_ui_chain():
                cand_font = tkfont.Font(root=self._root, family=cand, size=px_size, weight=tk_weight)
                cand_act = cand_font.actual()
                cand_met = cand_font.metrics()
                cand_act_fam = str(cand_act.get("family", cand))
                if cand_act_fam.lower() not in REJECTED_BITMAP_FONTS and not bool(cand_met.get("fixed", 0)):
                    warning = f"Runtime rejected Tk 'fixed' fallback for {req_fam or resolved_fam!r}; resolved via {cand!r} -> {cand_act_fam!r}"
                    font, act, met, act_fam = cand_font, cand_act, cand_met, cand_act_fam
                    resolved_fam = cand_act_fam
                    FontFamilyResolver.register_runtime_fallback(req_fam or resolved_fam, cand_act_fam)
                    break
            else:
                warning = f"Tk resolved {req_fam or resolved_fam!r} to {act_fam!r} under {backend_kind}; no non-fixed runtime fallback available"

        self._font_cache[key] = font
        self._font_cache[(act_fam, px_size, tk_weight)] = font
        FontDiagnostics.instance().record(
            FontResolutionDiagnostic(
                requested_family=req_fam or FontFamilyResolver.preferred_ui_font,
                resolved_family=resolved_fam,
                actual_family=act_fam,
                requested_weight=logical_w,
                resolved_weight=tk_w,
                actual_weight=str(act.get("weight", tk_weight)),
                size_px=abs(px_size),
                ascent=float(met.get("ascent") or 0.0),
                descent=float(met.get("descent") or 0.0),
                linespace=float(met.get("linespace") or 0.0),
                is_fixed_metric=bool(met.get("fixed", 0)),
                fallback_used=(act_fam.lower() != (req_fam or resolved_fam).lower()),
                rejected_fixed=rejected_fixed,
                font_backend=backend_kind,
                platform=FontFallbackProvider._normalize_platform(None),
                warning=warning,
            )
        )
        return font

    def get_resolved_font_info(
        self,
        font_family: str | None,
        font_size: float = 14.0,
        font_weight: str = "normal",
    ) -> FontResolutionDiagnostic:
        """Measure and return the active Tk FontResolutionDiagnostic for inspector displays."""
        req = font_family or ""
        font = self._get_font(req, font_size, font_weight)
        act = font.actual()
        met = font.metrics()
        logical_w, tk_w = resolve_font_weight(font_weight)
        act_fam = str(act.get("family", req))
        return FontResolutionDiagnostic(
            requested_family=req or FontFamilyResolver.preferred_ui_font,
            resolved_family=FontFamilyResolver.resolve(req),
            actual_family=act_fam,
            requested_weight=logical_w,
            resolved_weight=tk_w,
            actual_weight=str(act.get("weight", tk_w)),
            size_px=max(9, int(round(font_size))),
            ascent=float(met.get("ascent") or 0.0),
            descent=float(met.get("descent") or 0.0),
            linespace=float(met.get("linespace") or 0.0),
            is_fixed_metric=bool(met.get("fixed", 0)),
            fallback_used=act_fam.lower() != (req or FontFamilyResolver.preferred_ui_font).lower(),
            rejected_fixed=act_fam.lower() in REJECTED_BITMAP_FONTS,
            font_backend=detect_tk_font_backend(get_available_font_families()),
            platform=FontFallbackProvider._normalize_platform(None),
        )

    def measure_text(
        self,
        text: str,
        font_family: str,
        font_size: float,
        font_weight: str = "normal",
        max_width: float | None = None,
    ) -> Size:
        font = self._get_font(font_family, font_size, font_weight)
        line_h = float(font.metrics("linespace") or max(12, int(font_size * 1.4)))
        if not text:
            return Size(0.0, line_h)

        lines = text.splitlines() or [text]
        if max_width is not None and not math.isinf(max_width) and max_width > 0:
            total_lines = 0
            max_w = 0.0
            for raw_line in lines:
                if not raw_line:
                    total_lines += 1
                    continue
                words = raw_line.split(" ")
                cur = ""
                for word in words:
                    cand = word if not cur else f"{cur} {word}"
                    cw = float(font.measure(cand))
                    if cw <= max_width:
                        cur = cand
                    else:
                        if cur:
                            max_w = max(max_w, float(font.measure(cur)))
                            total_lines += 1
                            cur = word
                        else:
                            # Single word wider than max_width
                            max_w = max(max_w, min(max_width, cw))
                            total_lines += max(1, math.ceil(cw / max_width))
                            cur = ""
                if cur:
                    max_w = max(max_w, float(font.measure(cur)))
                    total_lines += 1
            return Size(max_w, total_lines * line_h)

        max_w = max((float(font.measure(line)) for line in lines), default=0.0)
        return Size(max_w, len(lines) * line_h)

    def invoke_later(self, callback: Callable[[], None]) -> Any:
        if self._root is None:
            callback()
            return None
        try:
            return self._root.after_idle(callback)
        except tk.TclError:
            return None

    def invoke_after(self, delay_ms: int, callback: Callable[[], None]) -> Any:
        if self._root is None:
            return None
        try:
            return self._root.after(max(0, int(delay_ms)), callback)
        except tk.TclError:
            return None

    def cancel_scheduled(self, token: Any) -> None:
        if token is None or self._root is None:
            return
        try:
            self._root.after_cancel(token)
        except tk.TclError:
            pass

    def run_loop(self) -> None:
        root = self._ensure_root()
        root.mainloop()

    def stop_loop(self) -> None:
        if self._root is not None:
            try:
                self._root.quit()
            except tk.TclError:
                pass
