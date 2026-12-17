"""Dedicated Fluent Design control renderers for CheckBox, RadioButton, and ProgressRing."""

from __future__ import annotations

import math
from collections import OrderedDict
from typing import Any

from pyfluentui.core.control import VisualState
from pyfluentui.styling.brushes import resolve_brush_color
from pyfluentui.styling.geometry_tokens import GeometryResolver
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, VerticalAlignment
from pyfluentui.utilities.helpers import parse_hex_color

try:
    from PIL import Image, ImageDraw, ImageTk

    _HAS_PIL = True
except ImportError:
    _HAS_PIL = False


_INDICATOR_IMAGE_CACHE: OrderedDict[tuple[Any, ...], Any] = OrderedDict()
_MAX_INDICATOR_CACHE = 256


def _put_cached_image(key: tuple[Any, ...], factory: Any) -> Any:
    if key in _INDICATOR_IMAGE_CACHE:
        _INDICATOR_IMAGE_CACHE.move_to_end(key)
        return _INDICATOR_IMAGE_CACHE[key]
    img = factory()
    _INDICATOR_IMAGE_CACHE[key] = img
    if len(_INDICATOR_IMAGE_CACHE) > _MAX_INDICATOR_CACHE:
        _INDICATOR_IMAGE_CACHE.popitem(last=False)
    return img


def clear_indicator_cache() -> None:
    """Clear cached indicator sprites (primarily for tests/theme reloads)."""
    _INDICATOR_IMAGE_CACHE.clear()


def _rgba(color: str, fallback: tuple[int, int, int, int] = (0, 0, 0, 0)) -> tuple[int, int, int, int]:
    if not color or color == "transparent":
        return fallback
    try:
        return parse_hex_color(color)
    except ValueError:
        return fallback


def draw_fluent_focus_ring(
    renderer: Any,
    canvas: Any,
    width: float,
    height: float,
    outer_color: str,
    inner_color: str | None = None,
    corner_radius: float = 4.0,
) -> None:
    """Draw a WinUI 3 dual-stroke keyboard focus visual cleanly inside control bounds."""
    usable_w = max(4.0, width - 1.0)
    usable_h = max(4.0, height - 1.0)
    if inner_color and inner_color != "transparent":
        renderer.draw_rounded_rect(
            canvas,
            1.5,
            1.5,
            max(2.0, usable_w - 3.0),
            max(2.0, usable_h - 3.0),
            radius=max(1.0, corner_radius - 1.0),
            fill="",
            outline=inner_color,
            outline_width=1.0,
        )
    renderer.draw_rounded_rect(
        canvas,
        0.5,
        0.5,
        max(2.0, usable_w - 1.0),
        max(2.0, usable_h - 1.0),
        radius=corner_radius,
        fill="",
        outline=outer_color,
        outline_width=1.8,
    )


class CheckBoxRenderer:
    """Dedicated WinUI 3 CheckBox renderer with 4x supersampled indicator & vector fallback."""

    def render(self, control: Any, backend: Any, host: Any, parent_bg: str) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = control.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        geom = GeometryResolver.resolve("check_box")
        state = control.current_visual_state
        box = geom.indicator_size
        bx = max(3.0, control.padding.left)
        by = max(2.0, (control.actual_height - box) / 2.0)
        usable_w = max(1.0, control.actual_width - 1.0)
        checked_state = control.is_checked  # True, False, None
        active = checked_state is True or checked_state is None

        if not control.is_enabled:
            if active:
                box_fill = palette.indicator_selected_background_disabled
                box_border = palette.indicator_selected_border_disabled
                glyph_color = palette.checkmark_color_disabled
            else:
                box_fill = palette.indicator_background_disabled
                if box_fill == "transparent":
                    box_fill = parent_bg
                box_border = palette.indicator_border_disabled
                glyph_color = palette.checkmark_color_disabled
            text_fg = palette.text_disabled
        elif active:
            if state == VisualState.PRESSED:
                box_fill = palette.indicator_selected_background_pressed
                box_border = palette.indicator_selected_border_pressed
            elif state == VisualState.POINTER_OVER:
                box_fill = palette.indicator_selected_background_hover
                box_border = palette.indicator_selected_border_hover
            else:
                box_fill = palette.indicator_selected_background
                box_border = palette.indicator_selected_border
            glyph_color = palette.checkmark_color
            text_fg = resolve_brush_color(control.foreground, palette.text_primary)
        else:
            if state == VisualState.PRESSED:
                box_fill = palette.indicator_background_pressed
                box_border = palette.indicator_border_pressed
            elif state == VisualState.POINTER_OVER:
                box_fill = palette.indicator_background_hover
                box_border = palette.indicator_border_hover
            else:
                box_fill = palette.indicator_background
                box_border = palette.indicator_border
            glyph_color = palette.checkmark_color
            text_fg = resolve_brush_color(control.foreground, palette.text_primary)

        if control.is_focused and control.is_enabled:
            draw_fluent_focus_ring(
                renderer,
                canvas,
                control.actual_width,
                control.actual_height,
                palette.focus_stroke,
                palette.focus_stroke_inner,
                corner_radius=4.0,
            )

        border_w = 1.0
        state_key = "checked" if checked_state is True else ("indeterminate" if checked_state is None else "unchecked")
        self._draw_indicator(
            renderer=renderer,
            canvas=canvas,
            x=bx,
            y=by,
            size=box,
            radius=geom.corner_radius.top_left,
            fill=box_fill,
            border=box_border,
            border_w=border_w,
            glyph_color=glyph_color,
            state_key=state_key,
            pressed=(state == VisualState.PRESSED and control.is_enabled),
        )

        text = "" if control.content is None else str(control.content)
        if text:
            text_x = bx + box + geom.icon_spacing
            text_w = max(0.0, usable_w - text_x - max(2.0, control.padding.right))
            renderer.draw_text_aligned(
                canvas,
                text=text,
                x=text_x,
                y=0.0,
                width=text_w,
                height=control.actual_height,
                color=text_fg,
                font=make_tk_font(control.font_family, control.font_size, control.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

    def _draw_indicator(
        self,
        renderer: Any,
        canvas: Any,
        x: float,
        y: float,
        size: float,
        radius: float,
        fill: str,
        border: str,
        border_w: float,
        glyph_color: str,
        state_key: str,
        pressed: bool,
    ) -> None:
        sz_px = max(12, int(round(size)))
        if _HAS_PIL and hasattr(canvas, "create_image") and hasattr(canvas, "tk"):
            cache_key = (
                "checkbox",
                sz_px,
                round(radius, 2),
                fill,
                border,
                round(border_w, 2),
                glyph_color,
                state_key,
                pressed,
            )

            def _build() -> Any:
                scale = 4
                w_hi = sz_px * scale
                img = Image.new("RGBA", (w_hi, w_hi), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                pad = 0.5 * scale
                x0, y0 = pad, pad
                x1, y1 = w_hi - pad - 1, w_hi - pad - 1
                rad_hi = radius * scale
                bw_hi = max(1, int(round(border_w * scale)))
                fill_rgba = _rgba(fill)
                border_rgba = _rgba(border)
                draw.rounded_rectangle(
                    [x0, y0, x1, y1],
                    radius=rad_hi,
                    fill=fill_rgba if fill_rgba[3] > 0 else None,
                    outline=border_rgba if border_rgba[3] > 0 else None,
                    width=bw_hi,
                )
                cx = w_hi / 2.0
                cy = w_hi / 2.0
                g_rgba = _rgba(glyph_color, (255, 255, 255, 255))
                if state_key == "checked":
                    # WinUI 3 asymmetric checkmark geometry (scaled for 20x20 box -> 4x AA)
                    k = 0.92 if pressed else 1.0
                    p1 = (cx - 4.3 * scale * k, cy + 0.15 * scale * k)
                    p2 = (cx - 1.2 * scale * k, cy + 3.3 * scale * k)
                    p3 = (cx + 4.5 * scale * k, cy - 3.1 * scale * k)
                    sw = max(2, int(round(1.85 * scale)))
                    draw.line([p1, p2], fill=g_rgba, width=sw)
                    draw.line([p2, p3], fill=g_rgba, width=sw)
                    # Round line caps & elbow cleanly at 4x
                    r_cap = sw / 2.0
                    for px, py in (p1, p2, p3):
                        draw.ellipse([px - r_cap, py - r_cap, px + r_cap, py + r_cap], fill=g_rgba)
                elif state_key == "indeterminate":
                    half_w = 4.0 * scale
                    bar_h = 1.0 * scale
                    draw.rounded_rectangle(
                        [cx - half_w, cy - bar_h, cx + half_w, cy + bar_h],
                        radius=bar_h,
                        fill=g_rgba,
                    )
                small = img.resize((sz_px, sz_px), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(small, master=canvas)

            try:
                photo = _put_cached_image(cache_key, _build)
                refs = getattr(canvas, "_fluent_img_refs", None)
                if refs is None:
                    refs = []
                    canvas._fluent_img_refs = refs
                else:
                    refs.clear()
                refs.append(photo)
                canvas.create_image(x, y, image=photo, anchor="nw", tags=("fluent",))
                return
            except Exception:
                pass

        # Pure Tkinter Canvas vector fallback (zero external dependencies)
        renderer.draw_rounded_rect(
            canvas,
            x,
            y,
            size,
            size,
            radius=radius,
            fill=fill,
            outline=border,
            outline_width=border_w,
        )
        cx = x + size / 2.0
        cy = y + size / 2.0
        if state_key == "checked":
            k = 0.92 if pressed else 1.0
            canvas.create_line(
                cx - 4.3 * k,
                cy + 0.15 * k,
                cx - 1.2 * k,
                cy + 3.3 * k,
                cx + 4.5 * k,
                cy - 3.1 * k,
                fill=glyph_color,
                width=1.8,
                capstyle="round",
                joinstyle="round",
                tags=("fluent",),
            )
        elif state_key == "indeterminate":
            canvas.create_line(
                cx - 4.0,
                cy,
                cx + 4.0,
                cy,
                fill=glyph_color,
                width=2.0,
                capstyle="round",
                tags=("fluent",),
            )


class RadioButtonRenderer:
    """Dedicated WinUI 3 RadioButton circular indicator & inner dot renderer."""

    def render(self, control: Any, backend: Any, host: Any, parent_bg: str) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = control.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        geom = GeometryResolver.resolve("radio_button")
        state = control.current_visual_state
        dia = geom.indicator_size
        bx = max(3.0, control.padding.left)
        by = max(2.0, (control.actual_height - dia) / 2.0)
        usable_w = max(1.0, control.actual_width - 1.0)
        selected = bool(control.is_checked)

        dot_radius = 0.0
        dot_fill = ""
        border_w = 1.0

        if not control.is_enabled:
            if selected:
                ring_fill = palette.indicator_selected_background_disabled
                ring_outline = palette.indicator_selected_border_disabled
                dot_fill = palette.radio_inner_dot_color_disabled
                dot_radius = 5.0
            else:
                ring_fill = palette.indicator_background_disabled
                if ring_fill == "transparent":
                    ring_fill = parent_bg
                ring_outline = palette.indicator_border_disabled
            text_fg = palette.text_disabled
        elif selected:
            if state == VisualState.PRESSED:
                ring_fill = palette.indicator_selected_background_pressed
                ring_outline = palette.indicator_selected_border_pressed
                dot_radius = 4.2
            elif state == VisualState.POINTER_OVER:
                ring_fill = palette.indicator_selected_background_hover
                ring_outline = palette.indicator_selected_border_hover
                dot_radius = 5.8
            else:
                ring_fill = palette.indicator_selected_background
                ring_outline = palette.indicator_selected_border
                dot_radius = 5.0
            dot_fill = palette.radio_inner_dot_color
            text_fg = resolve_brush_color(control.foreground, palette.text_primary)
        else:
            if state == VisualState.PRESSED:
                ring_fill = palette.indicator_background_pressed
                ring_outline = palette.indicator_border_pressed
                dot_fill = palette.radio_inner_dot_pressed_preview
                dot_radius = 4.0
            elif state == VisualState.POINTER_OVER:
                ring_fill = palette.indicator_background_hover
                ring_outline = palette.indicator_border_hover
            else:
                ring_fill = palette.indicator_background
                ring_outline = palette.indicator_border
            text_fg = resolve_brush_color(control.foreground, palette.text_primary)

        if control.is_focused and control.is_enabled:
            draw_fluent_focus_ring(
                renderer,
                canvas,
                control.actual_width,
                control.actual_height,
                palette.focus_stroke,
                palette.focus_stroke_inner,
                corner_radius=4.0,
            )

        self._draw_radio_indicator(
            canvas=canvas,
            x=bx,
            y=by,
            diameter=dia,
            ring_fill=ring_fill,
            ring_outline=ring_outline,
            border_w=border_w,
            dot_fill=dot_fill,
            dot_radius=dot_radius,
        )

        text = "" if control.content is None else str(control.content)
        if text:
            text_x = bx + dia + geom.icon_spacing
            text_w = max(0.0, usable_w - text_x - max(2.0, control.padding.right))
            renderer.draw_text_aligned(
                canvas,
                text=text,
                x=text_x,
                y=0.0,
                width=text_w,
                height=control.actual_height,
                color=text_fg,
                font=make_tk_font(control.font_family, control.font_size, control.font_weight),
                h_align=HorizontalAlignment.LEFT,
                v_align=VerticalAlignment.CENTER,
            )

    def _draw_radio_indicator(
        self,
        canvas: Any,
        x: float,
        y: float,
        diameter: float,
        ring_fill: str,
        ring_outline: str,
        border_w: float,
        dot_fill: str,
        dot_radius: float,
    ) -> None:
        sz_px = max(12, int(round(diameter)))
        if _HAS_PIL and hasattr(canvas, "create_image") and hasattr(canvas, "tk"):
            cache_key = (
                "radiobutton",
                sz_px,
                ring_fill,
                ring_outline,
                round(border_w, 2),
                dot_fill,
                round(dot_radius, 2),
            )

            def _build() -> Any:
                scale = 4
                w_hi = sz_px * scale
                img = Image.new("RGBA", (w_hi, w_hi), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                pad = 0.5 * scale
                x0, y0 = pad, pad
                x1, y1 = w_hi - pad - 1, w_hi - pad - 1
                bw_hi = max(1, int(round(border_w * scale)))
                f_rgba = _rgba(ring_fill)
                o_rgba = _rgba(ring_outline)
                draw.ellipse(
                    [x0, y0, x1, y1],
                    fill=f_rgba if f_rgba[3] > 0 else None,
                    outline=o_rgba if o_rgba[3] > 0 else None,
                    width=bw_hi,
                )
                if dot_fill and dot_radius > 0.0:
                    cx = (x0 + x1) / 2.0
                    cy = (y0 + y1) / 2.0
                    dr_hi = dot_radius * scale
                    d_rgba = _rgba(dot_fill)
                    if d_rgba[3] > 0:
                        draw.ellipse([cx - dr_hi, cy - dr_hi, cx + dr_hi, cy + dr_hi], fill=d_rgba)
                small = img.resize((sz_px, sz_px), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(small, master=canvas)

            try:
                photo = _put_cached_image(cache_key, _build)
                refs = getattr(canvas, "_fluent_img_refs", None)
                if refs is None:
                    refs = []
                    canvas._fluent_img_refs = refs
                else:
                    refs.clear()
                refs.append(photo)
                canvas.create_image(x, y, image=photo, anchor="nw", tags=("fluent",))
                return
            except Exception:
                pass

        r = diameter / 2.0
        cx = x + r
        cy = y + r
        canvas.create_oval(
            cx - r,
            cy - r,
            cx + r,
            cy + r,
            fill="" if not ring_fill or ring_fill == "transparent" else ring_fill,
            outline=ring_outline,
            width=border_w,
            tags=("fluent",),
        )
        if dot_fill and dot_radius > 0.0:
            canvas.create_oval(
                cx - dot_radius,
                cy - dot_radius,
                cx + dot_radius,
                cy + dot_radius,
                fill=dot_fill,
                outline="",
                tags=("fluent",),
            )


def _smoothstep_tri(phase: float) -> float:
    """Periodic C1 continuous 0 -> 1 -> 0 easing over phase in [0, 1)."""
    p = phase % 1.0
    u = p * 2.0 if p <= 0.5 else (1.0 - p) * 2.0
    return 3.0 * u * u - 2.0 * u * u * u


def _arc_points(cx: float, cy: float, r: float, start_deg: float, sweep_deg: float, steps: int = 44) -> list[float]:
    """Sample clockwise/counter-clockwise circular arc points for rounded-cap Canvas line."""
    n = max(6, min(72, steps))
    pts: list[float] = []
    # Screen coordinates: angle 90 deg = top (cx, cy - r); clockwise decreases angle
    for i in range(n + 1):
        ang = math.radians(start_deg + sweep_deg * (i / n))
        pts.extend([cx + r * math.cos(ang), cy - r * math.sin(ang)])
    return pts


class ProgressRingRenderer:
    """WinUI 3 ProgressRing renderer reusing Canvas items for smooth zero-allocation frames."""

    @staticmethod
    def compute_indeterminate_arc(phase: float) -> tuple[float, float]:
        """Return (start_deg, clockwise_sweep_deg) with seamless periodic WinUI 3 breathing."""
        p = phase % 1.0
        breath = _smoothstep_tri(p)
        min_sweep = 18.0
        max_sweep = 256.0
        sweep = min_sweep + (max_sweep - min_sweep) * breath
        # Head moves at continuous -720 deg/cycle while tail stretches during first half and catches up in second half
        tail_deg = 90.0 - 720.0 * p + (max_sweep - min_sweep) * breath
        return tail_deg, -sweep

    def reset_items(self, control: Any) -> None:
        control._ring_track_id = None
        control._ring_arc_id = None
        control._ring_canvas_id = None

    def render(self, control: Any, backend: Any, host: Any, parent_bg: str) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = control.theme_palette

        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        if not control.is_active:
            renderer.clear(canvas)
            self.reset_items(control)
            return

        size = min(control.actual_width, control.actual_height)
        if size <= 4.0:
            renderer.clear(canvas)
            self.reset_items(control)
            return

        # Proportional WinUI 3 stroke (~10.5% of diameter; 32px -> ~3.4px, 48px -> 5.0px, 64px -> 6.7px)
        stroke_w = max(2.0, round(size * 0.105, 1))
        pad = stroke_w / 2.0 + 1.5
        cx = control.actual_width / 2.0
        cy = control.actual_height / 2.0
        r = max(2.0, size / 2.0 - pad)

        track_color = palette.progress_ring_track
        accent = (
            resolve_brush_color(control.foreground, palette.progress_ring_stroke)
            if control.is_enabled
            else palette.progress_ring_stroke_disabled
        )

        if control.is_indeterminate:
            start_deg, sweep_deg = self.compute_indeterminate_arc(control._phase)
        else:
            span = max(1e-9, control.maximum - control.minimum)
            ratio = max(0.0, min(1.0, (control.value - control.minimum) / span))
            start_deg = 90.0
            sweep_deg = -359.8 * ratio

        # Reuse Canvas items if still attached & valid on this Canvas
        track_id = getattr(control, "_ring_track_id", None)
        arc_id = getattr(control, "_ring_arc_id", None)
        owner_canvas = getattr(control, "_ring_canvas_id", None)
        can_reuse = (
            owner_canvas is canvas
            and track_id is not None
            and hasattr(canvas, "coords")
            and hasattr(canvas, "itemconfigure")
            and track_id in (canvas.find_withtag("pr_track") if hasattr(canvas, "find_withtag") else ())
        )

        if can_reuse:
            try:
                canvas.coords(track_id, cx - r, cy - r, cx + r, cy + r)
                canvas.itemconfigure(track_id, outline=track_color, width=stroke_w)
                if abs(sweep_deg) > 0.5:
                    steps = max(12, int(abs(sweep_deg) / 6.0))
                    pts = _arc_points(cx, cy, r, start_deg, sweep_deg, steps=steps)
                    if arc_id is not None and arc_id in canvas.find_withtag("pr_arc"):
                        canvas.coords(arc_id, *pts)
                        canvas.itemconfigure(arc_id, fill=accent, width=stroke_w, state="normal")
                    else:
                        control._ring_arc_id = canvas.create_line(
                            *pts,
                            fill=accent,
                            width=stroke_w,
                            capstyle="round",
                            joinstyle="round",
                            tags=("fluent", "pr_arc"),
                        )
                elif arc_id is not None:
                    canvas.itemconfigure(arc_id, state="hidden")
                return
            except Exception:
                can_reuse = False

        renderer.clear(canvas)
        control._ring_canvas_id = canvas
        control._ring_track_id = canvas.create_oval(
            cx - r,
            cy - r,
            cx + r,
            cy + r,
            fill="",
            outline=track_color,
            width=stroke_w,
            tags=("fluent", "pr_track"),
        )
        if abs(sweep_deg) > 0.5:
            steps = max(12, int(abs(sweep_deg) / 6.0))
            pts = _arc_points(cx, cy, r, start_deg, sweep_deg, steps=steps)
            control._ring_arc_id = canvas.create_line(
                *pts,
                fill=accent,
                width=stroke_w,
                capstyle="round",
                joinstyle="round",
                tags=("fluent", "pr_arc"),
            )
        else:
            control._ring_arc_id = None


__all__ = [
    "CheckBoxRenderer",
    "ProgressRingRenderer",
    "RadioButtonRenderer",
    "clear_indicator_cache",
    "draw_fluent_focus_ring",
]
