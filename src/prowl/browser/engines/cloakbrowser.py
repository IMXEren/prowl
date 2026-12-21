"""CloakBrowser engine, installed with the ``prowl[cloakbrowser]`` extra.

The SDK reads its binary override and update switch only from the environment, so they
are set in this process. Without a license key the SDK no longer downloads a binary, so
Prowl installs CloakHQ's last keyless build itself, from the same signed GitHub releases
the SDK used before, through the SDK's own download, verification and extraction helpers.
A supplied binary or a license key bypasses that fallback.
"""

from __future__ import annotations

import os
import platform
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Literal, cast

import cloakbrowser
from cloakbrowser import config as sdk_config
from cloakbrowser import download as sdk_download
from cloakbrowser.human import patch_context_async, resolve_config
from cloakbrowser.license import resolve_license_key
from curl_cffi import requests

from prowl.browser.engines import supplied_binary

if TYPE_CHECKING:
    from playwright.async_api import BrowserContext as PWBrowserCtx

_HUMAN_PRESET = "default"
_STORAGE_QUOTA_MB = 1000

#: CloakHQ's last keyless build per platform, as the SDK pinned it before keys were required.
FREE_BUILDS: dict[str, str] = {
    "linux-x64": "146.0.7680.177.5",
    "linux-arm64": "146.0.7680.177.3",
    "darwin-arm64": "145.0.7632.109.2",
    "darwin-x64": "145.0.7632.109.2",
    "windows-x64": "146.0.7680.177.5",
}
FREE_BUILD_RELEASES = "https://github.com/CloakHQ/cloakbrowser/releases/download/chromium-v{version}"
_MANIFEST_TIMEOUT_SECONDS = 30.0


def _free_build_dir(version: str) -> Path:
    return sdk_config.get_cache_dir() / f"chromium-{version}"


def free_build_path(version: str) -> Path:
    """Return the executable of a keyless build in the SDK cache, laid out as the SDK did."""
    directory = _free_build_dir(version)
    if platform.system() == "Darwin":
        return directory / "Chromium.app" / "Contents" / "MacOS" / "Chromium"
    return directory / ("chrome.exe" if platform.system() == "Windows" else "chrome")


def _install_free_build() -> Path:
    tag = sdk_config.get_platform_tag()
    version = FREE_BUILDS.get(tag)
    if version is None:
        msg = f"CloakHQ published no keyless build for {tag}"
        raise RuntimeError(msg)
    binary = free_build_path(version)
    if binary.is_file():
        return binary
    base = FREE_BUILD_RELEASES.format(version=version)
    archive_name = sdk_config.get_archive_name(tag)
    manifest = requests.get(f"{base}/SHA256SUMS", timeout=_MANIFEST_TIMEOUT_SECONDS)
    signature = requests.get(f"{base}/SHA256SUMS.sig", timeout=_MANIFEST_TIMEOUT_SECONDS)
    manifest.raise_for_status()
    signature.raise_for_status()
    sdk_download._verify_signature(manifest.content, signature.content)  # noqa: SLF001
    expected = sdk_download._parse_checksums(manifest.text).get(archive_name)  # noqa: SLF001
    if expected is None:
        msg = f"signed SHA256SUMS for {version} has no entry for {archive_name}"
        raise RuntimeError(msg)
    directory = _free_build_dir(version)
    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory.parent) as staging:
        archive = Path(staging) / archive_name
        sdk_download._download_file(f"{base}/{archive_name}", archive)  # noqa: SLF001
        sdk_download._verify_checksum(archive, expected)  # noqa: SLF001
        sdk_download._extract_archive(archive, directory, binary)  # noqa: SLF001
    return binary


def _configure_sdk() -> None:
    os.environ["CLOAKBROWSER_AUTO_UPDATE"] = "false"
    binary = supplied_binary()
    if binary is None and resolve_license_key() is None:
        binary = str(_install_free_build())
    if binary is not None:
        os.environ["CLOAKBROWSER_BINARY_PATH"] = binary


def ensure_binary() -> None:
    """Use the supplied binary, the licensed build, or the keyless build."""
    _configure_sdk()
    cloakbrowser.ensure_binary()


def fingerprint_arguments(screen: dict[str, int]) -> list[str]:
    """Return CloakBrowser's persona switches for *screen*."""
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
    """Launch CloakBrowser with a persistent profile."""
    del viewport  # CloakBrowser follows the window.
    _configure_sdk()
    context = await cloakbrowser.launch_persistent_context_async(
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
    """Apply the patch CloakBrowser applies to its own launch."""
    patch_context_async(context, resolve_config(_HUMAN_PRESET, None))
