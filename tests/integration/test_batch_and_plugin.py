"""Integration tests for batch scanning, GlobalPlugin lifecycle, gesture economy, and offline AST audit."""

from __future__ import annotations

import json
import socket
import threading
from pathlib import Path

import pytest

from globalPlugins.nvdaQrKit.core.decoder import (
    export_batch_csv,
    export_batch_json,
    export_batch_txt,
    scan_batch,
)
from globalPlugins.nvdaQrKit.core.models import QrSpec
from globalPlugins.nvdaQrKit.core.renderer import generate_and_render
from tools.audit_offline import audit_all


def test_network_is_strictly_blocked_by_conftest_fixture() -> None:
    with pytest.raises(RuntimeError, match="strictly forbidden"):
        socket.socket()


def test_offline_and_purity_ast_audit_passes() -> None:
    violations = audit_all()
    assert violations == [], f"AST audit violations: {violations}"


def test_batch_scan_recursive_export_and_secret_masking(tmp_path: Path) -> None:
    sub = tmp_path / "nested"
    sub.mkdir()
    (tmp_path / "a_url.png").write_bytes(
        generate_and_render(QrSpec(content="https://example.org/batch1"), verify=False).png_bytes
    )
    (sub / "b_wifi.png").write_bytes(
        generate_and_render(
            QrSpec(content="WIFI:T:WPA;S:CorpNet;P:TopSecret999;;"),
            verify=False,
        ).png_bytes
    )
    (sub / "c_corrupt.png").write_bytes(b"corrupt data")

    progress_calls = []
    results = scan_batch(
        [tmp_path],
        recursive=True,
        progress_callback=lambda i, t, n: progress_calls.append((i, t, n)),
    )
    assert len(results) == 3
    assert len(progress_calls) == 3

    txt = export_batch_txt(results, mask_sensitive=True)
    csv_out = export_batch_csv(results, mask_sensitive=True)
    json_out = export_batch_json(results, mask_sensitive=True)

    assert "https://example.org/batch1" in txt
    assert "TopSecret999" not in txt
    assert "TopSecret999" not in csv_out
    assert "TopSecret999" not in json_out
    parsed_json = json.loads(json_out)
    assert len(parsed_json["results"]) == 3

    # Cancellation stops scanning early
    ev = threading.Event()
    ev.set()
    cancelled = scan_batch([tmp_path], recursive=True, cancel_event=ev)
    assert cancelled == []


def test_global_plugin_lifecycle_single_shortcut_and_layered_mode(isolated_nvda_env: Path) -> None:
    import gui
    import ui
    from globalPlugins.nvdaQrKit import GlobalPlugin
    from globalPlugins.nvdaQrKit.config_store import set_setting
    from globalPlugins.nvdaQrKit.ui.settings_panel import QrKitSettingsPanel

    plugin = GlobalPlugin()
    try:
        # Registered in Tools menu and Settings panel
        assert len(gui.mainFrame.sysTrayIcon.toolsMenu.items) == 1
        assert QrKitSettingsPanel in gui.settingsDialogs.NVDASettingsDialog.categoryClasses

        # Audit ALL scripts' default gestures: ONLY kb:NVDA+control+shift+q is bound!
        bound_gestures = []
        for name in dir(plugin):
            if not name.startswith("script_"):
                continue
            fn = getattr(plugin, name)
            gestures = getattr(fn, "gestures", [])
            bound_gestures.extend(gestures)

        assert bound_gestures == ["kb:NVDA+control+shift+q"], (
            f"Expected ONLY single default gesture NVDA+control+shift+q, got: {bound_gestures}"
        )
        # Explicitly verify zero destructive NVDA neighbor shortcuts
        for forbidden in ("kb:NVDA+control+shift+r", "kb:NVDA+control+shift+c"):
            assert forbidden not in bound_gestures

        # Test Hub open (default mode)
        plugin.script_openHubOrLayer(None)
        assert "hub" in plugin._dialogs

        # Test layered Q-key mode activation and Escape cancel
        set_setting("useLayeredKeyMode", True)
        plugin.script_openHubOrLayer(None)
        assert plugin._layer_active is True
        assert "kb:g" in plugin._dynamic_gestures
        assert "kb:l" in plugin._dynamic_gestures
        assert "kb:escape" in plugin._dynamic_gestures

        plugin.script_layerCancel(None)
        assert plugin._layer_active is False
        assert plugin._dynamic_gestures == {}
        assert any("cancelled" in m.lower() for m in ui.messages)
    finally:
        plugin.terminate()

    # Clean teardown leaves zero leftovers in NVDA UI
    assert QrKitSettingsPanel not in gui.settingsDialogs.NVDASettingsDialog.categoryClasses
    assert len(gui.mainFrame.sysTrayIcon.toolsMenu.items) == 0
    assert plugin._dialogs == {}
