"""Icon source definitions and crisp 24x24 geometric vector icon catalog."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class Symbol(str, Enum):
    """Common Fluent-style symbolic icon identifiers."""

    HOME = "home"
    SETTINGS = "settings"
    SEARCH = "search"
    ADD = "add"
    REMOVE = "remove"
    DELETE = "delete"
    EDIT = "edit"
    SAVE = "save"
    CANCEL = "cancel"
    ACCEPT = "accept"
    BACK = "back"
    FORWARD = "forward"
    REFRESH = "refresh"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    FOLDER = "folder"
    DOCUMENT = "document"
    STAR = "star"
    CALENDAR = "calendar"
    CLOCK = "clock"
    PALETTE = "palette"
    PLAY = "play"
    PAUSE = "pause"
    STOP = "stop"
    VOLUME = "volume"
    MUTE = "mute"
    MENU = "menu"
    MORE = "more"
    CHEVRON_DOWN = "chevron_down"
    CHEVRON_RIGHT = "chevron_right"
    CHEVRON_UP = "chevron_up"
    CHEVRON_LEFT = "chevron_left"
    GLOBE = "globe"
    MAIL = "mail"
    USER = "user"
    LIST = "list"
    GRID = "grid"
    COPY = "copy"
    PASTE = "paste"
    SHARE = "share"
    FILTER = "filter"
    SORT = "sort"
    DOWNLOAD = "download"
    UPLOAD = "upload"
    LOCK = "lock"
    UNLOCK = "unlock"
    CODE = "code"
    SLIDERS = "sliders"
    LAYERS = "layers"
    SPARKLE = "sparkle"


@dataclass(frozen=True, slots=True)
class VectorPrimitive:
    """Single geometric primitive normalized in a 24x24 viewbox."""

    kind: str  # "line", "rect", "oval", "polygon"
    coords: tuple[float, ...]
    filled: bool = False
    stroke_width: float = 1.6


@dataclass(frozen=True, slots=True)
class IconSource:
    """Base icon source descriptor."""

    foreground: str | None = None


@dataclass(frozen=True, slots=True)
class VectorIconSource(IconSource):
    """Multi-primitive vector icon normalized to a 24x24 viewbox."""

    primitives: tuple[VectorPrimitive, ...] = ()


@dataclass(frozen=True, slots=True)
class SymbolIconSource(IconSource):
    """Symbol-based icon source resolved via IconRegistry."""

    symbol: Symbol | str = Symbol.HOME


@dataclass(frozen=True, slots=True)
class FontIconSource(IconSource):
    """Font-glyph icon source."""

    glyph: str = "?"
    font_family: str | None = None
    font_size: float = 16.0


@dataclass(frozen=True, slots=True)
class ImageIconSource(IconSource):
    """Bitmap image icon source."""

    source: Any = None


@dataclass(frozen=True, slots=True)
class PathIconSource(IconSource):
    """Single polygon/polyline icon source normalized to a [0, 24] viewbox."""

    points: tuple[tuple[float, float], ...] = ()
    closed: bool = True
    stroke_width: float = 1.6


# Clean geometric 24x24 Fluent-inspired vector icons (zero reliance on missing system fonts)
DEFAULT_VECTOR_ICONS: dict[str, tuple[VectorPrimitive, ...]] = {
    Symbol.HOME.value: (
        VectorPrimitive("line", (3, 11, 12, 3, 21, 11)),
        VectorPrimitive("line", (6, 10, 6, 20, 10, 20, 10, 14, 14, 14, 14, 20, 18, 20, 18, 10)),
    ),
    Symbol.SETTINGS.value: (
        VectorPrimitive("oval", (8.5, 8.5, 15.5, 15.5)),
        VectorPrimitive("oval", (4.5, 4.5, 19.5, 19.5)),
        VectorPrimitive("line", (12, 2, 12, 5)),
        VectorPrimitive("line", (12, 19, 12, 22)),
        VectorPrimitive("line", (2, 12, 5, 12)),
        VectorPrimitive("line", (19, 12, 22, 12)),
    ),
    Symbol.SEARCH.value: (
        VectorPrimitive("oval", (4, 4, 15, 15)),
        VectorPrimitive("line", (14, 14, 20, 20), stroke_width=2.0),
    ),
    Symbol.ADD.value: (
        VectorPrimitive("line", (12, 5, 12, 19), stroke_width=1.8),
        VectorPrimitive("line", (5, 12, 19, 12), stroke_width=1.8),
    ),
    Symbol.REMOVE.value: (
        VectorPrimitive("line", (5, 12, 19, 12), stroke_width=1.8),
    ),
    Symbol.DELETE.value: (
        VectorPrimitive("line", (4, 6, 20, 6)),
        VectorPrimitive("line", (9, 4, 15, 4)),
        VectorPrimitive("rect", (6, 6, 18, 20)),
        VectorPrimitive("line", (10, 10, 10, 17)),
        VectorPrimitive("line", (14, 10, 14, 17)),
    ),
    Symbol.EDIT.value: (
        VectorPrimitive("polygon", (4, 17, 15, 6, 18, 9, 7, 20, 4, 20)),
        VectorPrimitive("line", (13, 8, 16, 11)),
    ),
    Symbol.SAVE.value: (
        VectorPrimitive("rect", (4, 4, 20, 20)),
        VectorPrimitive("rect", (7, 4, 15, 10)),
        VectorPrimitive("rect", (7, 14, 17, 20)),
    ),
    Symbol.CANCEL.value: (
        VectorPrimitive("line", (6, 6, 18, 18), stroke_width=1.8),
        VectorPrimitive("line", (18, 6, 6, 18), stroke_width=1.8),
    ),
    Symbol.ACCEPT.value: (
        VectorPrimitive("line", (4, 12, 9.5, 17.5, 20, 6.5), stroke_width=2.0),
    ),
    Symbol.BACK.value: (
        VectorPrimitive("line", (19, 12, 5, 12)),
        VectorPrimitive("line", (11, 6, 5, 12, 11, 18)),
    ),
    Symbol.FORWARD.value: (
        VectorPrimitive("line", (5, 12, 19, 12)),
        VectorPrimitive("line", (13, 6, 19, 12, 13, 18)),
    ),
    Symbol.REFRESH.value: (
        VectorPrimitive("oval", (5, 5, 19, 19)),
        VectorPrimitive("line", (16, 4, 19, 7, 15, 9)),
    ),
    Symbol.INFO.value: (
        VectorPrimitive("oval", (3.5, 3.5, 20.5, 20.5)),
        VectorPrimitive("line", (12, 10.5, 12, 16.5), stroke_width=1.8),
        VectorPrimitive("oval", (11.2, 7.0, 12.8, 8.6), filled=True),
    ),
    Symbol.WARNING.value: (
        VectorPrimitive("polygon", (12, 3.5, 21, 19.5, 3, 19.5)),
        VectorPrimitive("line", (12, 9, 12, 14.5), stroke_width=1.8),
        VectorPrimitive("oval", (11.2, 16.2, 12.8, 17.8), filled=True),
    ),
    Symbol.ERROR.value: (
        VectorPrimitive("oval", (3.5, 3.5, 20.5, 20.5)),
        VectorPrimitive("line", (9, 9, 15, 15), stroke_width=1.8),
        VectorPrimitive("line", (15, 9, 9, 15), stroke_width=1.8),
    ),
    Symbol.FOLDER.value: (
        VectorPrimitive("polygon", (3, 6, 9, 6, 11, 8.5, 21, 8.5, 21, 19, 3, 19)),
    ),
    Symbol.DOCUMENT.value: (
        VectorPrimitive("polygon", (6, 3, 14.5, 3, 18.5, 7, 18.5, 21, 6, 21)),
        VectorPrimitive("line", (9, 11, 15.5, 11)),
        VectorPrimitive("line", (9, 15, 15.5, 15)),
    ),
    Symbol.STAR.value: (
        VectorPrimitive("polygon", (12, 3, 14.7, 9, 21, 9.6, 16.2, 14, 17.6, 20.5, 12, 17.1, 6.4, 20.5, 7.8, 14, 3, 9.6, 9.3, 9)),
    ),
    Symbol.CALENDAR.value: (
        VectorPrimitive("rect", (4, 5, 20, 20)),
        VectorPrimitive("line", (4, 10, 20, 10)),
        VectorPrimitive("line", (8, 3, 8, 6.5)),
        VectorPrimitive("line", (16, 3, 16, 6.5)),
    ),
    Symbol.CLOCK.value: (
        VectorPrimitive("oval", (3.5, 3.5, 20.5, 20.5)),
        VectorPrimitive("line", (12, 7, 12, 12, 16, 14)),
    ),
    Symbol.PALETTE.value: (
        VectorPrimitive("oval", (3.5, 4, 20.5, 20)),
        VectorPrimitive("oval", (7.5, 8.5, 9.5, 10.5), filled=True),
        VectorPrimitive("oval", (11.5, 7, 13.5, 9), filled=True),
        VectorPrimitive("oval", (15, 10, 17, 12), filled=True),
        VectorPrimitive("oval", (13.5, 14.5, 16.5, 17.5)),
    ),
    Symbol.PLAY.value: (
        VectorPrimitive("polygon", (7, 5, 19, 12, 7, 19), filled=True),
    ),
    Symbol.PAUSE.value: (
        VectorPrimitive("rect", (6.5, 5, 10, 19), filled=True),
        VectorPrimitive("rect", (14, 5, 17.5, 19), filled=True),
    ),
    Symbol.STOP.value: (
        VectorPrimitive("rect", (6, 6, 18, 18), filled=True),
    ),
    Symbol.VOLUME.value: (
        VectorPrimitive("polygon", (4, 9.5, 8.5, 9.5, 13.5, 5.5, 13.5, 18.5, 8.5, 14.5, 4, 14.5)),
        VectorPrimitive("line", (16.5, 8.5, 18.5, 12, 16.5, 15.5)),
    ),
    Symbol.MUTE.value: (
        VectorPrimitive("polygon", (4, 9.5, 8.5, 9.5, 13.5, 5.5, 13.5, 18.5, 8.5, 14.5, 4, 14.5)),
        VectorPrimitive("line", (16.5, 9.5, 20.5, 14.5)),
        VectorPrimitive("line", (20.5, 9.5, 16.5, 14.5)),
    ),
    Symbol.MENU.value: (
        VectorPrimitive("line", (4, 6.5, 20, 6.5), stroke_width=1.8),
        VectorPrimitive("line", (4, 12, 20, 12), stroke_width=1.8),
        VectorPrimitive("line", (4, 17.5, 20, 17.5), stroke_width=1.8),
    ),
    Symbol.MORE.value: (
        VectorPrimitive("oval", (5, 10.8, 7.4, 13.2), filled=True),
        VectorPrimitive("oval", (10.8, 10.8, 13.2, 13.2), filled=True),
        VectorPrimitive("oval", (16.6, 10.8, 19, 13.2), filled=True),
    ),
    Symbol.CHEVRON_DOWN.value: (
        VectorPrimitive("line", (6, 9, 12, 15, 18, 9), stroke_width=1.8),
    ),
    Symbol.CHEVRON_UP.value: (
        VectorPrimitive("line", (6, 15, 12, 9, 18, 15), stroke_width=1.8),
    ),
    Symbol.CHEVRON_RIGHT.value: (
        VectorPrimitive("line", (9, 6, 15, 12, 9, 18), stroke_width=1.8),
    ),
    Symbol.CHEVRON_LEFT.value: (
        VectorPrimitive("line", (15, 6, 9, 12, 15, 18), stroke_width=1.8),
    ),
    Symbol.GLOBE.value: (
        VectorPrimitive("oval", (3.5, 3.5, 20.5, 20.5)),
        VectorPrimitive("oval", (8.5, 3.5, 15.5, 20.5)),
        VectorPrimitive("line", (3.5, 12, 20.5, 12)),
    ),
    Symbol.MAIL.value: (
        VectorPrimitive("rect", (3.5, 5.5, 20.5, 18.5)),
        VectorPrimitive("line", (3.5, 6, 12, 13, 20.5, 6)),
    ),
    Symbol.USER.value: (
        VectorPrimitive("oval", (8.5, 4, 15.5, 11)),
        VectorPrimitive("line", (5, 20, 6.5, 15.5, 17.5, 15.5, 19, 20)),
    ),
    Symbol.LIST.value: (
        VectorPrimitive("oval", (4, 6.5, 5.8, 8.3), filled=True),
        VectorPrimitive("line", (8.5, 7.4, 20, 7.4)),
        VectorPrimitive("oval", (4, 11.1, 5.8, 12.9), filled=True),
        VectorPrimitive("line", (8.5, 12, 20, 12)),
        VectorPrimitive("oval", (4, 15.7, 5.8, 17.5), filled=True),
        VectorPrimitive("line", (8.5, 16.6, 20, 16.6)),
    ),
    Symbol.GRID.value: (
        VectorPrimitive("rect", (4, 4, 10.5, 10.5)),
        VectorPrimitive("rect", (13.5, 4, 20, 10.5)),
        VectorPrimitive("rect", (4, 13.5, 10.5, 20)),
        VectorPrimitive("rect", (13.5, 13.5, 20, 20)),
    ),
    Symbol.COPY.value: (
        VectorPrimitive("rect", (8, 8, 19, 20)),
        VectorPrimitive("line", (16, 8, 16, 4.5, 5, 4.5, 5, 16, 8, 16)),
    ),
    Symbol.PASTE.value: (
        VectorPrimitive("rect", (5, 5, 19, 20)),
        VectorPrimitive("rect", (9, 3, 15, 6.5)),
    ),
    Symbol.SHARE.value: (
        VectorPrimitive("line", (12, 15, 12, 4)),
        VectorPrimitive("line", (8, 8, 12, 4, 16, 8)),
        VectorPrimitive("line", (5, 14, 5, 19, 19, 19, 19, 14)),
    ),
    Symbol.FILTER.value: (
        VectorPrimitive("polygon", (4, 5, 20, 5, 14, 12.5, 14, 18.5, 10, 17, 10, 12.5)),
    ),
    Symbol.SORT.value: (
        VectorPrimitive("line", (8, 5, 8, 19)),
        VectorPrimitive("line", (5, 8, 8, 5, 11, 8)),
        VectorPrimitive("line", (16, 5, 16, 19)),
        VectorPrimitive("line", (13, 16, 16, 19, 19, 16)),
    ),
    Symbol.DOWNLOAD.value: (
        VectorPrimitive("line", (12, 4, 12, 16)),
        VectorPrimitive("line", (7.5, 11.5, 12, 16, 16.5, 11.5)),
        VectorPrimitive("line", (5, 19, 19, 19)),
    ),
    Symbol.UPLOAD.value: (
        VectorPrimitive("line", (12, 16, 12, 4)),
        VectorPrimitive("line", (7.5, 8.5, 12, 4, 16.5, 8.5)),
        VectorPrimitive("line", (5, 19, 19, 19)),
    ),
    Symbol.LOCK.value: (
        VectorPrimitive("rect", (5.5, 10, 18.5, 20)),
        VectorPrimitive("line", (8.5, 10, 8.5, 7, 10, 4.5, 14, 4.5, 15.5, 7, 15.5, 10)),
    ),
    Symbol.UNLOCK.value: (
        VectorPrimitive("rect", (5.5, 10, 18.5, 20)),
        VectorPrimitive("line", (8.5, 10, 8.5, 6.5, 10.5, 4.5, 14.5, 4.5)),
    ),
    Symbol.CODE.value: (
        VectorPrimitive("line", (8.5, 7.5, 4, 12, 8.5, 16.5), stroke_width=1.8),
        VectorPrimitive("line", (15.5, 7.5, 20, 12, 15.5, 16.5), stroke_width=1.8),
        VectorPrimitive("line", (13.5, 5.5, 10.5, 18.5), stroke_width=1.6),
    ),
    Symbol.SLIDERS.value: (
        VectorPrimitive("line", (4, 7, 20, 7)),
        VectorPrimitive("oval", (8, 5, 12, 9), filled=True),
        VectorPrimitive("line", (4, 12, 20, 12)),
        VectorPrimitive("oval", (13, 10, 17, 14), filled=True),
        VectorPrimitive("line", (4, 17, 20, 17)),
        VectorPrimitive("oval", (6, 15, 10, 19), filled=True),
    ),
    Symbol.LAYERS.value: (
        VectorPrimitive("polygon", (12, 4, 21, 9, 12, 14, 3, 9)),
        VectorPrimitive("line", (3, 13.5, 12, 18.5, 21, 13.5)),
    ),
    Symbol.SPARKLE.value: (
        VectorPrimitive("polygon", (12, 3, 14.2, 9.8, 21, 12, 14.2, 14.2, 12, 21, 9.8, 14.2, 3, 12, 9.8, 9.8)),
    ),
}

# Fallback short ASCII labels only for headless MockBackend/text inspection
DEFAULT_SYMBOL_GLYPHS: dict[str, str] = {k: k for k in DEFAULT_VECTOR_ICONS}
