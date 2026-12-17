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
    ToggleSwitch,
)
from pyfluentui.controls._helpers import measure_text_with_backend, resolve_parent_background
from pyfluentui.core import Control, FrameworkElement
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.icons import Symbol
from pyfluentui.layout import ColumnDefinition, Grid, RowDefinition, StackPanel, WrapPanel
from pyfluentui.platforms import get_platform
from pyfluentui.styling import SpacingScale, ThemeManager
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

    def __init__(self, code: str = "", show_line_numbers: bool = True, **kwargs: Any) -> None:
        self.code = code.strip("\n")
        self.show_line_numbers = show_line_numbers
        self._copied = False
        self._copy_rect: Rect | None = None
        super().__init__(**kwargs)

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

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self._copy_rect and self._copy_rect.contains(args.position):
            self._copy_code()

    def measure_override(self, available_size: Size) -> Size:
        lines = self.code.splitlines() or [""]
        h = max(60.0, len(lines) * 19.0 + 36.0)
        max_len = max(len(line) for line in lines)
        return Size(max(320.0, max_len * 7.5 + 72.0), min(320.0, h))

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

        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=6.0, fill=palette.code_background, outline=palette.border_subtle, outline_width=1.0,
        )

        # Copy button top-right
        btn_w = 72.0
        bx = max(8.0, self.actual_width - btn_w - 10.0)
        by = 8.0
        self._copy_rect = Rect(bx, by, btn_w, 26.0)
        renderer.draw_rounded_rect(
            canvas, bx, by, btn_w, 26.0,
            radius=4.0, fill=palette.control_fill, outline=palette.control_border, outline_width=1.0,
        )
        renderer.draw_vector_icon(
            canvas, Symbol.ACCEPT if self._copied else Symbol.COPY, bx + 8.0, by + 6.0, 13.0,
            palette.system_success if self._copied else palette.text_primary,
        )
        renderer.draw_text_aligned(
            canvas, "Copied" if self._copied else "Copy", bx + 24.0, by, btn_w - 28.0, 26.0,
            color=palette.system_success if self._copied else palette.text_primary,
            font=make_tk_font(self.font_family, 11.0, "semibold"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
        )

        mono_font = make_tk_font("Consolas", 12.0, "normal")
        lines = self.code.splitlines() or [""]
        y = 14.0
        gutter_w = 34.0 if self.show_line_numbers else 12.0
        for idx, line in enumerate(lines, start=1):
            if y + 18.0 > self.actual_height - 6.0:
                break
            if self.show_line_numbers:
                renderer.draw_text_aligned(
                    canvas, f"{idx:2d}", 6.0, y, 24.0, 18.0,
                    color=palette.text_disabled, font=mono_font,
                    h_align=HorizontalAlignment.RIGHT, v_align=VerticalAlignment.CENTER,
                )
            # Tokenized syntax spans with exact backend font measurement
            pos = 0
            x = gutter_w + 6.0
            for m in _TOKEN_RE.finditer(line):
                if m.start() > pos:
                    plain = line[pos : m.start()]
                    canvas.create_text(x, y + 9.0, text=plain, fill=palette.text_primary, font=mono_font, anchor="w", tags=("fluent",))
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
                canvas.create_text(x, y + 9.0, text=tok, fill=col, font=mono_font, anchor="w", tags=("fluent",))
                x += measure_text_with_backend(self, tok, "Consolas", 12.0, "normal").width
                pos = m.end()
            if pos < len(line):
                canvas.create_text(x, y + 9.0, text=line[pos:], fill=palette.text_primary, font=mono_font, anchor="w", tags=("fluent",))
            y += 19.0


class PropertySpec:
    """Describes an editable property on a live control in PropertyExplorer."""

    def __init__(
        self,
        name: str,
        label: str,
        editor_kind: str = "bool",  # bool, text, number, choice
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


class PropertyExplorer(StackPanel):
    """Interactive Options sidebar allowing runtime editing of supported control properties."""

    def __init__(self, target: Any, specs: list[PropertySpec], **kwargs: Any) -> None:
        kwargs.setdefault("orientation", Orientation.VERTICAL)
        kwargs.setdefault("spacing", SpacingScale.SPACE_8)
        kwargs.setdefault("padding", Thickness(14.0, 12.0, 14.0, 12.0))
        super().__init__(**kwargs)
        self.target = target
        self.add_child(TextBlock(text="Properties", font_size=13, font_weight="semibold"))

        for spec in specs:
            if not hasattr(target, spec.name):
                continue
            cur = getattr(target, spec.name)
            if spec.editor_kind == "bool":
                chk = CheckBox(content=spec.label, is_checked=bool(cur))

                def _bind_bool(prop_name: str = spec.name) -> Callable[..., None]:
                    def _on(_s: Any, _e: Any) -> None:
                        setattr(target, prop_name, bool(chk_ref.is_checked))
                    return _on

                chk_ref = chk
                chk.checked += _bind_bool()
                chk.unchecked += _bind_bool()
                self.add_child(chk)
            elif spec.editor_kind == "choice":
                opts = [str(o) for o in spec.options]
                cur_str = cur.value if hasattr(cur, "value") else str(cur)
                idx = opts.index(cur_str) if cur_str in opts else 0
                cmb = ComboBox(header=spec.label, items=opts, selected_index=idx)

                def _make_choice(prop_name: str = spec.name, box: ComboBox = cmb) -> Callable[..., None]:
                    def _on(_s: Any, _e: Any) -> None:
                        if box.selected_item is not None:
                            setattr(target, prop_name, box.selected_item)
                    return _on

                cmb.selection_changed += _make_choice()
                self.add_child(cmb)
            elif spec.editor_kind == "number":
                if hasattr(cur, "top_left"):
                    val = float(cur.top_left)
                elif hasattr(cur, "left"):
                    val = float(cur.left)
                else:
                    val = 0.0 if cur is None else float(cur)
                nb = NumberBox(header=spec.label, value=val, minimum=spec.min_val, maximum=spec.max_val, small_change=spec.step)

                def _make_num(prop_name: str = spec.name, box: NumberBox = nb) -> Callable[..., None]:
                    def _on(_s: Any, _e: Any) -> None:
                        setattr(target, prop_name, box.value)
                    return _on

                nb.value_changed += _make_num()
                self.add_child(nb)
            elif spec.editor_kind == "text":
                tb = TextBox(header=spec.label, text="" if cur is None else str(cur), clear_button_enabled=False)

                def _make_txt(prop_name: str = spec.name, box: TextBox = tb) -> Callable[..., None]:
                    def _on(_s: Any, _e: Any) -> None:
                        setattr(target, prop_name, box.text)
                    return _on

                tb.text_changed += _make_txt()
                self.add_child(tb)


class ControlExample(ThemedCard):
    """WinUI 3 Gallery ControlExample card: Title + Preview Area + Property Explorer + Source CodeViewer."""

    def __init__(
        self,
        title: str,
        preview: FrameworkElement,
        code: str,
        property_specs: list[PropertySpec] | None = None,
        target: Any = None,
        description: str = "",
        options_panel: FrameworkElement | None = None,
    ) -> None:
        super().__init__(orientation=Orientation.VERTICAL, spacing=0, padding=0)
        palette = ThemeManager.instance().palette

        # Header strip
        hdr = StackPanel(orientation=Orientation.VERTICAL, spacing=4, padding=(16, 12))
        hdr.add_child(TextBlock(text=title, font_size=15, font_weight="semibold"))
        if description:
            hdr.add_child(TextBlock(text=description, font_size=12, foreground=palette.text_secondary, text_wrapping="wrap"))
        self.add_child(hdr)

        # Split preview + options
        has_options = bool(property_specs) or options_panel is not None
        preview_wrap = StackPanel(
            orientation=Orientation.VERTICAL,
            spacing=8,
            padding=20,
            background=palette.layer_alt,
        )
        if not isinstance(preview, (StackPanel, Grid)) and preview.horizontal_alignment == HorizontalAlignment.STRETCH:
            # Avoid stretching single interactive controls across the full card unless explicitly requested
            pass
        preview_wrap.add_child(preview)

        if has_options:
            body = Grid(column_definitions=[ColumnDefinition("*"), ColumnDefinition(250)])
            body.add_child(preview_wrap, row=0, column=0)
            if options_panel is not None:
                body.add_child(options_panel, row=0, column=1)
            else:
                explorer = PropertyExplorer(target or preview, property_specs or [])
                body.add_child(explorer, row=0, column=1)
            self.add_child(body)
        else:
            self.add_child(preview_wrap)

        # Collapsible source code viewer
        self.add_child(
            Expander(
                header="Source code",
                content=CodeViewer(code=code),
                is_expanded=False,
                padding=Thickness(8.0, 8.0, 8.0, 8.0),
                border_thickness=0,
            )
        )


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

        # Icon badge box
        renderer.draw_rounded_rect(canvas, 16.0, 20.0, 40.0, 40.0, radius=6.0, fill=palette.hero_background, outline="")
        renderer.draw_vector_icon(canvas, self.icon, 26.0, 30.0, 20.0, palette.accent)

        # Text
        renderer.draw_text_aligned(
            canvas, self.title, 68.0, 16.0, self.actual_width - 84.0, 24.0,
            color=palette.text_primary, font=make_tk_font(self.font_family, 14.0, "semibold"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
        )
        renderer.draw_text_aligned(
            canvas, self.subtitle, 68.0, 42.0, self.actual_width - 84.0, 48.0,
            color=palette.text_secondary, font=make_tk_font(self.font_family, 12.0, "normal"),
            h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.TOP,
            wrap_width=self.actual_width - 84.0,
        )


def make_page_header(category: str, title: str, description: str, api_class: str = "", on_home: Callable[[], None] | None = None) -> StackPanel:
    """Build consistent WinUI 3 Gallery page header with breadcrumb, title, description, and API pill."""
    palette = ThemeManager.instance().palette
    hdr = StackPanel(orientation=Orientation.VERTICAL, spacing=6)
    crumbs = ["Home", category, title] if category and category != title else ["Home", title]
    bc = BreadcrumbBar(items_source=crumbs, horizontal_alignment=HorizontalAlignment.LEFT)
    if on_home is not None:
        bc.item_clicked += lambda _s, e: on_home() if e.index == 0 else None
    hdr.add_child(bc)
    hdr.add_child(TextBlock(text=title, font_size=28, font_weight="semibold", horizontal_alignment=HorizontalAlignment.LEFT))
    hdr.add_child(TextBlock(text=description, font_size=14, foreground=palette.text_secondary, text_wrapping="wrap"))
    if api_class:
        pill = StackPanel(
            padding=(10, 4),
            background=palette.surface_secondary,
            border_brush=palette.border_subtle,
            border_thickness=1.0,
            corner_radius=4.0,
            horizontal_alignment=HorizontalAlignment.LEFT,
            children=[TextBlock(text=api_class, font_family="Consolas", font_size=11, foreground=palette.text_secondary)],
        )
        hdr.add_child(pill)
    return hdr
