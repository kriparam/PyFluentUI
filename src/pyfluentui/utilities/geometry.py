"""Geometry primitives, layout enums, and transform types for PyFluentUI."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any


class HorizontalAlignment(str, Enum):
    """Horizontal alignment within a parent's layout slot."""

    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
    STRETCH = "stretch"

    @classmethod
    def coerce(cls, value: HorizontalAlignment | str) -> HorizontalAlignment:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid HorizontalAlignment: {value!r}")


class VerticalAlignment(str, Enum):
    """Vertical alignment within a parent's layout slot."""

    TOP = "top"
    CENTER = "center"
    BOTTOM = "bottom"
    STRETCH = "stretch"

    @classmethod
    def coerce(cls, value: VerticalAlignment | str) -> VerticalAlignment:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid VerticalAlignment: {value!r}")


class Visibility(str, Enum):
    """Display visibility state of a UIElement/FrameworkElement."""

    VISIBLE = "visible"
    COLLAPSED = "collapsed"
    HIDDEN = "hidden"

    @classmethod
    def coerce(cls, value: Visibility | str | bool) -> Visibility:
        if isinstance(value, cls):
            return value
        if isinstance(value, bool):
            return cls.VISIBLE if value else cls.COLLAPSED
        if isinstance(value, str):
            norm = value.strip().lower()
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid Visibility: {value!r}")


class Orientation(str, Enum):
    """Layout orientation for StackPanel, WrapPanel, Slider, ProgressBar, etc."""

    VERTICAL = "vertical"
    HORIZONTAL = "horizontal"

    @classmethod
    def coerce(cls, value: Orientation | str) -> Orientation:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid Orientation: {value!r}")


class Dock(str, Enum):
    """Docking edge for DockPanel children."""

    LEFT = "left"
    TOP = "top"
    RIGHT = "right"
    BOTTOM = "bottom"

    @classmethod
    def coerce(cls, value: Dock | str) -> Dock:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid Dock: {value!r}")


class Stretch(str, Enum):
    """Image and Viewbox content scaling behavior."""

    NONE = "none"
    FILL = "fill"
    UNIFORM = "uniform"
    UNIFORM_TO_FILL = "uniform_to_fill"

    @classmethod
    def coerce(cls, value: Stretch | str) -> Stretch:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower().replace("-", "_")
            aliases = {"uniformtofill": cls.UNIFORM_TO_FILL}
            if norm in aliases:
                return aliases[norm]
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid Stretch: {value!r}")


class StretchDirection(str, Enum):
    """Viewbox stretch direction constraint."""

    BOTH = "both"
    UP_ONLY = "up_only"
    DOWN_ONLY = "down_only"

    @classmethod
    def coerce(cls, value: StretchDirection | str) -> StretchDirection:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower().replace("-", "_")
            aliases = {"uponly": cls.UP_ONLY, "downonly": cls.DOWN_ONLY}
            if norm in aliases:
                return aliases[norm]
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid StretchDirection: {value!r}")


class ScrollBarVisibility(str, Enum):
    """ScrollBar visibility modes for ScrollViewer."""

    DISABLED = "disabled"
    AUTO = "auto"
    HIDDEN = "hidden"
    VISIBLE = "visible"

    @classmethod
    def coerce(cls, value: ScrollBarVisibility | str) -> ScrollBarVisibility:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid ScrollBarVisibility: {value!r}")


class TextAlignment(str, Enum):
    """Text alignment within a TextBlock or TextBox."""

    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
    JUSTIFY = "justify"

    @classmethod
    def coerce(cls, value: TextAlignment | str) -> TextAlignment:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower()
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid TextAlignment: {value!r}")


class TextWrapping(str, Enum):
    """Text wrapping modes."""

    NO_WRAP = "no_wrap"
    WRAP = "wrap"
    WRAP_WHOLE_WORDS = "wrap_whole_words"

    @classmethod
    def coerce(cls, value: TextWrapping | str | bool) -> TextWrapping:
        if isinstance(value, cls):
            return value
        if isinstance(value, bool):
            return cls.WRAP if value else cls.NO_WRAP
        if isinstance(value, str):
            norm = value.strip().lower().replace("-", "_")
            aliases = {"nowrap": cls.NO_WRAP, "wrapwholewords": cls.WRAP_WHOLE_WORDS}
            if norm in aliases:
                return aliases[norm]
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid TextWrapping: {value!r}")


class TextTrimming(str, Enum):
    """Text trimming modes when text overflows."""

    NONE = "none"
    CHARACTER_ELLIPSIS = "character_ellipsis"
    WORD_ELLIPSIS = "word_ellipsis"

    @classmethod
    def coerce(cls, value: TextTrimming | str) -> TextTrimming:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower().replace("-", "_")
            aliases = {
                "characterellipsis": cls.CHARACTER_ELLIPSIS,
                "wordellipsis": cls.WORD_ELLIPSIS,
            }
            if norm in aliases:
                return aliases[norm]
            for member in cls:
                if member.value == norm or member.name.lower() == norm:
                    return member
        raise ValueError(f"Invalid TextTrimming: {value!r}")


@dataclass(frozen=True, slots=True)
class Size:
    """2D width and height dimensions."""

    width: float = 0.0
    height: float = 0.0

    def __post_init__(self) -> None:
        if self.width < 0 or self.height < 0:
            raise ValueError(f"Size dimensions cannot be negative: ({self.width}, {self.height})")

    @property
    def is_empty(self) -> bool:
        return self.width == 0.0 and self.height == 0.0

    def constrained(
        self,
        min_w: float = 0.0,
        max_w: float = math.inf,
        min_h: float = 0.0,
        max_h: float = math.inf,
    ) -> Size:
        w = max(min_w, min(self.width, max_w))
        h = max(min_h, min(self.height, max_h))
        return Size(w, h)


@dataclass(frozen=True, slots=True)
class Point:
    """2D coordinate point."""

    x: float = 0.0
    y: float = 0.0


@dataclass(frozen=True, slots=True)
class Rect:
    """2D rectangle defined by origin (x, y) and dimensions (width, height)."""

    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0

    def __post_init__(self) -> None:
        if self.width < 0 or self.height < 0:
            raise ValueError(f"Rect dimensions cannot be negative: ({self.width}, {self.height})")

    @property
    def left(self) -> float:
        return self.x

    @property
    def top(self) -> float:
        return self.y

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @property
    def size(self) -> Size:
        return Size(self.width, self.height)

    def contains(self, point: Point) -> bool:
        return self.left <= point.x <= self.right and self.top <= point.y <= self.bottom

    def deflate(self, thickness: Thickness) -> Rect:
        w = max(0.0, self.width - thickness.horizontal)
        h = max(0.0, self.height - thickness.vertical)
        return Rect(self.x + thickness.left, self.y + thickness.top, w, h)


@dataclass(frozen=True, slots=True)
class Thickness:
    """Left, top, right, bottom thickness for margins, padding, and borders."""

    left: float = 0.0
    top: float = 0.0
    right: float = 0.0
    bottom: float = 0.0

    @property
    def horizontal(self) -> float:
        return self.left + self.right

    @property
    def vertical(self) -> float:
        return self.top + self.bottom

    @classmethod
    def coerce(cls, value: Any) -> Thickness:
        if isinstance(value, cls):
            return value
        if isinstance(value, (int, float)):
            v = float(value)
            return cls(v, v, v, v)
        if isinstance(value, (tuple, list)):
            if len(value) == 1:
                v = float(value[0])
                return cls(v, v, v, v)
            if len(value) == 2:
                h, vert = float(value[0]), float(value[1])
                return cls(h, vert, h, vert)
            if len(value) == 4:
                return cls(float(value[0]), float(value[1]), float(value[2]), float(value[3]))
        if isinstance(value, str):
            parts = [float(p.strip()) for p in value.replace(",", " ").split() if p.strip()]
            return cls.coerce(parts)
        raise ValueError(f"Cannot coerce {value!r} to Thickness")


@dataclass(frozen=True, slots=True)
class CornerRadius:
    """Corner radii for rounded rectangles."""

    top_left: float = 0.0
    top_right: float = 0.0
    bottom_right: float = 0.0
    bottom_left: float = 0.0

    @property
    def uniform(self) -> float:
        return self.top_left

    @classmethod
    def coerce(cls, value: Any) -> CornerRadius:
        if isinstance(value, cls):
            return value
        if isinstance(value, (int, float)):
            v = max(0.0, float(value))
            return cls(v, v, v, v)
        if isinstance(value, (tuple, list)):
            if len(value) == 1:
                v = max(0.0, float(value[0]))
                return cls(v, v, v, v)
            if len(value) == 4:
                return cls(*(max(0.0, float(x)) for x in value))
        if isinstance(value, str):
            parts = [float(p.strip()) for p in value.replace(",", " ").split() if p.strip()]
            return cls.coerce(parts)
        raise ValueError(f"Cannot coerce {value!r} to CornerRadius")


class Transform:
    """Base 2D render transform."""

    def apply_to_rect(self, rect: Rect) -> Rect:
        return rect


@dataclass(frozen=True, slots=True)
class TranslateTransform(Transform):
    """Translates an element by (x, y) pixels during rendering."""

    x: float = 0.0
    y: float = 0.0

    def apply_to_rect(self, rect: Rect) -> Rect:
        return Rect(rect.x + self.x, rect.y + self.y, rect.width, rect.height)


@dataclass(frozen=True, slots=True)
class ScaleTransform(Transform):
    """Scales an element around its center or origin."""

    scale_x: float = 1.0
    scale_y: float = 1.0
    center_x: float = 0.5
    center_y: float = 0.5

    def apply_to_rect(self, rect: Rect) -> Rect:
        new_w = max(0.0, rect.width * self.scale_x)
        new_h = max(0.0, rect.height * self.scale_y)
        dx = (rect.width - new_w) * self.center_x
        dy = (rect.height - new_h) * self.center_y
        return Rect(rect.x + dx, rect.y + dy, new_w, new_h)


@dataclass(frozen=True, slots=True)
class RotateTransform(Transform):
    """Stores rotation angle in degrees (note: native Tkinter inputs do not rotate)."""

    angle: float = 0.0
    center_x: float = 0.5
    center_y: float = 0.5
