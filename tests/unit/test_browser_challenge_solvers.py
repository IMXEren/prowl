"""Tests for the PageHandler challenge-solver seam.

The native tab is replaced by a spec-constrained double so the exact native
calls, ownership capture, and stop/retry behavior are verified without a live
browser. Solvers are doubles implementing the ChallengeSolver protocol.
"""

from __future__ import annotations

import asyncio
import time
from typing import TYPE_CHECKING, Any
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from playwright.async_api import Frame, Page
from pydoll.browser.tab import Tab
from pydoll.protocol.dom.types import Node as PDNode
from pydoll.protocol.dom.types import ShadowRootType
from turbohtml import Element

from prowl.browser.exceptions import AccessBlockedError, ChallengeRequiredError, PageLoadError
from prowl.browser.page_handler import PageHandler, resolve_page_handler
from prowl.browser.solvers import ChallengeSolver, CloudflareSolver, click_embedded_turnstile
from prowl.browser.solvers.cloudflare import _closed_body_shadows

if TYPE_CHECKING:
    from prowl.browser.browser import TabGroup

_CHALLENGE_BODY: dict[str, str | bool] = {
    "body": "<html><head><title>Just a moment...</title></head></html>",
    "base64Encoded": False,
}
_PLAIN_BODY: dict[str, str | bool] = {
    "body": "<html><head><title>Welcome</title></head></html>",
    "base64Encoded": False,
}
_TARGET = "https://protected.example/login"


def _tab_group(tab: Mock) -> Mock:
    group = Mock()
    group.ptab = tab
    return group


def _site(solver: ChallengeSolver | None = None) -> tuple[PageHandler, Mock]:
    tab = Mock(spec=Tab)
    site = PageHandler(_tab_group(tab))
    if solver is not None:
        site.challenge_solver = solver
    site.tab = tab
    site.start = time.perf_counter()
    site.timeout = 30
    return site, tab


class ChallengeRequiredTests(IsolatedAsyncioTestCase):
    @staticmethod
    def _fetch_site() -> tuple[PageHandler, Mock, Mock]:
        tab = Mock(spec=Tab)
        page = Mock(spec=Page)
        ready_tab = asyncio.get_running_loop().create_future()
        ready_tab.set_result(tab)
        return PageHandler(Mock(ppage=page, ptab=ready_tab)), tab, page

    async def test_terminal_status_tracks_only_main_document_responses(self) -> None:
        cases = (
            ([("main", True, True), ("main", True, True)], ChallengeRequiredError),
            ([("main", True, True), ("main", True, False)], PageLoadError),
            ([("main", True, False), ("child", True, True), ("main", False, True)], PageLoadError),
        )
        for events, expected in cases:
            with self.subTest(events=events):
                await self._assert_terminal(events, expected)

    async def _assert_terminal(self, events: list[tuple[str, bool, bool]], expected: type[PageLoadError]) -> None:
        site, tab, page = self._fetch_site()

        async def navigate(*_args: Any, **_kwargs: Any) -> None:
            observer = page.on.call_args.args[1]
            for frame, navigation, challenge in events:
                response = Mock(headers={"cf-mitigated": "challenge"} if challenge else {})
                response.request.is_navigation_request.return_value = navigation
                response.request.frame = page.main_frame if frame == "main" else object()
                observer(response)

        tab.go_to.side_effect = navigate
        with self.assertRaises(expected) as caught:
            await site.get(_TARGET, 0)
        self.assertIs(type(caught.exception), expected)
        page.remove_listener.assert_called_once_with("response", page.on.call_args.args[1])
        tab.remove_callback.assert_awaited_once()
        tab.disable_fetch_events.assert_awaited_once()
        tab.disable_page_events.assert_awaited_once()

    async def test_block_page_fails_at_once_and_a_plain_403_does_not(self) -> None:
        block = "Attention Required! | Cloudflare"
        for titles, timeout, expected in (
            ((block,), 30, AccessBlockedError),
            (("Forbidden", block), 30, AccessBlockedError),
            (("Forbidden",), 0, PageLoadError),
        ):
            with self.subTest(titles=titles):
                site, tab, _page = self._fetch_site()
                tab.go_to.side_effect = self._forbidden_documents(site, tab, titles)
                with self.assertRaises(expected) as caught:
                    await asyncio.wait_for(site.get(_TARGET, timeout), 5)
                self.assertIs(type(caught.exception), expected)
                self.assertEqual(site._loaded.is_set(), expected is AccessBlockedError)
                tab.handle_cloudflare_turnstile.assert_not_awaited()

    @staticmethod
    def _forbidden_documents(site: PageHandler, tab: Mock, titles: tuple[str, ...]) -> AsyncMock:
        async def navigate(*_args: Any, **_kwargs: Any) -> None:
            for title in titles:
                body = {"body": f"<title>{title}</title>", "base64Encoded": False}
                tab._execute_command = AsyncMock(return_value={"result": body})
                await site._on_request(
                    {
                        "params": {
                            "requestId": "request",
                            "request": {"url": _TARGET, "headers": {"User-Agent": "UA"}},
                            "responseStatusCode": 403,
                            "responseHeaders": [],
                        }
                    }
                )

        return AsyncMock(side_effect=navigate)

    async def test_challenge_followed_by_a_loaded_page_succeeds(self) -> None:
        site, tab, page = self._fetch_site()

        async def navigate(*_args: Any, **_kwargs: Any) -> None:
            observer = page.on.call_args.args[1]
            response = Mock(headers={"cf-mitigated": "challenge"})
            response.request.is_navigation_request.return_value = True
            response.request.frame = page.main_frame
            observer(response)
            response.headers = {}
            observer(response)
            site.response_found = True
            site._loaded.set()

        tab.go_to.side_effect = navigate
        with (
            patch.object(site, "_wait_page_load", new_callable=AsyncMock),
            patch.object(site, "build_dom_tree", new=AsyncMock(return_value=Element("html"))),
        ):
            result = await site.get(_TARGET, 1)
        self.assertIn("<html>", result.text)
        page.remove_listener.assert_called_once_with("response", page.on.call_args.args[1])


class CloudflareSolverTests(IsolatedAsyncioTestCase):
    """The built-in solver handles only the observed challenge."""

    async def test_builtin_solver_uses_on_demand_native_handler(self) -> None:
        tab = Mock(spec=Tab)
        solver = CloudflareSolver()

        await solver.start(tab)
        tab.handle_cloudflare_turnstile.assert_awaited_once_with(time_to_wait_captcha=30)

        await solver.stop(tab)
        tab.handle_cloudflare_turnstile.assert_awaited_once()


class PageHandlerChallengeSolverTests(IsolatedAsyncioTestCase):
    """PageHandler activates and retires exactly one owned solver/tab pair."""

    async def test_registered_site_override_runs_on_challenge_title(self) -> None:
        tab = Mock(spec=Tab)

        override = Mock(spec=ChallengeSolver, on_demand=False)

        class ProtectedSite(PageHandler):
            def __init__(self, tg: TabGroup) -> None:
                super().__init__(tg)
                self.challenge_solver = override

        with patch("prowl.browser.page_handler._page_handlers", [("protected.example", ProtectedSite)]):
            site = resolve_page_handler(_tab_group(tab), _TARGET)
        self.assertIsInstance(site, ProtectedSite)
        site.tab = tab
        site.start = time.perf_counter()
        site.timeout = 30

        with patch.object(CloudflareSolver, "start", AsyncMock()) as default_start:
            await site._check_cf_encounter(_TARGET, _CHALLENGE_BODY)

        override.start.assert_awaited_once_with(tab)
        default_start.assert_not_awaited()
        self.assertTrue(site.cf_solver_started)
        self.assertTrue(site.cf_encountered)

    async def test_detected_challenge_uses_on_demand_native_handler(self) -> None:
        site, tab = _site()
        tab.handle_cloudflare_turnstile.side_effect = lambda **_kwargs: site._loaded.set()

        await site._check_cf_encounter(_TARGET, _CHALLENGE_BODY)

        tab.handle_cloudflare_turnstile.assert_awaited_once_with(time_to_wait_captcha=30)
        self.assertTrue(site.cf_encountered)
        await site._cleanup()
        tab.handle_cloudflare_turnstile.assert_awaited_once()

    async def test_each_new_challenge_document_runs_the_builtin_solver(self) -> None:
        redirected = "https://protected.example/moved"
        for url, status in ((_TARGET, 403), (_TARGET, 503), (redirected, 403)):
            with self.subTest(url=url, status=status):
                site, tab = _site()
                site.url = _TARGET
                site.redirected_url = redirected if url == redirected else None
                tab._execute_command = AsyncMock(return_value={"result": _CHALLENGE_BODY})
                event = {
                    "params": {
                        "requestId": "request",
                        "request": {"url": url, "headers": {"User-Agent": "UA"}},
                        "responseStatusCode": status,
                        "responseHeaders": [{"name": "cf-mitigated", "value": "challenge"}],
                    }
                }
                loaded = site._loaded
                tab.handle_cloudflare_turnstile.side_effect = lambda *, _loaded=loaded, **_kwargs: _loaded.set()
                for _ in range(3):
                    loaded.clear()
                    await site._on_request(event)
                self.assertEqual(tab.handle_cloudflare_turnstile.await_count, 3)
                self.assertFalse(site.response_found)

    async def test_same_challenge_page_is_retried_until_it_clears(self) -> None:
        site, tab = _site()

        async def attempt(**_kwargs: Any) -> None:
            if tab.handle_cloudflare_turnstile.await_count == 3:
                site._loaded.set()

        tab.handle_cloudflare_turnstile.side_effect = attempt
        with patch("prowl.browser.page_handler.CHALLENGE_SETTLE_SECONDS", 0.01):
            await asyncio.wait_for(site._check_cf_encounter(_TARGET, _CHALLENGE_BODY), 5)
        attempts = tab.handle_cloudflare_turnstile.await_count
        self.assertTrue(site._loaded.is_set())
        self.assertGreaterEqual(attempts, 3)

    async def test_new_challenge_document_ends_the_settle_wait(self) -> None:
        site, tab = _site()

        async def attempt(**_kwargs: Any) -> None:
            if tab.handle_cloudflare_turnstile.await_count == 2:
                site._loaded.set()

        tab.handle_cloudflare_turnstile.side_effect = attempt
        running = asyncio.create_task(site._check_cf_encounter(_TARGET, _CHALLENGE_BODY))
        await asyncio.sleep(0.05)
        self.assertFalse(running.done())
        await site._check_cf_encounter(_TARGET, _CHALLENGE_BODY)
        await asyncio.wait_for(running, 2)
        self.assertTrue(site._loaded.is_set())

    async def test_retry_stops_at_the_deadline_and_after_cleanup(self) -> None:
        with patch("prowl.browser.page_handler.CHALLENGE_SETTLE_SECONDS", 0.01):
            site, tab = _site()
            site.timeout = 0.1
            await asyncio.wait_for(site._check_cf_encounter(_TARGET, _CHALLENGE_BODY), 5)
            self.assertGreater(tab.handle_cloudflare_turnstile.await_count, 1)

            site, tab = _site()
            running = asyncio.create_task(site._check_cf_encounter(_TARGET, _CHALLENGE_BODY))
            await asyncio.sleep(0)
            await site._cleanup()
            await asyncio.wait_for(running, 5)
            tab.handle_cloudflare_turnstile.assert_awaited_once()
            self.assertFalse(site.cf_solver_started)

    async def test_challenge_during_an_attempt_does_not_overlap_it(self) -> None:
        site, tab = _site()
        release = asyncio.Event()

        async def attempt(**_kwargs: Any) -> None:
            await release.wait()
            site._loaded.set()

        tab.handle_cloudflare_turnstile.side_effect = attempt
        for expected in (1, 2):
            release.clear()
            site._loaded.clear()
            running = asyncio.create_task(site._check_cf_encounter(_TARGET, _CHALLENGE_BODY))
            await asyncio.sleep(0)
            await site._check_cf_encounter(_TARGET, _CHALLENGE_BODY)
            self.assertEqual(tab.handle_cloudflare_turnstile.await_count, expected)
            release.set()
            await running

    async def test_plain_title_does_not_start_solver(self) -> None:
        solver = Mock(spec=ChallengeSolver, on_demand=False)
        site, _tab = _site(solver)

        await site._check_cf_encounter(_TARGET, _PLAIN_BODY)

        solver.start.assert_not_awaited()
        self.assertFalse(site.cf_encountered)
        self.assertFalse(site.cf_solver_started)

    async def test_duplicate_activation_starts_once(self) -> None:
        solver = Mock(spec=ChallengeSolver, on_demand=False)
        site, tab = _site(solver)

        await site.start_challenge_solver()
        await site.start_challenge_solver()

        solver.start.assert_awaited_once_with(tab)
        self.assertTrue(site.cf_solver_started)

    async def test_cancelled_start_still_stops_captured_tab(self) -> None:
        solver = Mock(spec=ChallengeSolver, on_demand=False)
        solver.start = AsyncMock(side_effect=asyncio.CancelledError())
        site, tab = _site(solver)

        with self.assertRaises(asyncio.CancelledError):
            await site.start_challenge_solver()
        self.assertEqual(site._active_solver, (solver, tab))
        self.assertFalse(site.cf_solver_started)

        await site._cleanup()

        solver.stop.assert_awaited_once_with(tab)
        self.assertIsNone(site._active_solver)
        self.assertTrue(site.cleanup_done)

    async def test_failed_stop_retains_ownership_and_blocks_reset(self) -> None:
        solver = Mock(spec=ChallengeSolver, on_demand=False)
        solver.stop = AsyncMock(side_effect=RuntimeError("stop failed"))
        site, tab = _site(solver)

        await site.start_challenge_solver()

        with self.assertRaises(RuntimeError):
            await site._cleanup()
        self.assertFalse(site.cleanup_done)
        self.assertEqual(site._active_solver, (solver, tab))
        self.assertTrue(site.cf_solver_started)
        tab.disable_page_events.assert_awaited_once()

        with self.assertRaises(PageLoadError):
            site._reset()

        # A changed class selection still retries the captured solver/tab.
        replacement = Mock(spec=ChallengeSolver, on_demand=False)
        site.challenge_solver = replacement
        solver.stop = AsyncMock()
        await site._cleanup()

        solver.stop.assert_awaited_once_with(tab)
        replacement.stop.assert_not_awaited()
        self.assertIsNone(site._active_solver)
        self.assertFalse(site.cf_solver_started)
        self.assertTrue(site.cleanup_done)

    async def test_cleanup_without_challenge_keeps_default_behavior(self) -> None:
        solver = Mock(spec=ChallengeSolver, on_demand=False)
        site, tab = _site(solver)

        await site._cleanup()

        solver.stop.assert_not_awaited()
        tab.disable_page_events.assert_awaited_once()
        tab.disable_fetch_events.assert_awaited_once()
        self.assertTrue(site.cleanup_done)
        self.assertFalse(site.cf_solver_started)


def _iframe_tab(node_ids: list[int]) -> Mock:
    tab = Mock(spec=Tab)
    tab._connection_handler = Mock()
    tab._browser_context_id = "owned-context"
    responses = [
        {
            "result": {
                "targetInfos": [
                    {
                        "type": "iframe",
                        "targetId": "target",
                        "url": "https://challenges.cloudflare.com/widget",
                        "browserContextId": "owned-context",
                    }
                ]
            }
        },
        {"result": {"sessionId": "owned-session"}},
        {
            "result": {
                "root": {
                    "children": [
                        {
                            "children": [
                                {
                                    "nodeName": "BODY",
                                    "shadowRoots": [{"nodeId": 5, "shadowRootType": ShadowRootType.CLOSED}],
                                }
                            ]
                        }
                    ]
                }
            }
        },
        {"result": {"nodeIds": node_ids}},
    ]
    if len(node_ids) == 1:
        responses.append({"result": {"object": {"objectId": "native-checkbox"}}})
    responses.append({"result": {}})
    tab._execute_command = AsyncMock(side_effect=responses)
    return tab


def _owned_page() -> Mock:
    page = Mock(spec=Page)
    frame = Mock(spec=Frame)
    frame.url = "https://challenges.cloudflare.com/widget"
    page.frames = [frame]
    return page


class EmbeddedWidgetTests(IsolatedAsyncioTestCase):
    """Only one real checkbox in a Cloudflare iframe may receive a native click."""

    async def test_closed_shadow_body_is_the_only_candidate(self) -> None:
        root: PDNode = {
            "children": [
                {
                    "children": [
                        {"nodeName": "BODY", "shadowRoots": [{"nodeId": 5, "shadowRootType": ShadowRootType.CLOSED}]}
                    ]
                }
            ]
        }
        self.assertEqual(_closed_body_shadows(root), [5])
        self.assertEqual(_closed_body_shadows({"children": [{"children": [{"nodeName": "BODY"}]}]}), [])

    async def test_native_click_routes_to_unique_closed_shadow_checkbox_and_detaches(self) -> None:
        tab = _iframe_tab([12])
        with patch("prowl.browser.solvers.cloudflare.WebElement") as native_element:
            native_element.return_value.click = AsyncMock()
            self.assertTrue(await click_embedded_turnstile(tab, _owned_page()))
        native_element.return_value.click.assert_awaited_once()
        self.assertEqual(native_element.return_value._routing_session_id, "owned-session")
        self.assertEqual(tab._execute_command.await_count, 6)
        self.assertEqual(tab._execute_command.await_args.args[0]["method"], "Target.detachFromTarget")

    async def test_other_context_or_page_frame_is_never_attached(self) -> None:
        tab = _iframe_tab([12])
        page = _owned_page()
        tab._browser_context_id = "another-context"
        self.assertFalse(await click_embedded_turnstile(tab, page))
        self.assertEqual(tab._execute_command.await_count, 1)

        tab = _iframe_tab([12])
        page.frames[0].url = "https://example.com/"
        self.assertFalse(await click_embedded_turnstile(tab, page))
        tab._execute_command.assert_not_awaited()

    async def test_ambiguous_checkboxes_are_not_clicked_and_session_is_detached(self) -> None:
        tab = _iframe_tab([12, 13])
        with patch("prowl.browser.solvers.cloudflare.WebElement") as native_element:
            self.assertFalse(await click_embedded_turnstile(tab, _owned_page()))
        native_element.assert_not_called()
        self.assertEqual(tab._execute_command.await_args.args[0]["method"], "Target.detachFromTarget")
