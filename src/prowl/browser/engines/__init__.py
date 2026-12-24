"""Browser engine selection.

Prowl drives any Chromium build over CDP. An engine owns only what differs between
builds: obtaining the binary, its fingerprint switches, the persistent launch, and the
humanized input for contexts Prowl creates beside that launch. Each engine SDK is an
optional extra, imported only when its engine is selected. Operators configure Prowl's
settings only, each engine translates them for its SDK, and the SDK never updates its
binary on its own.
"""

from __future__ import annotations

import enum
import functools
import importlib
import os
from typing import TYPE_CHECKING, Literal, Protocol, cast

from prowl.browser.exceptions import BrowserStartError

if TYPE_CHECKING:
    from playwright.async_api import BrowserContext as PWBrowserCtx

ENGINE_ENV = "PROWL_BROWSER_ENGINE"
#: A supplied engine binary, used instead of the one the engine SDK downloads.
BINARY_ENV = "PROWL_BROWSER_BINARY"


def supplied_binary() -> str | None:
    """Return the operator-supplied engine binary, if any."""
    return os.environ.get(BINARY_ENV, "").strip() or None


class BrowserEngineName(enum.StrEnum):
    """Supported browser engines, each installed with the extra of the same name."""

    CHIMPBROWSER = "chimpbrowser"
    CLOAKBROWSER = "cloakbrowser"
    CLEARCOTE = "clearcote"


DEFAULT_ENGINE = BrowserEngineName.CLOAKBROWSER


class BrowserEngine(Protocol):
    """What Prowl needs from an engine module."""

    def ensure_binary(self) -> None:
        """Make the engine binary available, using the supplied one when set."""

    def fingerprint_arguments(self, screen: dict[str, int]) -> list[str]:
        """Return the engine's launch switches for the persona *screen*."""

    async def launch_persistent_context(  # noqa: PLR0913 - mirrors the engine launch options
        self,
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
        """Launch the engine with a persistent profile."""

    async def humanize_context(self, context: PWBrowserCtx) -> None:
        """Humanize input in a context created outside the engine's launch."""


@functools.cache
def selected_engine() -> BrowserEngine:
    """Return the engine named by ``PROWL_BROWSER_ENGINE``, cloakbrowser by default."""
    raw = os.environ.get(ENGINE_ENV, "").strip().lower() or DEFAULT_ENGINE
    try:
        name = BrowserEngineName(raw)
    except ValueError:
        choices = ", ".join(BrowserEngineName)
        msg = f"{ENGINE_ENV} must be one of {choices}, not {raw!r}"
        raise BrowserStartError(msg) from None
    try:
        module = importlib.import_module(f"{__name__}.{name}")
    except ModuleNotFoundError as exc:
        if exc.name != name:
            raise
        msg = f"browser engine {name!r} needs the prowl[{name}] extra"
        raise BrowserStartError(msg) from exc
    return cast("BrowserEngine", module)


def ensure_binary() -> None:
    """Make the selected engine's binary available."""
    selected_engine().ensure_binary()


def fingerprint_arguments(screen: dict[str, int]) -> list[str]:
    """Return the selected engine's launch switches for *screen*."""
    return selected_engine().fingerprint_arguments(screen)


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
    """Launch the selected engine with a persistent profile."""
    return await selected_engine().launch_persistent_context(
        user_data_dir=user_data_dir,
        headless=headless,
        args=args,
        viewport=viewport,
        locale=locale,
        geoip=geoip,
        humanize=humanize,
        color_scheme=color_scheme,
    )


async def humanize_context(context: PWBrowserCtx) -> None:
    """Humanize input in *context* with the selected engine."""
    await selected_engine().humanize_context(context)
