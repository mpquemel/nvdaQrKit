"""Automated accessibility structural checks for all NVDA QR Kit dialogs and settings panel.

Verifies:
1. No focusable control has an empty accessible name/label.
2. Every '&' mnemonic inside each dialog/panel is unique (zero mnemonic collisions).
3. DecodeResultDialog default button (Enter) is ALWAYS 'Copy content', NEVER 'Open in browser'.
4. Blocked URLs disable the Open button in DecodeResultDialog.
5. Sensitive Wi-Fi / 2FA codes start hidden and masked in DecodeResultDialog.
6. Hub single-letter shortcuts map cleanly with zero collisions.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import List

import wx

from globalPlugins.nvdaQrKit.config_store import init_config
from globalPlugins.nvdaQrKit.core.models import DecodedQr, ScanReport
from globalPlugins.nvdaQrKit.core.payloads import analyze_payload
from globalPlugins.nvdaQrKit.core.storage import QrKitStorage
from globalPlugins.nvdaQrKit.nvda_bridge.text_sources import ContextSnapshot
from globalPlugins.nvdaQrKit.nvda_bridge.workers import BackgroundWorkerManager
from globalPlugins.nvdaQrKit.ui.batch_scan_dialog import BatchScanDialog
from globalPlugins.nvdaQrKit.ui.compare_dialog import CompareQrDialog
from globalPlugins.nvdaQrKit.ui.decode_result_dialog import DecodeResultDialog
from globalPlugins.nvdaQrKit.ui.favorites_dialog import FavoritesDialog, HistoryDialog
from globalPlugins.nvdaQrKit.ui.generate_dialog import GenerateQrDialog
from globalPlugins.nvdaQrKit.ui.hub_dialog import QrKitHubDialog
from globalPlugins.nvdaQrKit.ui.settings_panel import QrKitSettingsPanel

_MNEMONIC_RE = re.compile(r"&([A-Za-z0-9])")


def _walk_controls(root: wx.Window) -> List[wx.Window]:
    out: List[wx.Window] = []
    for child in getattr(root, "_children", []):
        out.append(child)
        out.extend(_walk_controls(child))
    return out


def _assert_unique_mnemonics(root: wx.Window, dialog_name: str, *, visible_only: bool = True) -> None:
    seen: dict[str, str] = {}
    for ctrl in _walk_controls(root):
        if visible_only and not ctrl.IsShown():
            continue
        lbl = ctrl.GetLabel() or getattr(ctrl, "_associated_label", "")
        if not lbl:
            continue
        m = _MNEMONIC_RE.search(lbl)
        if m:
            ch = m.group(1).lower()
            if ch in seen and seen[ch] != lbl:
                raise AssertionError(
                    f"Duplicate mnemonic '&{ch}' in {dialog_name}: '{seen[ch]}' vs '{lbl}'"
                )
            seen[ch] = lbl


def _assert_all_focusable_have_labels(root: wx.Window, dialog_name: str) -> None:
    for ctrl in _walk_controls(root):
        if isinstance(ctrl, (wx.Panel, wx.StaticText, wx.StaticBitmap)):
            continue
        if not ctrl.IsShown():
            continue
        if not ctrl.AcceptsFocus():
            continue
        lbl = ctrl.GetLabel() or ctrl.GetName() or getattr(ctrl, "_associated_label", "")
        assert lbl.strip(), f"Focusable control {type(ctrl).__name__} in {dialog_name} has empty label"


def _make_report(payloads: List[str]) -> ScanReport:
    items = []
    for idx, p in enumerate(payloads, start=1):
        items.append(
            DecodedQr(
                index=idx,
                raw_text=p,
                raw_bytes=p.encode("utf-8"),
                format_name="QRCode",
                ec_level="M",
                rotation=0,
                position_label="Center",
                bbox=(10, 10, 100, 100),
                analysis=analyze_payload(p),
            )
        )
    return ScanReport(
        source_label="test.png",
        image_width=200,
        image_height=200,
        elapsed_ms=12,
        items=tuple(items),
    )


def test_hub_dialog_a11y_and_direct_keys(isolated_nvda_env: Path) -> None:
    dlg = QrKitHubDialog(
        None,
        snapshot=ContextSnapshot(clipboard_has_image=True),
        history_enabled=True,
        has_last_result=True,
        actions={},
        on_drop_files=lambda _f: None,
    )
    _assert_unique_mnemonics(dlg, "QrKitHubDialog")
    _assert_all_focusable_have_labels(dlg, "QrKitHubDialog")
    assert len(dlg._key_map) == 12  # G, F, L, W, S, O, B, C, V, H, R, P
    assert dlg._escape_id == wx.ID_CANCEL


def test_generate_dialog_a11y(isolated_nvda_env: Path) -> None:
    init_config()
    storage = QrKitStorage(isolated_nvda_env)
    workers = BackgroundWorkerManager(max_workers=1)
    try:
        dlg = GenerateQrDialog(
            None,
            snapshot=ContextSnapshot(selected_text="abc", clipboard_text="def", navigator_text="ghi"),
            storage=storage,
            workers=workers,
        )
        _assert_unique_mnemonics(dlg, "GenerateQrDialog")
        _assert_all_focusable_have_labels(dlg, "GenerateQrDialog")
        assert dlg._default_btn is dlg._generate_btn
        assert dlg._preview_bmp.AcceptsFocus() is False
    finally:
        workers.shutdown()


def test_decode_result_dialog_safe_default_blocked_url_and_masked_secret(isolated_nvda_env: Path) -> None:
    # 1. Safe HTTPS URL: Enter MUST still be Copy content, NEVER Open in browser!
    rep_url = _make_report(["https://www.nvaccess.org"])
    dlg_url = DecodeResultDialog(
        None,
        report=rep_url,
        on_copy_secret=lambda _s: None,
        on_save_favorite=lambda _i: None,
        on_decode_clipboard=lambda: None,
        on_drop_files=lambda _f: None,
    )
    _assert_unique_mnemonics(dlg_url, "DecodeResultDialog(url)")
    _assert_all_focusable_have_labels(dlg_url, "DecodeResultDialog(url)")
    assert dlg_url._default_btn is dlg_url._copy_btn
    assert dlg_url._default_btn is not dlg_url._context_btn
    assert dlg_url._context_btn.IsEnabled() is True

    # 2. Dangerous javascript: URL: Open button MUST be disabled!
    rep_bad = _make_report(["javascript:alert(1)"])
    dlg_bad = DecodeResultDialog(
        None,
        report=rep_bad,
        on_copy_secret=lambda _s: None,
        on_save_favorite=lambda _i: None,
        on_decode_clipboard=lambda: None,
        on_drop_files=lambda _f: None,
    )
    assert dlg_bad._default_btn is dlg_bad._copy_btn
    assert dlg_bad._context_btn.IsEnabled() is False

    # 3. Sensitive Wi-Fi + multi-QR list: secret starts hidden and masked!
    rep_multi = _make_report(["WIFI:T:WPA;S:SecretNet;P:MyPass999;;", "https://example.org"])
    dlg_multi = DecodeResultDialog(
        None,
        report=rep_multi,
        on_copy_secret=lambda _s: None,
        on_save_favorite=lambda _i: None,
        on_decode_clipboard=lambda: None,
        on_drop_files=lambda _f: None,
    )
    _assert_unique_mnemonics(dlg_multi, "DecodeResultDialog(multi-wifi)")
    assert dlg_multi._show_secret_cb.GetValue() is False
    assert "MyPass999" not in dlg_multi._raw_ctrl.GetValue()
    assert "MyPass999" not in dlg_multi._summary_ctrl.GetValue()


def test_favorites_history_batch_compare_and_settings_a11y(isolated_nvda_env: Path) -> None:
    init_config()
    storage = QrKitStorage(isolated_nvda_env)
    workers = BackgroundWorkerManager(max_workers=1)
    try:
        fav_dlg = FavoritesDialog(None, storage=storage, on_regenerate=lambda _e: None)
        _assert_unique_mnemonics(fav_dlg, "FavoritesDialog")
        _assert_all_focusable_have_labels(fav_dlg, "FavoritesDialog")

        hist_dlg = HistoryDialog(None, storage=storage, on_open_content=lambda _c: None)
        _assert_unique_mnemonics(hist_dlg, "HistoryDialog")
        _assert_all_focusable_have_labels(hist_dlg, "HistoryDialog")

        batch_dlg = BatchScanDialog(None, workers=workers, on_inspect_report=lambda _r: None)
        _assert_unique_mnemonics(batch_dlg, "BatchScanDialog")
        _assert_all_focusable_have_labels(batch_dlg, "BatchScanDialog")

        cmp_dlg = CompareQrDialog(None, storage=storage, workers=workers)
        _assert_unique_mnemonics(cmp_dlg, "CompareQrDialog")

        panel = QrKitSettingsPanel(None)
        panel.makeSettings(wx.BoxSizer(wx.VERTICAL))
        _assert_unique_mnemonics(panel, "QrKitSettingsPanel")
        _assert_all_focusable_have_labels(panel, "QrKitSettingsPanel")
    finally:
        workers.shutdown()
