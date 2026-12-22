"""Tests for the concrete browser driver runtime state container."""

from __future__ import annotations

import ast
import asyncio
from pathlib import Path
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import AsyncMock, MagicMock, patch

from playwright.async_api import Page

from prowl.browser.browser import TabGroup
from prowl.browser.driver.runtime import BrowserRuntimeState, _PageTab

ROOT = Path(__file__).resolve().parents[2]


class BrowserRuntimeStateTests(TestCase):
    """Concrete state container behavior."""

    def test_state_defaults_are_empty_and_concrete(self) -> None:
        """Happy path: live maps, locks, semaphore, and identity start ready."""
        state = BrowserRuntimeState(max_groups=3)

        self.assertIsNone(state.main_ctx)
        self.assertIsNone(state.shared_pd)
        self.assertEqual(state.target_to_page_map, {})
        self.assertEqual(state.page_to_group, {})
        self.assertEqual(state.active_groups, set())
        self.assertIsInstance(state.spawn_lock, asyncio.Lock)
        self.assertIsInstance(state.group_semaphore, asyncio.Semaphore)
        self.assertEqual(state.next_group_id, 1)

    def test_each_state_gets_independent_mutable_containers(self) -> None:
        """Invariant: maps and locks are not shared across state instances."""
        first = BrowserRuntimeState(max_groups=1)
        second = BrowserRuntimeState(max_groups=2)

        first.target_to_page_map["target"] = MagicMock(spec=Page)
        first.active_groups.add(TabGroup("target", 1))

        self.assertEqual(second.target_to_page_map, {})
        self.assertEqual(second.active_groups, set())
        self.assertIsNot(first.spawn_lock, second.spawn_lock)
        self.assertIsNot(first.group_semaphore, second.group_semaphore)

    def test_group_id_allocation_advances_for_multiple_inputs(self) -> None:
        """Input variation: sequential ids advance across typical values."""
        state = BrowserRuntimeState(max_groups=3)

        self.assertEqual([state.allocate_group_id() for _ in range(3)], [1, 2, 3])
        self.assertEqual(state.next_group_id, 4)

    def test_boundary_max_groups_configures_semaphore(self) -> None:
        """Boundary: semaphore honors the configured group limit."""
        state = BrowserRuntimeState(max_groups=1)

        self.assertEqual(state.group_semaphore._value, 1)

    def test_error_path_rejects_abstract_driver_shapes(self) -> None:
        """Error path: no protocol, ABC, adapter, interface, or vtable module is added."""
        driver_dir = ROOT / "src" / "prowl" / "browser" / "driver"
        self.assertFalse((driver_dir / "interfaces.py").exists())

        for path in [driver_dir / "runtime.py", ROOT / "src" / "prowl" / "browser" / "browser.py"]:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            self.assertTrue({"Protocol", "ABC", "abstractmethod", "Adapter", "VTable"}.isdisjoint(names))


class PageTabCookieTests(IsolatedAsyncioTestCase):
    async def test_cookies_are_set_without_naming_the_browser_context(self) -> None:
        tab = object.__new__(_PageTab)
        tab._browser_context_id = "persistent"
        execute = AsyncMock()
        with patch.object(_PageTab, "_execute_command", execute):
            await tab.set_cookies([{"name": "login", "value": "1", "domain": "site.test"}])
        command = execute.await_args.args[0]
        self.assertEqual(command["method"], "Network.setCookies")
        self.assertNotIn("browserContextId", command["params"])
