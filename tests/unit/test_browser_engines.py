"""Browser engine selection and engine-specific launch details."""

from __future__ import annotations

import importlib
import os
import sys
import tempfile
from pathlib import Path
from types import ModuleType
from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import AsyncMock, MagicMock, patch

from prowl.browser import engines
from prowl.browser.engines import cloakbrowser as cloakbrowser_engine
from prowl.browser.exceptions import BrowserStartError


class EngineSelectionTests(TestCase):
    def setUp(self) -> None:
        engines.selected_engine.cache_clear()
        self.addCleanup(engines.selected_engine.cache_clear)

    def test_chimpbrowser_is_the_default(self) -> None:
        module = "prowl.browser.engines.chimpbrowser"
        sdk = {"chimpbrowser": MagicMock(), "chimpbrowser.human": MagicMock()}
        with patch.dict(os.environ, {}, clear=False), patch.dict(sys.modules, sdk):
            os.environ.pop(engines.ENGINE_ENV, None)
            sys.modules.pop(module, None)
            engine = engines.selected_engine()
        self.assertEqual(getattr(engine, "__name__", ""), module)

    def test_unknown_engine_is_rejected(self) -> None:
        with (
            patch.dict(os.environ, {engines.ENGINE_ENV: "chrome"}),
            self.assertRaisesRegex(BrowserStartError, "must be one of chimpbrowser, cloakbrowser, clearcote"),
        ):
            engines.selected_engine()

    def test_missing_extra_names_the_extra(self) -> None:
        with (
            patch.dict(os.environ, {engines.ENGINE_ENV: "clearcote"}),
            patch.dict(sys.modules, {"clearcote": None}),
            self.assertRaisesRegex(BrowserStartError, r"prowl\[clearcote\]"),
        ):
            sys.modules.pop("prowl.browser.engines.clearcote", None)
            engines.selected_engine()

    def test_cloakbrowser_switches_follow_the_screen(self) -> None:
        with patch.dict(os.environ, {engines.ENGINE_ENV: "cloakbrowser"}):
            arguments = engines.fingerprint_arguments({"width": 1600, "height": 900})
        self.assertIn("--fingerprint-screen-width=1600", arguments)
        self.assertIn("--fingerprint-screen-height=900", arguments)
        self.assertIn("--fingerprint-allow-3p-cookies", arguments)


class CloakBrowserBinaryTests(TestCase):
    def setUp(self) -> None:
        environ = patch.dict(os.environ, {}, clear=False)
        environ.start()
        self.addCleanup(environ.stop)
        for name in (engines.BINARY_ENV, "CLOAKBROWSER_BINARY_PATH", "CLOAKBROWSER_AUTO_UPDATE"):
            os.environ.pop(name, None)
        cache = tempfile.TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.cache = Path(cache.name)
        for target, value in (
            ("get_cache_dir", MagicMock(return_value=self.cache)),
            ("get_platform_tag", MagicMock(return_value="windows-x64")),
            ("get_archive_ext", MagicMock(return_value=".zip")),
        ):
            patcher = patch.object(cloakbrowser_engine.sdk_config, target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _no_key(self, key: str | None = None) -> None:
        patcher = patch.object(cloakbrowser_engine, "resolve_license_key", return_value=key)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_supplied_binary_is_handed_to_the_sdk_without_a_download(self) -> None:
        self._no_key()
        os.environ[engines.BINARY_ENV] = "/opt/chrome"
        with patch.object(cloakbrowser_engine, "_install_free_build") as install:
            cloakbrowser_engine._configure_sdk()
        install.assert_not_called()
        self.assertEqual(os.environ["CLOAKBROWSER_BINARY_PATH"], "/opt/chrome")
        self.assertEqual(os.environ["CLOAKBROWSER_AUTO_UPDATE"], "false")

    def test_license_key_leaves_the_download_to_the_sdk(self) -> None:
        self._no_key("cb_key")
        with patch.object(cloakbrowser_engine, "_install_free_build") as install:
            cloakbrowser_engine._configure_sdk()
        install.assert_not_called()
        self.assertNotIn("CLOAKBROWSER_BINARY_PATH", os.environ)

    def test_keyless_run_uses_a_cached_free_build(self) -> None:
        self._no_key()
        binary = cloakbrowser_engine.free_build_path(cloakbrowser_engine.FREE_BUILDS["windows-x64"])
        binary.parent.mkdir(parents=True)
        binary.write_bytes(b"")
        with patch.object(cloakbrowser_engine.requests, "get") as get:
            cloakbrowser_engine._configure_sdk()
        get.assert_not_called()
        self.assertEqual(os.environ["CLOAKBROWSER_BINARY_PATH"], str(binary))

    def test_keyless_run_installs_the_signed_free_build(self) -> None:
        self._no_key()
        manifest = MagicMock(content=b"sums", text="a" * 64 + "  cloakbrowser-windows-x64.zip\n")
        signature = MagicMock(content=b"sig")
        download = cloakbrowser_engine.sdk_download
        with (
            patch.object(cloakbrowser_engine.requests, "get", side_effect=[manifest, signature]) as get,
            patch.object(download, "_verify_signature") as verify_signature,
            patch.object(download, "_download_file") as fetch,
            patch.object(download, "_verify_checksum") as verify_checksum,
            patch.object(download, "_extract_archive") as extract,
        ):
            cloakbrowser_engine._configure_sdk()
        base = "https://github.com/CloakHQ/cloakbrowser/releases/download/chromium-v146.0.7680.177.5"
        self.assertEqual(
            [call.args[0] for call in get.call_args_list], [f"{base}/SHA256SUMS", f"{base}/SHA256SUMS.sig"]
        )
        verify_signature.assert_called_once_with(b"sums", b"sig")
        self.assertEqual(fetch.call_args.args[0], f"{base}/cloakbrowser-windows-x64.zip")
        verify_checksum.assert_called_once_with(fetch.call_args.args[1], "a" * 64)
        self.assertEqual(extract.call_args.args[1], self.cache / "chromium-146.0.7680.177.5")

    def test_unsigned_archive_is_refused(self) -> None:
        self._no_key()
        manifest = MagicMock(content=b"sums", text="")
        with (
            patch.object(cloakbrowser_engine.requests, "get", side_effect=[manifest, MagicMock(content=b"sig")]),
            patch.object(cloakbrowser_engine.sdk_download, "_verify_signature"),
            patch.object(cloakbrowser_engine.sdk_download, "_download_file") as fetch,
            self.assertRaisesRegex(RuntimeError, "no entry"),
        ):
            cloakbrowser_engine._configure_sdk()
        fetch.assert_not_called()


class CloakBrowserEngineTests(IsolatedAsyncioTestCase):
    async def test_launch_leaves_viewport_to_the_browser(self) -> None:
        args = ["--window-size=1000,700"]
        with (
            patch.object(cloakbrowser_engine, "_configure_sdk"),
            patch.object(cloakbrowser_engine.cloakbrowser, "launch_persistent_context_async") as launch,
        ):
            await cloakbrowser_engine.launch_persistent_context(
                user_data_dir="profile",
                headless=False,
                args=args,
                viewport={"width": 1000, "height": 700},
                locale="en-US",
                geoip=False,
                humanize=False,
            )
        launch.assert_awaited_once_with(
            user_data_dir="profile",
            headless=False,
            args=args,
            locale="en-US",
            geoip=False,
            humanize=False,
            color_scheme=None,
        )

    async def test_humanize_context_uses_the_launch_preset(self) -> None:
        context = MagicMock()
        with patch.object(cloakbrowser_engine, "patch_context_async") as patch_context:
            await cloakbrowser_engine.humanize_context(context)
        config = patch_context.call_args.args[1]
        self.assertIs(patch_context.call_args.args[0], context)
        self.assertIsInstance(config.typing_delay, (int, float))


class ClearcoteEngineTests(IsolatedAsyncioTestCase):
    def _engine(self) -> tuple[ModuleType, AsyncMock]:
        launch = AsyncMock(return_value=object())
        async_api = ModuleType("clearcote.async_api")
        async_api.launch_persistent_context = launch  # type: ignore[attr-defined]
        async_api.install_humanize_on_context = AsyncMock()  # type: ignore[attr-defined]
        package = ModuleType("clearcote")
        package.async_api = async_api  # type: ignore[attr-defined]
        package.executable_path = MagicMock()  # type: ignore[attr-defined]
        modules = {"clearcote": package, "clearcote.async_api": async_api}
        patcher = patch.dict(sys.modules, modules)
        patcher.start()
        self.addCleanup(patcher.stop)
        sys.modules.pop("prowl.browser.engines.clearcote", None)
        self.addCleanup(sys.modules.pop, "prowl.browser.engines.clearcote", None)
        return importlib.import_module("prowl.browser.engines.clearcote"), launch

    async def _launch(self, engine: ModuleType, profile: str) -> None:
        await engine.launch_persistent_context(
            user_data_dir=profile,
            headless=True,
            args=["--x"],
            viewport={"width": 1, "height": 1},
            locale="en-US",
            geoip=True,
            humanize=True,
        )

    async def test_profile_keeps_one_seed_across_launches(self) -> None:
        engine, launch = self._engine()
        with tempfile.TemporaryDirectory() as profile:
            await self._launch(engine, profile)
            await self._launch(engine, profile)
            seeds = {call.kwargs["fingerprint"] for call in launch.await_args_list}
            stored = (Path(profile) / ".prowl-fingerprint-seed").read_text(encoding="ascii")
        self.assertEqual(seeds, {stored})
        self.assertEqual(launch.await_args.kwargs["accept_language"], "en-US")
        self.assertNotIn("color_scheme", launch.await_args.kwargs)

    async def test_profiles_get_distinct_seeds(self) -> None:
        engine, launch = self._engine()
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            await self._launch(engine, first)
            await self._launch(engine, second)
        seeds = [call.kwargs["fingerprint"] for call in launch.await_args_list]
        self.assertNotEqual(seeds[0], seeds[1])
