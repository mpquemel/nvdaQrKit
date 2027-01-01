"""Regression test: in a structured content mode, the generator must use the
wizard fields even when the Content box still holds text from a previous
content type (previously produced a plain-text QR)."""

from __future__ import annotations

from pathlib import Path

from globalPlugins.nvdaQrKit.config_store import init_config
from globalPlugins.nvdaQrKit.core.storage import QrKitStorage
from globalPlugins.nvdaQrKit.nvda_bridge.text_sources import ContextSnapshot
from globalPlugins.nvdaQrKit.nvda_bridge.workers import BackgroundWorkerManager
from globalPlugins.nvdaQrKit.ui.generate_dialog import GenerateQrDialog


def _make_dialog(isolated_nvda_env: Path) -> GenerateQrDialog:
    init_config()
    storage = QrKitStorage(isolated_nvda_env)
    workers = BackgroundWorkerManager(max_workers=1)
    return GenerateQrDialog(
        None,
        snapshot=ContextSnapshot(selected_text="", clipboard_text="", navigator_text=""),
        storage=storage,
        workers=workers,
    )


def test_structured_mode_uses_wizard_over_stale_content(isolated_nvda_env: Path) -> None:
    dlg = _make_dialog(isolated_nvda_env)
    try:
        # Simulate leftover text from a previous content type.
        dlg._content_ctrl.SetValue("texto antigo sem valor")

        # Switch to Email (mailto) mode and fill the wizard fields.
        email_idx = dlg._mode_ids.index("email")
        dlg._mode_choice.SetSelection(email_idx)
        dlg._on_mode_changed(None)  # type: ignore[arg-type]

        # Changing to a structured mode clears the stale Content box.
        assert dlg._content_ctrl.GetValue() == ""

        dlg._wizard_controls["address"].SetValue("teste@exemplo.com")
        dlg._wizard_controls["subject"].SetValue("Oi")

        # Simulate a click on Generate without pressing "Build content from wizard fields".
        dlg._on_generate(None)  # type: ignore[arg-type]
        assert dlg._content_ctrl.GetValue().startswith("mailto:teste@exemplo.com")
        assert "subject=Oi" in dlg._content_ctrl.GetValue()
    finally:
        try:
            dlg._workers.shutdown()  # type: ignore[attr-defined]
        except Exception:
            pass


def test_structured_mode_pix_builds_emv_payload(isolated_nvda_env: Path) -> None:
    dlg = _make_dialog(isolated_nvda_env)
    try:
        pix_idx = dlg._mode_ids.index("pix")
        dlg._mode_choice.SetSelection(pix_idx)
        dlg._on_mode_changed(None)  # type: ignore[arg-type]

        dlg._wizard_controls["pix_key"].SetValue("teste@exemplo.com")
        dlg._wizard_controls["merchant_name"].SetValue("Padaria")
        dlg._wizard_controls["merchant_city"].SetValue("Saquarema")
        dlg._wizard_controls["amount"].SetValue("10.00")

        dlg._on_generate(None)  # type: ignore[arg-type]
        value = dlg._content_ctrl.GetValue()
        assert value.startswith("000201")
        assert "br.gov.bcb.pix" in value
    finally:
        try:
            dlg._workers.shutdown()  # type: ignore[attr-defined]
        except Exception:
            pass
