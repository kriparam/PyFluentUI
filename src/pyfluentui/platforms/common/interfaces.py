"""Cross-platform capability model and platform provider interfaces."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True, slots=True)
class PlatformCapabilities:
    """Describes OS-specific UI capabilities detected at runtime."""

    os_name: str
    native_titlebar_theme: bool = False
    window_transparency: bool = True
    native_blur: bool = False
    system_theme_detection: bool = False
    high_dpi: bool = False
    native_file_dialog: bool = True
    clipboard: bool = True
    accessibility_api: bool = False
    reduced_motion: bool = False


class PlatformWindow(ABC):
    """Window geometry and lifecycle abstraction."""

    @abstractmethod
    def configure(self, native_window: Any, **options: Any) -> None:
        """Apply platform window attributes."""


class PlatformDispatcher(ABC):
    """UI-thread callback scheduling abstraction."""

    @abstractmethod
    def invoke_later(self, root: Any, callback: Callable[[], None]) -> Any:
        """Schedule callback on next idle tick."""

    @abstractmethod
    def invoke_after(self, root: Any, delay_ms: int, callback: Callable[[], None]) -> Any:
        """Schedule callback after delay_ms."""


class PlatformClipboard(ABC):
    """Clipboard read/write abstraction."""

    @abstractmethod
    def set_text(self, text: str, widget: Any = None) -> bool:
        """Copy text to the system clipboard."""

    @abstractmethod
    def get_text(self, widget: Any = None) -> str:
        """Read text from the system clipboard."""


class PlatformFileDialog(ABC):
    """Native file open/save dialog abstraction."""

    @abstractmethod
    def open_file(self, title: str = "Open File", filetypes: list[tuple[str, str]] | None = None) -> str:
        """Prompt user to select a file path."""

    @abstractmethod
    def save_file(self, title: str = "Save File", filetypes: list[tuple[str, str]] | None = None) -> str:
        """Prompt user to choose a save file path."""


class PlatformSystemTheme(ABC):
    """Operating-system dark mode and reduced-motion detection."""

    @abstractmethod
    def is_dark_mode(self) -> bool | None:
        """Return True for dark mode, False for light, None if unknown."""

    def is_reduced_motion(self) -> bool:
        """Return True when the OS prefers reduced motion."""
        return False


class PlatformFontProvider(ABC):
    """Resolves scalable UI and monospace font families available on the platform."""

    @abstractmethod
    def get_ui_font_family(self, available_families: set[str] | None = None) -> str:
        """Return best available proportional UI sans-serif font."""

    @abstractmethod
    def get_mono_font_family(self, available_families: set[str] | None = None) -> str:
        """Return best available monospace code font."""


class PlatformDpiProvider(ABC):
    """High-DPI awareness and scale factor provider."""

    @abstractmethod
    def enable_dpi_awareness(self) -> bool:
        """Enable process DPI awareness where supported."""

    def get_scale_factor(self, native_widget: Any = None) -> float:
        """Return display DPI scale factor (1.0 = 96 DPI)."""
        return 1.0


class PlatformAccessibility(ABC):
    """Accessibility metadata bridge (focus/name/description hints)."""

    def announce(self, element: Any, message: str) -> None:
        """Notify platform screen reader if supported."""
        return None


class PlatformWindowEffects(ABC):
    """Titlebar theme and Mica/Acrylic/compositor backdrop effects."""

    def apply_titlebar_theme(self, native_window: Any, dark: bool, backdrop: str = "mica") -> bool:
        """Apply optional dark titlebar or backdrop effect."""
        return False


class PlatformInputProvider(ABC):
    """Normalizes platform scroll and modifier key conventions."""

    def normalize_scroll_delta(self, raw_delta: int, is_button_event: bool = False, button_num: int = 0) -> float:
        """Return normalized scroll units (negative = up, positive = down)."""
        if is_button_event:
            return -1.0 if button_num == 4 else 1.0
        return -1.0 if raw_delta > 0 else 1.0


class TkinterClipboard(PlatformClipboard):
    """Cross-platform Tkinter clipboard implementation."""

    def set_text(self, text: str, widget: Any = None) -> bool:
        try:
            import tkinter as tk

            target = widget
            created = False
            if target is None:
                target = tk.Tk()
                target.withdraw()
                created = True
            target.clipboard_clear()
            target.clipboard_append(text)
            target.update()
            if created:
                target.destroy()
            return True
        except Exception:
            return False

    def get_text(self, widget: Any = None) -> str:
        try:
            import tkinter as tk

            target = widget
            created = False
            if target is None:
                target = tk.Tk()
                target.withdraw()
                created = True
            data = str(target.clipboard_get())
            if created:
                target.destroy()
            return data
        except Exception:
            return ""


class TkinterFileDialog(PlatformFileDialog):
    """Cross-platform Tkinter filedialog implementation."""

    def open_file(self, title: str = "Open File", filetypes: list[tuple[str, str]] | None = None) -> str:
        try:
            from tkinter import filedialog

            return filedialog.askopenfilename(title=title, filetypes=filetypes or [("All files", "*.*")]) or ""
        except Exception:
            return ""

    def save_file(self, title: str = "Save File", filetypes: list[tuple[str, str]] | None = None) -> str:
        try:
            from tkinter import filedialog

            return filedialog.asksaveasfilename(title=title, filetypes=filetypes or [("All files", "*.*")]) or ""
        except Exception:
            return ""


class TkinterDispatcher(PlatformDispatcher):
    """Tkinter root.after dispatcher."""

    def invoke_later(self, root: Any, callback: Callable[[], None]) -> Any:
        return root.after_idle(callback)

    def invoke_after(self, root: Any, delay_ms: int, callback: Callable[[], None]) -> Any:
        return root.after(max(0, int(delay_ms)), callback)


class DefaultPlatformWindow(PlatformWindow):
    """Default Tkinter window configuration adapter."""

    def configure(self, native_window: Any, **options: Any) -> None:
        if "alpha" in options:
            try:
                native_window.attributes("-alpha", float(options["alpha"]))
            except Exception:
                pass


class PlatformProvider:
    """Aggregates all platform-specific adapters and capability flags."""

    def __init__(
        self,
        capabilities: PlatformCapabilities,
        system_theme: PlatformSystemTheme,
        font_provider: PlatformFontProvider,
        dpi_provider: PlatformDpiProvider,
        window_effects: PlatformWindowEffects,
        clipboard: PlatformClipboard | None = None,
        file_dialog: PlatformFileDialog | None = None,
        dispatcher: PlatformDispatcher | None = None,
        window: PlatformWindow | None = None,
        accessibility: PlatformAccessibility | None = None,
        input_provider: PlatformInputProvider | None = None,
    ) -> None:
        self.capabilities = capabilities
        self.system_theme = system_theme
        self.font_provider = font_provider
        self.dpi_provider = dpi_provider
        self.window_effects = window_effects
        self.clipboard = clipboard or TkinterClipboard()
        self.file_dialog = file_dialog or TkinterFileDialog()
        self.dispatcher = dispatcher or TkinterDispatcher()
        self.window = window or DefaultPlatformWindow()
        self.accessibility = accessibility or PlatformAccessibility()
        self.input_provider = input_provider or PlatformInputProvider()


REJECTED_BITMAP_FONTS = frozenset({"fixed", "cursor", "clean", "terminal"})


def pick_installed_font(candidates: list[str], available_families: set[str] | None, fallback: str) -> str:
    """Select the first scalable non-'fixed' candidate font present in available_families."""
    if not available_families:
        for cand in candidates:
            if cand.lower() not in REJECTED_BITMAP_FONTS:
                return cand
        return fallback
    lowered = {f.lower(): f for f in available_families}
    for cand in candidates:
        key = cand.lower()
        if key in lowered and key not in REJECTED_BITMAP_FONTS:
            return lowered[key]
    fb_key = fallback.lower()
    if fb_key not in REJECTED_BITMAP_FONTS and (fb_key in lowered or not lowered):
        return lowered.get(fb_key, fallback)
    for k, orig in sorted(lowered.items()):
        if k not in REJECTED_BITMAP_FONTS:
            return orig
    return fallback
