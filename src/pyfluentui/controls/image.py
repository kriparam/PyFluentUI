"""Fluent Image control supporting Stretch modes and optional Pillow high-quality scaling."""

from __future__ import annotations

import math
import tkinter as tk
from pathlib import Path
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.utilities.geometry import Size, Stretch

try:
    from PIL import Image as PilImage
    from PIL import ImageTk as PilImageTk

    HAS_PIL = True
except ImportError:
    PilImage = None  # type: ignore[assignment]
    PilImageTk = None  # type: ignore[assignment]
    HAS_PIL = False


class Image(Control):
    """Displays bitmap images with Stretch scaling modes and optional Pillow support."""

    source_property = DependencyProperty.register(
        "source",
        Any,
        object,
        PropertyMetadata(
            default_value=None,
            property_changed_callback=lambda o, _a: o._reload_source(),
            affects_measure=True,
            affects_render=True,
        ),
    )
    stretch_property = DependencyProperty.register(
        "stretch",
        Stretch,
        object,
        PropertyMetadata(
            default_value=Stretch.UNIFORM,
            coerce_value_callback=lambda _o, v: Stretch.coerce(v),
            affects_measure=True,
            affects_render=True,
        ),
    )

    source: Any = source_property  # type: ignore[assignment]
    stretch: Stretch = stretch_property  # type: ignore[assignment]

    def __init__(self, source: Any = None, stretch: Stretch | str = Stretch.UNIFORM, **kwargs: Any) -> None:
        if "focusable" not in kwargs:
            kwargs["focusable"] = False
        if "is_tab_stop" not in kwargs:
            kwargs["is_tab_stop"] = False
        self._pil_image: Any = None
        self._tk_photo: Any = None
        self._natural_size: Size = Size(0.0, 0.0)
        super().__init__(source=source, stretch=stretch, **kwargs)

    def _reload_source(self) -> None:
        self._pil_image = None
        self._tk_photo = None
        self._natural_size = Size(0.0, 0.0)
        src = self.source
        if src is None:
            return
        if HAS_PIL and isinstance(src, (str, Path)):
            path = Path(src)
            if path.exists():
                self._pil_image = PilImage.open(path)
                self._natural_size = Size(float(self._pil_image.width), float(self._pil_image.height))
                return
        elif HAS_PIL and PilImage is not None and isinstance(src, PilImage.Image):
            self._pil_image = src
            self._natural_size = Size(float(src.width), float(src.height))

    def measure_override(self, available_size: Size) -> Size:
        if self._natural_size.width > 0 and self._natural_size.height > 0:
            nw, nh = self._natural_size.width, self._natural_size.height
            if math.isinf(available_size.width) and math.isinf(available_size.height):
                return Size(nw, nh)
            if self.stretch == Stretch.NONE:
                return Size(nw, nh)
            sx = available_size.width / nw if not math.isinf(available_size.width) else 1.0
            sy = available_size.height / nh if not math.isinf(available_size.height) else 1.0
            if self.stretch == Stretch.UNIFORM:
                s = min(sx, sy)
                return Size(nw * s, nh * s)
            return Size(nw * sx, nh * sy)
        return Size(64.0, 64.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        parent_bg = resolve_parent_background(self)
        renderer.clear(canvas)
        try:
            canvas.configure(bg=parent_bg)
        except Exception:
            pass

        w = max(1, int(round(self.actual_width)))
        h = max(1, int(round(self.actual_height)))

        if self._pil_image is not None and HAS_PIL:
            img = self._pil_image
            iw, ih = img.width, img.height
            if self.stretch == Stretch.NONE:
                tw, th = iw, ih
            elif self.stretch == Stretch.FILL:
                tw, th = w, h
            elif self.stretch == Stretch.UNIFORM:
                s = min(w / max(1, iw), h / max(1, ih))
                tw, th = max(1, int(iw * s)), max(1, int(ih * s))
            else:  # UNIFORM_TO_FILL
                s = max(w / max(1, iw), h / max(1, ih))
                tw, th = max(1, int(iw * s)), max(1, int(ih * s))
            resized = img.resize((tw, th), PilImage.Resampling.LANCZOS)
            self._tk_photo = PilImageTk.PhotoImage(resized, master=canvas)
            canvas.create_image(w / 2.0, h / 2.0, image=self._tk_photo, anchor="center", tags=("fluent",))
            return

        if isinstance(self.source, (str, Path)) and Path(self.source).exists():
            try:
                self._tk_photo = tk.PhotoImage(file=str(self.source), master=canvas)
                self._natural_size = Size(float(self._tk_photo.width()), float(self._tk_photo.height()))
                canvas.create_image(w / 2.0, h / 2.0, image=self._tk_photo, anchor="center", tags=("fluent",))
                return
            except Exception:
                pass

        # Clean placeholder border when no source is loaded
        renderer.draw_rounded_rect(
            canvas, 0.0, 0.0, self.actual_width, self.actual_height,
            radius=4.0, fill=palette.surface_secondary, outline=palette.border, outline_width=1.0,
        )


for _attr_val in Image.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = Image
        DependencyProperty._registry[(Image, _attr_val.name)] = _attr_val
