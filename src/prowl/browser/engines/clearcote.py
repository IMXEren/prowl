"""Clearcote engine, installed with the ``prowl[clearcote]`` extra."""

from __future__ import annotations

import platform
import secrets
from pathlib import Path
from typing import TYPE_CHECKING, Literal, cast

import clearcote
from clearcote import async_api

from prowl.browser.engines import supplied_binary

if TYPE_CHECKING:
    from playwright.async_api import BrowserContext as PWBrowserCtx

_STORAGE_QUOTA_MB = 1000
#: Holds the persona seed, so a profile keeps one machine identity across launches.
_SEED_FILE = ".prowl-fingerprint-seed"


def ensure_binary() -> None:
    """Use the supplied binary, or download Clearcote's unless it is cached."""
    clearcote.executable_path(executable_path=supplied_binary(), auto_update=False)


def fingerprint_arguments(screen: dict[str, int]) -> list[str]:
    """Return Clearcote's persona switches for *screen*, matching the CloakBrowser ones.

    Clearcote has no font-metrics switch; its persona chooses the fonts. Third-party cookies
    follow the profile preference Prowl writes, as with CloakBrowser.
    """
    return [
        f"--fingerprint-screen-width={screen['width']}",
        f"--fingerprint-screen-height={screen['height']}",
        f"--fingerprint-storage-quota={_STORAGE_QUOTA_MB}",
        "--disable-fingerprint-noise",
    ]


def _profile_seed(user_data_dir: str) -> str:
    path = Path(user_data_dir) / _SEED_FILE
    try:
        return path.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        seed = secrets.token_hex(16)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(seed, encoding="ascii")
        return seed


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
    """Launch Clearcote with a persistent profile and a seed stored in that profile."""
    options: dict[str, object] = {}
    if color_scheme is not None:
        options["color_scheme"] = color_scheme
    context = await async_api.launch_persistent_context(
        user_data_dir,
        fingerprint=_profile_seed(user_data_dir),
        platform="macos" if platform.system() == "Darwin" else "windows",
        accept_language=locale,
        geoip=geoip,
        humanize=humanize,
        headless=headless,
        args=args,
        viewport=viewport,
        executable_path=supplied_binary(),
        auto_update=False,
        **options,
    )
    return cast("PWBrowserCtx", context)


async def humanize_context(context: PWBrowserCtx) -> None:
    """Apply the hook Clearcote installs on its own launch."""
    await async_api.install_humanize_on_context(context, humanize=True)
