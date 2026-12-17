"""Reusable WinUI 3 Gallery UI components: CodeViewer, PropertyExplorer, ControlExample, and TileCard."""

from __future__ import annotations

import keyword
import re
from typing import Any, Callable

from pyfluentui.controls import (
    BreadcrumbBar,
    Button,
    CheckBox,
    ComboBox,
    Expander,
    NumberBox,
    Slider,
    TextBlock,
    TextBox,
)
from pyfluentui.controls._helpers import measure_text_with_backend, resolve_interactive_colors, resolve_parent_background
from pyfluentui.core import Control, FrameworkElement, VisualState
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.icons import Symbol
from pyfluentui.layout import ColumnDefinition, Grid, RowDefinition, StackPanel, WrapPanel
from pyfluentui.platforms import get_platform
from pyfluentui.styling import (
    FontFamilyResolver,
    SpacingScale,
    ThemeManager,
    VisualStateManager,
)
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities import (
    CornerRadius,
    HorizontalAlignment,
    Orientation,
    Rect,
    Size,
    Thickness,
    VerticalAlignment,
    Visibility,
)

_TOKEN_RE = re.compile(
    r"(?P<comment>#[^\n]*)"
    r"|(?P<string>\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)"
    r"|(?P<ident>\b[A-Za-z_][A-Za-z0-9_]*\b)"
)
_BUILTINS = {"True", "False", "None", "self", "print", "len", "str", "int", "float", "bool", "list", "dict", "lambda"}


class ThemedCard(StackPanel):
    """Fluent card panel using semantic CardBackground, CardBorder, and subtle elevation."""

    def __init__(self, **kwargs: Any) -> None:
        palette = ThemeManager.instance().palette
        kwargs.setdefault("background", palette.card_background)
        kwargs.setdefault("border_brush", palette.card_border)
        kwargs.setdefault("border_thickness", 1.0)
        kwargs.setdefault("corner_radius", CornerRadius(8.0))
        kwargs.setdefault("elevation", 1)
        super().__init__(**kwargs)

    def on_theme_changed(self) -> None:
        palette = ThemeManager.instance().palette
        self.background = palette.card_background
        self.border_brush = palette.card_border
        super().on_theme_changed()


class CodeViewer(Control):
    """Syntax-highlighted Python code viewer with line numbers, scrolling, and Copy button."""

    _LINE_H = 20.0
    _MAX_VIEWPORT_H = 280.0

    def __init__(self, code: str = "", show_line_numbers: bool = True, **kwargs: Any) -> None:
        self.code = code.strip("\n")
        self.show_line_numbers = show_line_numbers
        self._copied = False
        self._copy_rect: Rect | None = None
        self._scroll_y: float = 0.0
        self._scroll_x: float = 0.0
        self._max_scroll_y: float = 0.0
        self._max_scroll_x: float = 0.0
        self._drag_vscroll = False
        self._drag_start_y = 0.0
        self._drag_start_scroll = 0.0
        self._vtrack_rect: Rect | None = None
        super().__init__(**kwargs)

    def set_code(self, code: str) -> None:
        """Update displayed code and refresh layout/rendering cleanly."""
        self.code = code.strip("\n")
        self._clamp_scroll()
        self.invalidate_measure()
        self.render()

    def _clamp_scroll(self) -> None:
        lines = self.code.splitlines() or [""]
        content_h = len(lines) * self._LINE_H + 28.0
        view_h = max(60.0, self.actual_height if self.actual_height > 0 else min(self._MAX_VIEWPORT_H, content_h))
        self._max_scroll_y = max(0.0, content_h - view_h)
        self._scroll_y = max(0.0, min(self._scroll_y, self._max_scroll_y))

        max_len = max((len(ln) for ln in lines), default=0)
        gutter_w = 38.0 if self.show_line_numbers else 12.0
        content_w = gutter_w + 16.0 + max_len * 7.6 + 80.0
        view_w = max(240.0, self.actual_width if self.actual_width > 0 else 480.0)
        self._max_scroll_x = max(0.0, content_w - view_w)
        self._scroll_x = max(0.0, min(self._scroll_x, self._max_scroll_x))

    def _handle_mouse_scroll(self, delta_units: float) -> bool:
        self._clamp_scroll()
        if self._max_scroll_y <= 0.0:
            return False
        prev = self._scroll_y
        self._scroll_y = max(0.0, min(self._max_scroll_y, self._scroll_y - delta_units * 24.0))
        if abs(self._scroll_y - prev) > 0.1:
            self.render()
        return True

    def _handle_key_down(self, args: Any) -> None:
        super()._handle_key_down(args)
        self._clamp_scroll()
        if args.key == "Down" and self._max_scroll_y > 0:
            self._scroll_y = min(self._max_scroll_y, self._scroll_y + 20.0)
            self.render()
            args.handled = True
        elif args.key == "Up" and self._max_scroll_y > 0:
            self._scroll_y = max(0.0, self._scroll_y - 20.0)
            self.render()
            args.handled = True
        elif args.key == "Right" and self._max_scroll_x > 0:
            self._scroll_x = min(self._max_scroll_x, self._scroll_x + 28.0)
            self.render()
            args.handled = True
        elif args.key == "Left" and self._max_scroll_x > 0:
            self._scroll_x = max(0.0, self._scroll_x - 28.0)
            self.render()
            args.handled = True

    def _copy_code(self) -> None:
        native = self._host.native if self._host is not None else None
        get_platform().clipboard.set_text(self.code, widget=native)
        self._copied = True
        self.render()
        if self._backend is not None:
            self._backend.invoke_after(1500, self._reset_copied)

    def _reset_copied(self) -> None:
        self._copied = False
        if self.is_loaded:
            self.render()

    def _handle_pointer_press(self, args: PointerEventArgs | None = None) -> None:
        super()._handle_pointer_press(args)
        if args is not None and self._vtrack_rect and self._vtrack_rect.contains(args.position):
            self._drag_vscroll = True
            self._drag_start_y = args.position.y
            self._drag_start_scroll = self._scroll_y

    def _handle_pointer_moved(self, args: PointerEventArgs | None = None) -> None:
        super()._handle_pointer_moved(args)
        if self._drag_vscroll and args is not None and self._vtrack_rect and self._max_scroll_y > 0:
            dy = args.position.y - self._drag_start_y
            ratio = dy / max(20.0, self._vtrack_rect.height)
            self._scroll_y = max(0.0, min(self._max_scroll_y, self._drag_start_scroll + ratio * self._max_scroll_y * 1.4))
            self.render()

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        self._drag_vscroll = False
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self._copy_rect and self._copy_rect.contains(args.position):
            self._copy_code()

    def measure_override(self, available_size: Size) -> Size:
        lines = self.code.splitlines() or [""]
        h = max(68.0, len(lines) * self._LINE_H + 28.0)
        max_len = max(len(line) for line in lines)
        return Size(max(300.0, min(available_size.width, max_len * 7.6 + 84.0)), min(self._MAX_VIEWPORT_H, h))

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        self._clamp_scroll()
        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=6.0, fill=palette.code_background, outline=palette.border_subtle, outline_width=1.0,
        )

        mono_font = make_tk_font("Consolas", 12.0, "normal")
        lines = self.code.splitlines() or [""]
        gutter_w = 38.0 if self.show_line_numbers else 12.0
        start_y = 14.0 - self._scroll_y

        for idx, line in enumerate(lines, start=1):
            y = start_y + (idx - 1) * self._LINE_H
            if y + self._LINE_H < 6.0:
                continue
            if y > self.actual_height - 10.0:
                break
            pos = 0
            x = gutter_w + 8.0 - self._scroll_x
            for m in _TOKEN_RE.finditer(line):
                if m.start() > pos:
                    plain = line[pos : m.start()]
                    if x + len(plain) * 8.0 >= gutter_w and x < self.actual_width - 14.0:
                        canvas.create_text(x, y + 9.5, text=plain, fill=palette.text_primary, font=mono_font, anchor="w", tags=("fluent",))
                    x += measure_text_with_backend(self, plain, "Consolas", 12.0, "normal").width
                tok = m.group(0)
                kind = m.lastgroup
                if kind == "comment":
                    col = palette.code_comment
                elif kind == "string":
                    col = palette.code_string
                elif kind == "number":
                    col = palette.code_number
                elif kind == "ident" and keyword.iskeyword(tok):
                    col = palette.code_keyword
                elif kind == "ident" and tok in _BUILTINS:
                    col = palette.code_builtin
                else:
                    col = palette.text_primary
                w_tok = measure_text_with_backend(self, tok, "Consolas", 12.0, "normal").width
                if x + w_tok >= gutter_w and x < self.actual_width - 14.0:
                    canvas.create_text(x, y + 9.5, text=tok, fill=col, font=mono_font, anchor="w", tags=("fluent",))
                x += w_tok
                pos = m.end()
            if pos < len(line):
                rem = line[pos:]
                if x < self.actual_width - 14.0:
                    canvas.create_text(x, y + 9.5, text=rem, fill=palette.text_primary, font=mono_font, anchor="w", tags=("fluent",))

        if self.show_line_numbers:
            canvas.create_rectangle(1.0, 2.0, gutter_w, self.actual_height - 2.0, fill=palette.code_background, outline="", tags=("fluent",))
            for idx in range(1, len(lines) + 1):
                y = start_y + (idx - 1) * self._LINE_H
                if y + self._LINE_H < 6.0 or y > self.actual_height - 10.0:
                    continue
                renderer.draw_text_aligned(
                    canvas, f"{idx:2d}", 6.0, y, 26.0, self._LINE_H - 1.0,
                    color=palette.text_disabled, font=mono_font,
                    h_align=HorizontalAlignment.RIGHT, v_align=VerticalAlignment.CENTER,
                )
            canvas.create_line(gutter_w + 1.0, 8.0, gutter_w + 1.0, self.actual_height - 8.0, fill=palette.border_subtle, tags=("fluent",))

        self._vtrack_rect = None
        if self._max_scroll_y > 0.5 and self.actual_height > 60.0:
            track_x = self.actual_width - 9.0
            track_y = 40.0
            track_h = max(20.0, self.actual_height - 48.0)
            self._vtrack_rect = Rect(track_x - 4.0, track_y, 12.0, track_h)
            total_h = len(lines) * self._LINE_H + 28.0
            thumb_h = max(20.0, track_h * (self.actual_height / max(1.0, total_h)))
            thumb_y = track_y + (track_h - thumb_h) * (self._scroll_y / max(1.0, self._max_scroll_y))
            renderer.draw_rounded_rect(
                canvas, track_x, thumb_y, 4.0, thumb_h,
                radius=2.0, fill=palette.control_elevation_border, outline="",
            )

        if self._max_scroll_x > 1.0 and self.actual_width > 120.0:
            hx0 = gutter_w + 8.0
            hw = max(40.0, self.actual_width - hx0 - 16.0)
            ratio_w = self.actual_width / (self.actual_width + self._max_scroll_x)
            hthumb_w = max(24.0, hw * ratio_w)
            hthumb_x = hx0 + (hw - hthumb_w) * (self._scroll_x / max(1.0, self._max_scroll_x))
            renderer.draw_rounded_rect(
                canvas, hthumb_x, self.actual_height - 6.0, hthumb_w, 3.0,
                radius=1.5, fill=palette.control_elevation_border, outline="",
            )

        btn_w = 76.0
        bx = max(8.0, self.actual_width - btn_w - 10.0)
        by = 8.0
        self._copy_rect = Rect(bx, by, btn_w, 26.0)
        renderer.draw_rounded_rect(
            canvas, bx, by, btn_w, 26.0,
            radius=4.0, fill=palette.control_fill, outline=palette.control_border, outline_width=1.0,
        )
        renderer.draw_vector_icon(
            canvas, Symbol.ACCEPT if self._copied else Symbol.COPY, bx + 8.0, by + 6.5, 13.0,
            palette.system_success if self._copied else palette.text_primary,
        )
        renderer.draw_text_aligned(
            canvas, "Copied" if self._copied else "Copy", bx + 24.0, by, btn_w - 28.0, 26.0,
            color=palette.system_success if self._copied else palette.text_primary,
            font=make_tk_font(self.font_family, 12.0, "semibold"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
        )


class PropertySpec:
    """Describes an editable property on a live control in PropertyExplorer."""

    def __init__(
        self,
        name: str,
        label: str,
        editor_kind: str = "bool",  # bool, text, number, slider, choice, color
        options: list[Any] | None = None,
        min_val: float = 0.0,
        max_val: float = 500.0,
        step: float = 1.0,
    ) -> None:
        self.name = name
        self.label = label
        self.editor_kind = editor_kind
        self.options = options or []
        self.min_val = min_val
        self.max_val = max_val
        self.step = step


class _ColorChip(Control):
    """Compact clickable color swatch used in PropertyExplorer color editors."""

    def __init__(self, hex_color: str, selected: bool = False, on_pick: Callable[[str], None] | None = None) -> None:
        self.hex_color = hex_color
        self.selected = selected
        self._on_pick = on_pick
        super().__init__(width=24.0, height=24.0, cursor="hand", focusable=True)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self._on_pick is not None:
            self._on_pick(self.hex_color)

    def measure_override(self, available_size: Size) -> Size:
        return Size(24.0, 24.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass
        outline = palette.accent if self.selected else (palette.text_primary if self._is_pointer_over else palette.control_border)
        ow = 2.0 if self.selected else 1.0
        renderer.draw_rounded_rect(canvas, 1.0, 1.0, 22.0, 22.0, radius=4.0, fill=self.hex_color, outline=outline, outline_width=ow)


class PropertyExplorer(StackPanel):
    """Interactive Options sidebar allowing runtime editing and resetting of supported properties."""

    def __init__(
        self,
        target: Any,
        specs: list[PropertySpec],
        on_property_changed: Callable[[], None] | None = None,
        **kwargs: Any,
    ) -> None:
        kwargs.setdefault("orientation", Orientation.VERTICAL)
        kwargs.setdefault("spacing", SpacingScale.SPACE_8)
        kwargs.setdefault("padding", Thickness(14.0, 12.0, 14.0, 12.0))
        super().__init__(**kwargs)
        self.target = target
        self.specs = [s for s in specs if hasattr(target, s.name)]
        self._on_property_changed = on_property_changed
        self._defaults: dict[str, Any] = {s.name: getattr(target, s.name) for s in self.specs}
        self._sync_callbacks: list[Callable[[Any], None]] = []
        self._suppressed = False

        self.add_child(TextBlock(text="Properties", font_size=13, font_weight="semibold"))

        palette = ThemeManager.instance().palette
        for spec in self.specs:
            cur = getattr(target, spec.name)
            if spec.editor_kind == "bool":
                chk = CheckBox(content=spec.label, is_checked=bool(cur))

                def _make_bool(prop: str = spec.name, box: CheckBox = chk) -> Callable[..., None]:
                    def _on(_s: Any, _e: Any) -> None:
                        self._apply_value(prop, bool(box.is_checked))
                    return _on

                chk.checked += _make_bool()
                chk.unchecked += _make_bool()
                self._sync_callbacks.append(lambda v, b=chk, p=spec.name: setattr(b, "is_checked", bool(v.get(p))))
                self.add_child(chk)

            elif spec.editor_kind == "choice":
                opts = [str(o) for o in spec.options]
                cur_str = cur.value if hasattr(cur, "value") else str(cur)
                idx = opts.index(cur_str) if cur_str in opts else 0
                cmb = ComboBox(header=spec.label, items=opts, selected_index=idx)

                def _make_choice(prop: str = spec.name, box: ComboBox = cmb) -> Callable[..., None]:
                    def _on(_s: Any, _e: Any) -> None:
                        if box.selected_item is not None:
                            self._apply_value(prop, box.selected_item)
                    return _on

                cmb.selection_changed += _make_choice()
                self._sync_callbacks.append(
                    lambda v, b=cmb, o=opts, p=spec.name: setattr(
                        b, "selected_index", o.index(str(v.get(p).value if hasattr(v.get(p), "value") else v.get(p)))
                        if str(v.get(p).value if hasattr(v.get(p), "value") else v.get(p)) in o else 0
                    )
                )
                self.add_child(cmb)

            elif spec.editor_kind in {"number", "slider"}:
                val = self._extract_scalar(cur)
                if spec.editor_kind == "slider":
                    sl = Slider(
                        header=f"{spec.label}: {val:.0f}",
                        minimum=spec.min_val,
                        maximum=spec.max_val,
                        step_frequency=spec.step,
                        is_snap_to_tick_enabled=True,
                        value=val,
                    )

                    def _make_slider(prop: str = spec.name, lbl: str = spec.label, box: Slider = sl) -> Callable[..., None]:
                        def _on(_s: Any, _e: Any) -> None:
                            box.header = f"{lbl}: {box.value:.0f}"
                            self._apply_value(prop, box.value)
                        return _on

                    sl.value_changed += _make_slider()
                    self._sync_callbacks.append(lambda v, b=sl, p=spec.name: setattr(b, "value", self._extract_scalar(v.get(p))))
                    self.add_child(sl)
                else:
                    nb = NumberBox(header=spec.label, value=val, minimum=spec.min_val, maximum=spec.max_val, small_change=spec.step)

                    def _make_num(prop: str = spec.name, box: NumberBox = nb) -> Callable[..., None]:
                        def _on(_s: Any, _e: Any) -> None:
                            self._apply_value(prop, box.value)
                        return _on

                    nb.value_changed += _make_num()
                    self._sync_callbacks.append(lambda v, b=nb, p=spec.name: setattr(b, "value", self._extract_scalar(v.get(p))))
                    self.add_child(nb)

            elif spec.editor_kind == "text":
                tb = TextBox(header=spec.label, text="" if cur is None else str(cur), clear_button_enabled=False)

                def _make_txt(prop: str = spec.name, box: TextBox = tb) -> Callable[..., None]:
                    def _on(_s: Any, _e: Any) -> None:
                        self._apply_value(prop, box.text)
                    return _on

                tb.text_changed += _make_txt()
                self._sync_callbacks.append(lambda v, b=tb, p=spec.name: setattr(b, "text", "" if v.get(p) is None else str(v.get(p))))
                self.add_child(tb)

            elif spec.editor_kind == "color":
                swatch_list = list(spec.options) if spec.options else [
                    palette.accent, "#107C10", "#D13438", "#8764B8", "#CA5010", "#0078D4"
                ]
                row = StackPanel(orientation=Orientation.VERTICAL, spacing=4)
                row.add_child(TextBlock(text=spec.label, font_size=12, foreground=palette.text_secondary))
                chips = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=6, line_spacing=6)
                cur_hex = cur.color if hasattr(cur, "color") else (str(cur) if cur else "")
                chip_objs: list[_ColorChip] = []

                def _pick_color(hex_val: str, prop: str = spec.name, all_chips: list[_ColorChip] = chip_objs) -> None:
                    self._apply_value(prop, hex_val)
                    for ch in all_chips:
                        ch.selected = ch.hex_color.lower() == hex_val.lower()
                        ch.render()

                for hx in swatch_list:
                    ch = _ColorChip(
                        str(hx),
                        selected=(str(hx).lower() == str(cur_hex).lower()),
                        on_pick=lambda c, fn=_pick_color: fn(c),
                    )
                    chip_objs.append(ch)
                    chips.add_child(ch)
                row.add_child(chips)
                self._sync_callbacks.append(
                    lambda v, all_chips=chip_objs, p=spec.name: [
                        setattr(ch, "selected", ch.hex_color.lower() == str(v.get(p).color if hasattr(v.get(p), "color") else (v.get(p) or "")).lower()) or ch.render()
                        for ch in all_chips
                    ]
                )
                self.add_child(row)

        if self.specs:
            reset_btn = Button(
                content="Reset to default",
                icon=Symbol.REFRESH,
                variant="subtle",
                horizontal_alignment=HorizontalAlignment.LEFT,
                on_click=self.reset_defaults,
            )
            self.add_child(reset_btn)

    @staticmethod
    def _extract_scalar(cur: Any) -> float:
        if hasattr(cur, "top_left"):
            return float(cur.top_left)
        if hasattr(cur, "left"):
            return float(cur.left)
        return 0.0 if cur is None else float(cur)

    def _apply_value(self, prop_name: str, value: Any) -> None:
        if self._suppressed:
            return
        setattr(self.target, prop_name, value)
        if self._on_property_changed is not None:
            self._on_property_changed()

    def reset_defaults(self) -> None:
        """Restore all explored properties on the target back to initial captured values."""
        self._suppressed = True
        try:
            for name, default_val in self._defaults.items():
                setattr(self.target, name, default_val)
            for sync in self._sync_callbacks:
                sync(self._defaults)
        finally:
            self._suppressed = False
        if self._on_property_changed is not None:
            self._on_property_changed()


class ControlInspectorPanel(StackPanel):
    """Displays live resolved font, geometry, color, and VisualState values for a target control."""

    def __init__(self, target: Any, **kwargs: Any) -> None:
        kwargs.setdefault("orientation", Orientation.VERTICAL)
        kwargs.setdefault("spacing", 6.0)
        kwargs.setdefault("padding", Thickness(12.0, 10.0, 12.0, 10.0))
        super().__init__(**kwargs)
        self.target = target
        palette = ThemeManager.instance().palette

        hdr_row = Grid(column_definitions=[ColumnDefinition("*"), ColumnDefinition("auto")])
        hdr_row.add_child(
            TextBlock(text="Live Resolved Control Metrics", font_size=13, font_weight="semibold"),
            row=0,
            column=0,
        )
        hdr_row.add_child(
            Button(content="Refresh", icon=Symbol.REFRESH, variant="subtle", on_click=self.refresh),
            row=0,
            column=1,
        )
        self.add_child(hdr_row)

        self._rows_grid = Grid(
            column_definitions=[ColumnDefinition(140), ColumnDefinition("*"), ColumnDefinition(140), ColumnDefinition("*")],
            row_spacing=4.0,
            column_spacing=12.0,
        )
        self._value_blocks: dict[str, TextBlock] = {}
        fields = [
            ("font", "Font Family / Size"),
            ("bounds", "Actual Size (W x H)"),
            ("radius", "CornerRadius"),
            ("padding", "Border / Padding"),
            ("colors", "Fill / Foreground"),
            ("state", "VisualState"),
        ]
        self._rows_grid.row_definitions = [RowDefinition("auto") for _ in range((len(fields) + 1) // 2)]
        for i, (key, label) in enumerate(fields):
            r = i // 2
            c_base = (i % 2) * 2
            lbl_tb = TextBlock(text=label, font_size=12, foreground=palette.text_secondary)
            val_tb = TextBlock(text="—", font_family="Consolas", font_size=12, horizontal_alignment=HorizontalAlignment.LEFT)
            self._value_blocks[key] = val_tb
            self._rows_grid.add_child(lbl_tb, row=r, column=c_base)
            self._rows_grid.add_child(val_tb, row=r, column=c_base + 1)

        self.add_child(self._rows_grid)
        self.refresh()

    def refresh(self) -> None:
        """Read actual resolved values directly from target control."""
        t = self.target
        if t is None:
            return
        palette = ThemeManager.instance().palette
        req_fam = getattr(t, "font_family", None)
        res_fam = FontFamilyResolver.resolve(req_fam) if req_fam is not None else "N/A"
        f_sz = getattr(t, "font_size", None)
        f_wt = getattr(t, "font_weight", "normal")
        backend = getattr(t, "_backend", None)
        if req_fam is not None and f_sz is not None and backend is not None and hasattr(backend, "get_resolved_font_info"):
            diag = backend.get_resolved_font_info(req_fam, float(f_sz), str(f_wt))
            font_str = f"{diag.actual_family} {diag.size_px}px {diag.requested_weight}->{diag.actual_weight} ({diag.font_backend})"
        else:
            font_str = f"{res_fam} {int(round(f_sz))}px {f_wt}" if f_sz is not None else res_fam

        w = getattr(t, "actual_width", 0.0)
        h = getattr(t, "actual_height", 0.0)
        bounds_str = f"{w:.1f} x {h:.1f} px"

        cr = getattr(t, "corner_radius", None)
        if hasattr(cr, "top_left"):
            cr_str = f"{cr.top_left:g}, {cr.top_right:g}, {cr.bottom_right:g}, {cr.bottom_left:g}"
        else:
            cr_str = str(cr) if cr is not None else "0"

        bt = getattr(t, "border_thickness", None)
        bt_str = f"{bt.left:g}" if hasattr(bt, "left") else str(bt or 0)
        pad = getattr(t, "padding", None)
        pad_str = f"{pad.left:g},{pad.top:g},{pad.right:g},{pad.bottom:g}" if hasattr(pad, "left") else str(pad or 0)

        if isinstance(t, Control):
            fill, _b, fg, _e = resolve_interactive_colors(
                t, accent_style=bool(getattr(t, "accent", False)), variant=str(getattr(t, "variant", "default"))
            )
            states = ", ".join(VisualStateManager.get_active_states(t))
        else:
            fill = resolve_brush_color(getattr(t, "background", None), palette.card_background)
            fg = resolve_brush_color(getattr(t, "foreground", None), palette.text_primary)
            states = "Normal"

        self._value_blocks["font"].text = font_str
        self._value_blocks["bounds"].text = bounds_str
        self._value_blocks["radius"].text = f"{cr_str} px"
        self._value_blocks["padding"].text = f"B:{bt_str}px | P:{pad_str}"
        self._value_blocks["colors"].text = f"{fill.upper()} / {fg.upper()}"
        self._value_blocks["state"].text = states


def make_visual_states_strip(factory: Callable[[VisualState], FrameworkElement]) -> WrapPanel:
    """Create a 5-state horizontal strip showcasing Normal, PointerOver, Pressed, Focused, Disabled."""
    palette = ThemeManager.instance().palette
    strip = WrapPanel(orientation=Orientation.HORIZONTAL, item_spacing=16, line_spacing=12)
    specs = [
        ("Normal", VisualState.NORMAL),
        ("PointerOver", VisualState.POINTER_OVER),
        ("Pressed", VisualState.PRESSED),
        ("Focused", VisualState.FOCUSED),
        ("Disabled", VisualState.DISABLED),
    ]
    for title, st in specs:
        ctrl = factory(st)
        if isinstance(ctrl, Control):
            ctrl.is_hit_test_visible = False
            ctrl._preview_visual_state = st  # type: ignore[attr-defined]
            if st == VisualState.DISABLED:
                ctrl.is_enabled = False
            elif st == VisualState.POINTER_OVER:
                ctrl._is_pointer_over = True
            elif st == VisualState.PRESSED:
                ctrl._is_pointer_over = True
                ctrl._is_pressed = True
            elif st == VisualState.FOCUSED:
                ctrl._local_values[Control.is_focused_property] = True  # type: ignore[attr-defined]
        cell = StackPanel(
            orientation=Orientation.VERTICAL,
            spacing=6,
            padding=(10, 8),
            background=palette.card_background,
            border_brush=palette.border_subtle,
            border_thickness=1.0,
            corner_radius=6.0,
            children=[
                TextBlock(text=title, font_size=12, foreground=palette.text_secondary, horizontal_alignment=HorizontalAlignment.CENTER),
                ctrl,
            ],
        )
        strip.add_child(cell)
    return strip


class ControlExample(ThemedCard):
    """WinUI 3 Gallery ControlExample card: Title + Responsive Preview/Options + Inspector + Source CodeViewer."""

    _NARROW_BREAKPOINT = 680.0

    def __init__(
        self,
        title: str,
        preview: FrameworkElement,
        code: str = "",
        property_specs: list[PropertySpec] | None = None,
        target: Any = None,
        description: str = "",
        options_panel: FrameworkElement | None = None,
        code_builder: Callable[[Any], str] | None = None,
    ) -> None:
        super().__init__(orientation=Orientation.VERTICAL, spacing=0, padding=0)
        palette = ThemeManager.instance().palette
        self._target_ref = target or preview
        self._code_builder = code_builder
        initial_code = code_builder(self._target_ref) if callable(code_builder) else code

        hdr = StackPanel(orientation=Orientation.VERTICAL, spacing=4, padding=(16, 12))
        hdr.add_child(TextBlock(text=title, font_size=15, font_weight="semibold"))
        if description:
            hdr.add_child(TextBlock(text=description, font_size=12, foreground=palette.text_secondary, text_wrapping="wrap"))
        self.add_child(hdr)

        has_options = bool(property_specs) or options_panel is not None
        self._preview_wrap = StackPanel(
            orientation=Orientation.VERTICAL,
            spacing=8,
            padding=20,
            background=palette.layer_alt,
        )
        self._preview_wrap.add_child(preview)

        self._code_viewer = CodeViewer(code=initial_code)
        self._body_grid: Grid | None = None
        self._options_widget: FrameworkElement | None = None
        self._is_stacked = False

        if has_options:
            self._body_grid = Grid(column_definitions=[ColumnDefinition("*"), ColumnDefinition(256)], row_definitions=[RowDefinition("auto")])
            self._body_grid.add_child(self._preview_wrap, row=0, column=0)
            if options_panel is not None:
                self._options_widget = options_panel
            else:
                self._options_widget = PropertyExplorer(
                    self._target_ref,
                    property_specs or [],
                    on_property_changed=self._sync_live_code,
                )
            self._body_grid.add_child(self._options_widget, row=0, column=1)
            self.add_child(self._body_grid)
        else:
            self.add_child(self._preview_wrap)

        self._inspector: ControlInspectorPanel | None = None
        if target is not None or property_specs:
            self._inspector = ControlInspectorPanel(self._target_ref)
            self.add_child(
                Expander(
                    header="Control Inspector (Resolved Typography, Geometry & State)",
                    content=self._inspector,
                    is_expanded=False,
                    padding=Thickness(8.0, 4.0, 8.0, 4.0),
                    border_thickness=0,
                )
            )

        self.add_child(
            Expander(
                header="Source code",
                content=self._code_viewer,
                is_expanded=False,
                padding=Thickness(8.0, 8.0, 8.0, 8.0),
                border_thickness=0,
            )
        )

    def _sync_live_code(self) -> None:
        if callable(self._code_builder):
            self._code_viewer.set_code(self._code_builder(self._target_ref))
        if self._inspector is not None:
            self._inspector.refresh()

    def arrange_override(self, final_size: Size) -> Size:
        res = super().arrange_override(final_size)
        if self._inspector is not None and self._target_ref is not None:
            w = getattr(self._target_ref, "actual_width", 0.0)
            h = getattr(self._target_ref, "actual_height", 0.0)
            self._inspector._value_blocks["bounds"].text = f"{w:.1f} x {h:.1f} px"
        return res

    def measure_override(self, available_size: Size) -> Size:
        if self._body_grid is not None and self._options_widget is not None:
            want_stacked = available_size.width < self._NARROW_BREAKPOINT
            if want_stacked != self._is_stacked:
                self._is_stacked = want_stacked
                if want_stacked:
                    self._body_grid.column_definitions = [ColumnDefinition("*")]
                    self._body_grid.row_definitions = [RowDefinition("auto"), RowDefinition("auto")]
                    Grid.set_row(self._options_widget, 1)
                    Grid.set_column(self._options_widget, 0)
                else:
                    self._body_grid.column_definitions = [ColumnDefinition("*"), ColumnDefinition(256)]
                    self._body_grid.row_definitions = [RowDefinition("auto")]
                    Grid.set_row(self._options_widget, 0)
                    Grid.set_column(self._options_widget, 1)
        return super().measure_override(available_size)

    def on_theme_changed(self) -> None:
        palette = ThemeManager.instance().palette
        self._preview_wrap.background = palette.layer_alt
        super().on_theme_changed()


class GalleryTileCard(Control):
    """Clickable WinUI 3 Gallery Home/Category tile with vector icon badge, title, and description."""

    def __init__(
        self,
        title: str,
        subtitle: str,
        icon: Any,
        on_activate: Callable[[], None],
        badge: str = "",
        **kwargs: Any,
    ) -> None:
        kwargs.setdefault("width", 268.0)
        kwargs.setdefault("height", 108.0)
        kwargs.setdefault("cursor", "hand")
        self.title = title
        self.subtitle = subtitle
        self.icon = icon
        self.badge = badge
        self._on_activate = on_activate
        super().__init__(**kwargs)

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and self._is_pointer_over and self.is_enabled:
            self._on_activate()

    def measure_override(self, available_size: Size) -> Size:
        return Size(268.0, 108.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        fill = palette.control_fill_secondary if self._is_pointer_over else palette.card_background
        border = palette.accent if self._is_pointer_over else palette.card_border
        if hasattr(renderer, "draw_elevation_shadow"):
            renderer.draw_elevation_shadow(canvas, 0, 0, self.actual_width - 1, self.actual_height - 1, radius=8.0, shadow_color=palette.shadow_subtle, layers=1)
        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width - 1.0, self.actual_height - 1.0,
            radius=8.0, fill=fill, outline=border, outline_width=1.0,
        )

        renderer.draw_rounded_rect(canvas, 16.0, 20.0, 40.0, 40.0, radius=6.0, fill=palette.hero_background, outline="")
        renderer.draw_vector_icon(canvas, self.icon, 26.0, 30.0, 20.0, palette.accent)

        if self.badge:
            bw = max(40.0, len(self.badge) * 6.5 + 14.0)
            renderer.draw_rounded_rect(
                canvas, self.actual_width - bw - 12.0, 12.0, bw, 18.0,
                radius=9.0, fill=palette.hero_background, outline=palette.border_subtle, outline_width=1.0,
            )
            renderer.draw_text_aligned(
                canvas, self.badge, self.actual_width - bw - 12.0, 12.0, bw, 18.0,
                color=palette.accent, font=make_tk_font(self.font_family, 10.0, "semibold"),
                h_align=HorizontalAlignment.CENTER, v_align=VerticalAlignment.CENTER,
            )

        title_max_w = self.actual_width - (140.0 if self.badge else 84.0)
        renderer.draw_text_aligned(
            canvas, self.title, 68.0, 16.0, max(40.0, title_max_w), 24.0,
            color=palette.text_primary, font=make_tk_font(self.font_family, 14.0, "semibold"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
        )
        renderer.draw_text_aligned(
            canvas, self.subtitle, 68.0, 42.0, self.actual_width - 84.0, 52.0,
            color=palette.text_secondary, font=make_tk_font(self.font_family, 12.0, "normal"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.TOP,
            wrap_width=self.actual_width - 84.0,
        )


def make_page_header(
    category: str,
    title: str,
    description: str,
    api_class: str = "",
    on_home: Callable[[], None] | None = None,
    is_favorite: bool = False,
    on_toggle_favorite: Callable[[bool], None] | None = None,
) -> StackPanel:
    """Build consistent WinUI 3 Gallery page header with breadcrumb, title, favorite star, and API pill."""
    palette = ThemeManager.instance().palette
    hdr = StackPanel(orientation=Orientation.VERTICAL, spacing=6)
    crumbs = ["Home", category, title] if category and category != title else ["Home", title]
    bc = BreadcrumbBar(items_source=crumbs, horizontal_alignment=HorizontalAlignment.LEFT)
    if on_home is not None:
        bc.item_clicked += lambda _s, e: on_home() if e.index == 0 else None
    hdr.add_child(bc)

    title_row = Grid(column_definitions=[ColumnDefinition("*"), ColumnDefinition("auto")])
    title_row.add_child(
        TextBlock(text=title, font_size=28, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT),
        row=0,
        column=0,
    )
    if on_toggle_favorite is not None:
        state = {"fav": is_favorite}
        fav_btn = Button(
            content="Pinned" if state["fav"] else "Favorite",
            icon=Symbol.STAR,
            variant="subtle",
            accent=state["fav"],
        )

        def _toggle_fav() -> None:
            state["fav"] = not state["fav"]
            fav_btn.content = "Pinned" if state["fav"] else "Favorite"
            fav_btn.accent = state["fav"]
            on_toggle_favorite(state["fav"])

        fav_btn.click += _toggle_fav
        title_row.add_child(fav_btn, row=0, column=1)
    hdr.add_child(title_row)

    hdr.add_child(TextBlock(text=description, font_size=14, foreground=palette.text_secondary, text_wrapping="wrap"))
    if api_class:
        pill = StackPanel(
            padding=(10, 4),
            background=palette.surface_secondary,
            border_brush=palette.border_subtle,
            border_thickness=1.0,
            corner_radius=4.0,
            horizontal_alignment=HorizontalAlignment.LEFT,
            children=[TextBlock(text=api_class, font_family="Consolas", font_size=12, foreground=palette.text_secondary)],
        )
        hdr.add_child(pill)
    return hdr
