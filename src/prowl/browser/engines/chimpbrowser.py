"""ChimpBrowser engine, installed with the ``prowl[chimpbrowser]`` extra.

The SDK resolves the binary from ``CHIMPBROWSER_BINARY_PATH`` or the local
cache (``~/.chimpbrowser``, marker ``latest_version_<platform>``), and
downloads the pinned release build itself when nothing is cached; it never
updates an installed build on its own. A supplied binary is honoured directly.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, Literal, cast

import chimpbrowser
from chimpbrowser.human import patch_context_async, resolve_config

from prowl.browser.engines import supplied_binary

if TYPE_CHECKING:
    from playwright.async_api import BrowserContext as PWBrowserCtx

_HUMAN_PRESET = "default"
_STORAGE_QUOTA_MB = 1000


def _apply_supplied_binary() -> None:
    binary = supplied_binary()
    if binary is not None:
        os.environ["CHIMPBROWSER_BINARY_PATH"] = binary


def ensure_binary() -> None:
    """Use the supplied binary, the SDK cache, or the SDK's release download."""
    _apply_supplied_binary()
    chimpbrowser.ensure_binary()


def fingerprint_arguments(screen: dict[str, int]) -> list[str]:
    """Return ChimpBrowser's persona switches for *screen*."""
    return [
        f"--fingerprint-screen-width={screen['width']}",
        f"--fingerprint-screen-height={screen['height']}",
        f"--fingerprint-storage-quota={_STORAGE_QUOTA_MB}",
        "--fingerprint-noise=false",
        "--fingerprint-windows-font-metrics",
        "--fingerprint-allow-3p-cookies",
    ]


async def launch_persistent_context(  # noqa: PLR0913 - mirrors the engine launch options
    *,
    user_data_dir: str,
    headless: bool,
    args: list[str],
    viewport: dict[str, int],
    locale: str,
    geoip: bool,
    humanize: bool,
    color_scheme: Literal["light", "dark", "no-preference"] | None = None,
) -> PWBrowserCtx:
    """Launch ChimpBrowser with a persistent profile."""
    del viewport  # ChimpBrowser follows the window.
    _apply_supplied_binary()
    context = await chimpbrowser.launch_persistent_context_async(
        user_data_dir=user_data_dir,
        headless=headless,
        args=args,
        locale=locale,
        geoip=geoip,
        humanize=humanize,
        color_scheme=color_scheme,
    )
    return cast("PWBrowserCtx", context)


async def humanize_context(context: PWBrowserCtx) -> None:
    """Apply the patch ChimpBrowser applies to its own launch."""
    patch_context_async(context, resolve_config(_HUMAN_PRESET, None))
