"""Platform selection and capability inspection."""

from __future__ import annotations

import sys

from pyfluentui.platforms.common.interfaces import PlatformCapabilities, PlatformProvider

_cached_platform: PlatformProvider | None = None


def get_platform() -> PlatformProvider:
    """Return the active PlatformProvider selected via sys.platform."""
    global _cached_platform
    if _cached_platform is None:
        if sys.platform == "win32":
            from pyfluentui.platforms.windows import create_windows_platform

            _cached_platform = create_windows_platform()
        elif sys.platform == "darwin":
            from pyfluentui.platforms.macos import create_macos_platform

            _cached_platform = create_macos_platform()
        else:
            from pyfluentui.platforms.linux import create_linux_platform

            _cached_platform = create_linux_platform()
    return _cached_platform


def detect_capabilities() -> PlatformCapabilities:
    """Return detected PlatformCapabilities for the active environment."""
    return get_platform().capabilities


def reset_platform_for_tests(provider: PlatformProvider | None = None) -> None:
    """Override or reset cached PlatformProvider in tests."""
    global _cached_platform
    _cached_platform = provider


__all__ = ["PlatformCapabilities", "PlatformProvider", "detect_capabilities", "get_platform", "reset_platform_for_tests"]
