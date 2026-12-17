"""Icon source definitions and Fluent-style symbol catalog (no proprietary assets)."""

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


DEFAULT_SYMBOL_GLYPHS: dict[str, str] = {
    Symbol.HOME.value: "⌂",
    Symbol.SETTINGS.value: "⚙",
    Symbol.SEARCH.value: "🔍",
    Symbol.ADD.value: "+",
    Symbol.REMOVE.value: "−",
    Symbol.DELETE.value: "🗑",
    Symbol.EDIT.value: "✎",
    Symbol.SAVE.value: "💾",
    Symbol.CANCEL.value: "✕",
    Symbol.ACCEPT.value: "✓",
    Symbol.BACK.value: "←",
    Symbol.FORWARD.value: "→",
    Symbol.REFRESH.value: "↻",
    Symbol.INFO.value: "ℹ",
    Symbol.WARNING.value: "⚠",
    Symbol.ERROR.value: "⛔",
    Symbol.FOLDER.value: "📁",
    Symbol.DOCUMENT.value: "📄",
    Symbol.STAR.value: "★",
    Symbol.CALENDAR.value: "📅",
    Symbol.CLOCK.value: "🕒",
    Symbol.PALETTE.value: "🎨",
    Symbol.PLAY.value: "▶",
    Symbol.PAUSE.value: "⏸",
    Symbol.STOP.value: "■",
    Symbol.VOLUME.value: "🔊",
    Symbol.MUTE.value: "🔇",
    Symbol.MENU.value: "☰",
    Symbol.MORE.value: "⋯",
    Symbol.CHEVRON_DOWN.value: "⌄",
    Symbol.CHEVRON_RIGHT.value: "›",
    Symbol.CHEVRON_UP.value: "⌃",
    Symbol.CHEVRON_LEFT.value: "‹",
    Symbol.GLOBE.value: "🌐",
    Symbol.MAIL.value: "✉",
    Symbol.USER.value: "👤",
    Symbol.LIST.value: "☰",
    Symbol.GRID.value: "⊞",
    Symbol.COPY.value: "⧉",
    Symbol.PASTE.value: "📋",
    Symbol.SHARE.value: "⤴",
    Symbol.FILTER.value: "▽",
    Symbol.SORT.value: "⇅",
    Symbol.DOWNLOAD.value: "↓",
    Symbol.UPLOAD.value: "↑",
    Symbol.LOCK.value: "🔒",
    Symbol.UNLOCK.value: "🔓",
}


@dataclass(frozen=True, slots=True)
class IconSource:
    """Base icon source descriptor."""

    foreground: str | None = None


@dataclass(frozen=True, slots=True)
class SymbolIconSource(IconSource):
    """Symbol-based icon source."""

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
    """Vector polygon/polyline icon source normalized to a [0, 24] viewbox."""

    points: tuple[tuple[float, float], ...] = ()
    closed: bool = True
    stroke_width: float = 1.5
