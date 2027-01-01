"""Unit tests for nvda_bridge (clipboard, secret auto-clear, workers, speech, installTasks)."""

from __future__ import annotations

import threading
import time
from pathlib import Path

from globalPlugins.nvdaQrKit.core.models import QrSpec
from globalPlugins.nvdaQrKit.core.renderer import generate_and_render
from globalPlugins.nvdaQrKit.nvda_bridge.clipboard_media import (
    SecretClipboardCleaner,
    clear_clipboard_if_matches,
    copy_png_to_clipboard,
    copy_text_to_clipboard,
    get_clipboard_text,
    has_image_in_clipboard,
    read_image_from_clipboard,
)
from globalPlugins.nvdaQrKit.nvda_bridge.speech import (
    can_write_to_disk,
    is_secure_desktop,
    open_safe_url,
)
from globalPlugins.nvdaQrKit.nvda_bridge.text_sources import (
    ContextSnapshot,
    choose_best_text_source,
)
from globalPlugins.nvdaQrKit.nvda_bridge.workers import BackgroundWorkerManager
from globalPlugins.nvdaQrKit.core.security import analyze_url


def test_clipboard_text_image_and_secret_auto_clear(isolated_nvda_env: Path) -> None:
    assert copy_text_to_clipboard("hello qr") is True
    assert get_clipboard_text() == "hello qr"

    # Does not clear if text changed
    assert clear_clipboard_if_matches("other secret") is False
    assert get_clipboard_text() == "hello qr"

    # Clears when text still matches
    assert clear_clipboard_if_matches("hello qr") is True
    assert get_clipboard_text() == ""

    # Timed cleaner clears matching secret cleanly
    cleaner = SecretClipboardCleaner()
    try:
        copy_text_to_clipboard("TOP_SECRET_2FA")
        cleaner.schedule_clear("TOP_SECRET_2FA", 1, on_cleared_message="Cleared.")
        time.sleep(1.25)
        assert get_clipboard_text() == ""
    finally:
        cleaner.terminate()

    # Copy PNG bitmap to clipboard and read it back
    png = generate_and_render(QrSpec(content="clip-roundtrip"), verify=False).png_bytes
    assert copy_png_to_clipboard(png) is True
    assert has_image_in_clipboard() is True
    read_back = read_image_from_clipboard()
    assert read_back is not None
    raw_bytes, label = read_back
    assert label == "clipboard"
    assert isinstance(raw_bytes, bytes) and raw_bytes.startswith(b"\x89PNG\r\n\x1a\n")


def test_worker_manager_success_error_and_shutdown(isolated_nvda_env: Path) -> None:
    mgr = BackgroundWorkerManager(max_workers=2)
    done = threading.Event()
    outcomes: list[object] = []

    try:
        mgr.submit(
            lambda _ev: 42,
            lambda val: (outcomes.append(("ok", val)), done.set()),
            lambda exc: (outcomes.append(("err", exc)), done.set()),
        )
        assert done.wait(timeout=3.0)
        assert outcomes == [("ok", 42)]

        done.clear()
        mgr.submit(
            lambda _ev: (_ for _ in ()).throw(ValueError("boom")),
            lambda val: (outcomes.append(("ok", val)), done.set()),
            lambda exc: (outcomes.append(("err", type(exc).__name__)), done.set()),
        )
        assert done.wait(timeout=3.0)
        assert outcomes[-1] == ("err", "ValueError")
    finally:
        mgr.shutdown()
        assert mgr.is_terminated() is True


def test_text_source_priority_secure_desktop_and_install_tasks(isolated_nvda_env: Path) -> None:
    import NVDAState
    import installTasks
    import utils.security

    assert choose_best_text_source(ContextSnapshot(selected_text="sel", clipboard_text="clip", navigator_text="nav")) == ("sel", "selection")
    assert choose_best_text_source(ContextSnapshot(clipboard_text="clip", navigator_text="nav")) == ("clip", "clipboard")
    assert choose_best_text_source(ContextSnapshot(navigator_text="nav")) == ("nav", "navigator")
    assert choose_best_text_source(ContextSnapshot()) == ("", "manual")

    # Secure desktop blocks disk writes and URL opening
    utils.security._secure_desktop = True
    assert is_secure_desktop() is True
    assert can_write_to_disk() is False
    assert open_safe_url(analyze_url("https://example.org")) is False

    utils.security._secure_desktop = False
    NVDAState._allow_disk = True
    installTasks.onInstall()
    assert (isolated_nvda_env / "nvdaQrKit").is_dir()
