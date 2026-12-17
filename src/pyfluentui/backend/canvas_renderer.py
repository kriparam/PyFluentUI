"""Fluent Design custom Canvas rendering primitives for Tkinter Canvas surfaces."""

from __future__ import annotations

import math
from typing import Any

from pyfluentui.utilities.geometry import CornerRadius, HorizontalAlignment, Thickness, VerticalAlignment


def rounded_rect_points(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radius: CornerRadius | float,
    steps: int = 16,
) -> list[float]:
    """Generate polygon points for a geometrically accurate rounded rectangle."""
    if isinstance(radius, (int, float)):
        r = CornerRadius(float(radius), float(radius), float(radius), float(radius))
    else:
        r = radius

    w = max(0.0, x2 - x1)
    h = max(0.0, y2 - y1)
    max_r = min(w, h) / 2.0
    tl = min(max(0.0, r.top_left), max_r)
    tr = min(max(0.0, r.top_right), max_r)
    br = min(max(0.0, r.bottom_right), max_r)
    bl = min(max(0.0, r.bottom_left), max_r)

    if tl == 0 and tr == 0 and br == 0 and bl == 0:
        return [x1, y1, x2, y1, x2, y2, x1, y2]

    pts: list[float] = []

    def add_arc(cx: float, cy: float, rad: float, start_deg: float, end_deg: float) -> None:
        if rad <= 0.0:
            pts.extend([cx, cy])
            return
        for i in range(steps + 1):
            ang = math.radians(start_deg + (end_deg - start_deg) * (i / steps))
            pts.extend([cx + rad * math.cos(ang), cy + rad * math.sin(ang)])

    # Top-left -> Top-right -> Bottom-right -> Bottom-left (screen y grows downward)
    add_arc(x1 + tl, y1 + tl, tl, 180.0, 270.0)
    add_arc(x2 - tr, y1 + tr, tr, 270.0, 360.0)
    add_arc(x2 - br, y2 - br, br, 0.0, 90.0)
    add_arc(x1 + bl, y2 - bl, bl, 90.0, 180.0)
    return pts


class CanvasRenderer:
    """Reusable Fluent Design renderer operating on Tkinter Canvas hosts."""

    def clear(self, canvas: Any) -> None:
        if canvas is not None and hasattr(canvas, "delete"):
            canvas.delete("fluent")

    def draw_rounded_rect(
        self,
        canvas: Any,
        x: float,
        y: float,
        width: float,
        height: float,
        radius: CornerRadius | float = 4.0,
        fill: str = "",
        outline: str = "",
        outline_width: float = 1.0,
        tags: str | tuple[str, ...] = ("fluent",),
    ) -> Any:
        """Draw a rounded rectangle with optional fill and stroke."""
        if width <= 0 or height <= 0:
            return None
        inset = outline_width / 2.0 if outline and outline_width > 0 else 0.0
        x1 = x + inset
        y1 = y + inset
        x2 = max(x1 + 1.0, x + width - inset)
        y2 = max(y1 + 1.0, y + height - inset)
        pts = rounded_rect_points(x1, y1, x2, y2, radius)
        return canvas.create_polygon(
            pts,
            fill=fill if fill and fill != "transparent" else "",
            outline=outline if outline and outline != "transparent" and outline_width > 0 else "",
            width=outline_width if outline and outline_width > 0 else 0,
            tags=tags,
        )

    def draw_fluent_surface(
        self,
        canvas: Any,
        width: float,
        height: float,
        fill: str,
        border_color: str,
        corner_radius: CornerRadius | float = 4.0,
        border_thickness: Thickness | float = 1.0,
        elevation_bottom_color: str | None = None,
        focus_stroke_color: str | None = None,
        is_focused: bool = False,
        bg_color: str = "#f3f3f3",
    ) -> None:
        """Draw a complete Fluent control surface with optional elevation border and focus ring."""
        self.clear(canvas)
        try:
            canvas.configure(bg=bg_color)
        except Exception:
            pass
        if width <= 1 or height <= 1:
            return

        bw = border_thickness.left if isinstance(border_thickness, Thickness) else float(border_thickness)
        usable_w = max(1.0, width - 1.0)
        usable_h = max(1.0, height - 1.0)

        self.draw_rounded_rect(
            canvas,
            0.0,
            0.0,
            usable_w,
            usable_h,
            radius=corner_radius,
            fill=fill,
            outline=border_color,
            outline_width=bw,
        )

        if elevation_bottom_color and not is_focused and usable_h > 6:
            r = corner_radius.bottom_left if isinstance(corner_radius, CornerRadius) else float(corner_radius)
            x_start = max(2.0, r * 0.65)
            x_end = usable_w - max(2.0, r * 0.65)
            if x_end > x_start:
                canvas.create_line(
                    x_start,
                    usable_h - 0.5,
                    x_end,
                    usable_h - 0.5,
                    fill=elevation_bottom_color,
                    width=1,
                    tags=("fluent",),
                )

        if is_focused and focus_stroke_color:
            self.draw_rounded_rect(
                canvas,
                0.5,
                0.5,
                max(1.0, usable_w - 1.0),
                max(1.0, usable_h - 1.0),
                radius=corner_radius,
                fill="",
                outline=focus_stroke_color,
                outline_width=2.0,
            )

    def draw_pill(
        self,
        canvas: Any,
        x: float,
        y: float,
        width: float,
        height: float,
        fill: str = "",
        outline: str = "",
        outline_width: float = 1.0,
    ) -> Any:
        """Draw a pill-shaped capsule with radius = min(width, height) / 2."""
        r = min(max(0.0, width), max(0.0, height)) / 2.0
        return self.draw_rounded_rect(
            canvas, x, y, width, height, radius=r, fill=fill, outline=outline, outline_width=outline_width
        )

    def draw_text_aligned(
        self,
        canvas: Any,
        text: str,
        x: float,
        y: float,
        width: float,
        height: float,
        color: str,
        font: tuple[str, int, str],
        h_align: HorizontalAlignment = HorizontalAlignment.CENTER,
        v_align: VerticalAlignment = VerticalAlignment.CENTER,
        wrap_width: float | None = None,
        tags: str | tuple[str, ...] = ("fluent",),
    ) -> Any:
        """Draw aligned text inside the given bounding box."""
        if not text:
            return None
        if h_align == HorizontalAlignment.LEFT:
            tx = x
            ax = "w"
            justify = "left"
        elif h_align == HorizontalAlignment.RIGHT:
            tx = x + width
            ax = "e"
            justify = "right"
        else:
            tx = x + width / 2.0
            ax = ""
            justify = "center"

        if v_align == VerticalAlignment.TOP:
            ty = y
            ay = "n"
        elif v_align == VerticalAlignment.BOTTOM:
            ty = y + height
            ay = "s"
        else:
            ty = y + height / 2.0
            ay = ""

        anchor = (ay + ax) or "center"
        kwargs: dict[str, Any] = {
            "text": text,
            "fill": color,
            "font": font,
            "anchor": anchor,
            "justify": justify,
            "tags": tags,
        }
        if wrap_width is not None and wrap_width > 0:
            kwargs["width"] = int(wrap_width)
        return canvas.create_text(tx, ty, **kwargs)

    def draw_checkmark(
        self,
        canvas: Any,
        cx: float,
        cy: float,
        size: float,
        color: str,
        width: float = 2.0,
    ) -> Any:
        """Draw a crisp Fluent checkmark inside a box centered at (cx, cy)."""
        s = size * 0.35
        return canvas.create_line(
            cx - s,
            cy,
            cx - s * 0.2,
            cy + s * 0.85,
            cx + s,
            cy - s * 0.75,
            fill=color,
            width=width,
            capstyle="round",
            joinstyle="round",
            tags=("fluent",),
        )

    def draw_chevron(
        self,
        canvas: Any,
        cx: float,
        cy: float,
        size: float,
        color: str,
        direction: str = "down",
        width: float = 1.5,
    ) -> Any:
        """Draw a Fluent chevron arrow pointing down, up, left, or right."""
        r = size * 0.35
        if direction == "down":
            pts = [cx - r, cy - r * 0.4, cx, cy + r * 0.5, cx + r, cy - r * 0.4]
        elif direction == "up":
            pts = [cx - r, cy + r * 0.4, cx, cy - r * 0.5, cx + r, cy + r * 0.4]
        elif direction == "right":
            pts = [cx - r * 0.4, cy - r, cx + r * 0.5, cy, cx - r * 0.4, cy + r]
        else:
            pts = [cx + r * 0.4, cy - r, cx - r * 0.5, cy, cx + r * 0.4, cy + r]
        return canvas.create_line(
            *pts,
            fill=color,
            width=width,
            capstyle="round",
            joinstyle="round",
            tags=("fluent",),
        )

    def draw_elevation_shadow(
        self,
        canvas: Any,
        x: float,
        y: float,
        width: float,
        height: float,
        radius: CornerRadius | float = 6.0,
        shadow_color: str = "#e2e2e2",
        layers: int = 2,
    ) -> None:
        """Draw subtle bottom/outer Fluent elevation shadow approximation."""
        if width <= 4 or height <= 4:
            return
        for i in range(layers, 0, -1):
            self.draw_rounded_rect(
                canvas,
                x + 0.5 * i,
                y + 1.0 * i,
                max(1.0, width - 1.0 * i),
                max(1.0, height),
                radius=radius,
                fill="",
                outline=shadow_color,
                outline_width=1.0,
            )

    def draw_vector_icon(
        self,
        canvas: Any,
        symbol_or_source: Any,
        x: float,
        y: float,
        size: float,
        color: str,
    ) -> None:
        """Draw a crisp 24x24 normalized vector icon at (x, y) scaled to size."""
        from pyfluentui.icons.icon_registry import IconRegistry
        from pyfluentui.icons.icon_source import FontIconSource, PathIconSource, Symbol, VectorIconSource

        resolved = symbol_or_source
        if isinstance(symbol_or_source, (Symbol, str)):
            resolved = IconRegistry.instance().resolve(symbol_or_source)
        elif hasattr(symbol_or_source, "symbol"):
            resolved = IconRegistry.instance().resolve(symbol_or_source.symbol)

        scale = size / 24.0
        if isinstance(resolved, VectorIconSource):
            for prim in resolved.primitives:
                pts = [
                    (x + prim.coords[i] * scale) if i % 2 == 0 else (y + prim.coords[i] * scale)
                    for i in range(len(prim.coords))
                ]
                if prim.kind == "line" and len(pts) >= 4:
                    canvas.create_line(
                        *pts, fill=color, width=max(1.2, prim.stroke_width * scale),
                        capstyle="round", joinstyle="round", tags=("fluent",),
                    )
                elif prim.kind == "rect" and len(pts) == 4:
                    canvas.create_rectangle(
                        *pts,
                        fill=color if prim.filled else "",
                        outline="" if prim.filled else color,
                        width=0 if prim.filled else max(1.2, prim.stroke_width * scale),
                        tags=("fluent",),
                    )
                elif prim.kind == "oval" and len(pts) == 4:
                    canvas.create_oval(
                        *pts,
                        fill=color if prim.filled else "",
                        outline="" if prim.filled else color,
                        width=0 if prim.filled else max(1.2, prim.stroke_width * scale),
                        tags=("fluent",),
                    )
                elif prim.kind == "polygon" and len(pts) >= 6:
                    canvas.create_polygon(
                        *pts,
                        fill=color if prim.filled else "",
                        outline="" if prim.filled else color,
                        width=0 if prim.filled else max(1.2, prim.stroke_width * scale),
                        tags=("fluent",),
                    )
            return

        if isinstance(resolved, PathIconSource) and len(resolved.points) >= 2:
            flat: list[float] = []
            for px, py in resolved.points:
                flat.extend([x + px * scale, y + py * scale])
            if resolved.closed and len(resolved.points) >= 3:
                canvas.create_polygon(*flat, fill=color, outline="", tags=("fluent",))
            else:
                canvas.create_line(*flat, fill=color, width=max(1.2, resolved.stroke_width * scale), capstyle="round", tags=("fluent",))
            return

        if isinstance(resolved, FontIconSource):
            canvas.create_text(
                x + size / 2.0,
                y + size / 2.0,
                text=resolved.glyph,
                fill=color,
                anchor="center",
                tags=("fluent",),
            )
