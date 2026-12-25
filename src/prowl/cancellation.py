"""Await native work that must not be abandoned halfway when its caller is cancelled."""

from __future__ import annotations

import asyncio
import contextlib
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from collections.abc import Awaitable


class _Closable(Protocol):
    async def close(self) -> Any: ...


async def finish[T](work: Awaitable[T]) -> T:
    """Return *work*'s result, letting it finish before any cancellation propagates.

    Repeated cancellation is absorbed too. The cancellation stays the primary failure, so an
    error from *work* is dropped in that case.
    """
    task = asyncio.ensure_future(work)
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        while not task.done():
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await asyncio.shield(task)
        if not task.cancelled():
            task.exception()
        raise


async def open_or_close[T: _Closable](opening: Awaitable[T]) -> T:
    """Return the resource *opening* creates, closing it when the caller is cancelled meanwhile.

    The browser finishes creating a page or context even when nobody waits for it, so without
    this the resource would stay open with no owner.
    """
    task = asyncio.ensure_future(opening)
    try:
        return await finish(task)
    except asyncio.CancelledError:
        if not task.cancelled() and task.exception() is None:
            with contextlib.suppress(Exception):
                await finish(task.result().close())
        raise
