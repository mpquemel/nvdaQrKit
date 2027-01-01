# -*- coding: UTF-8 -*-
"""Accessible batch QR scanning dialog for multiple image files or folders (TXT/CSV/JSON export)."""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Callable, List, Optional

import wx
from gui import guiHelper

from ..config_store import get_setting
from ..core.decoder import (
    export_batch_csv,
    export_batch_json,
    export_batch_txt,
    scan_batch,
)
from ..core.models import BatchItemResult, ScanReport
from ..core.payloads import payload_kind_label
from ..nvda_bridge.speech import (
    announce,
    is_secure_desktop,
    open_addon_help,
    play_error_tone,
    play_progress_tone,
    play_success_tone,
    safe_log,
)
from ..nvda_bridge.workers import BackgroundWorkerManager

import addonHandler

addonHandler.initTranslation()


class BatchScanDialog(wx.Dialog):
    """Scan multiple image files or folders in the background and export structured reports."""

    def __init__(
        self,
        parent: Optional[wx.Window],
        *,
        workers: BackgroundWorkerManager,
        on_inspect_report: Callable[[ScanReport], None],
        initial_paths: Optional[List[str]] = None,
    ) -> None:
        super().__init__(
            parent,
            # Translators: Title of the batch QR scanning dialog.
            title=_("NVDA QR Kit — Batch Scan"),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self._workers = workers
        self._on_inspect_report = on_inspect_report
        self._paths: List[str] = list(initial_paths or [])
        self._results: List[BatchItemResult] = []
        self._cancel_event: Optional[threading.Event] = None

        outer = wx.BoxSizer(wx.VERTICAL)
        sh = guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        pick_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Button to add image files to the batch scan queue.
        self._add_files_btn = wx.Button(self, label=_("Add &files..."))
        self._add_files_btn.Bind(wx.EVT_BUTTON, self._on_add_files)
        # Translators: Button to select a folder of images for batch scanning.
        self._add_folder_btn = wx.Button(self, label=_("Select f&older..."))
        self._add_folder_btn.Bind(wx.EVT_BUTTON, self._on_add_folder)
        # Translators: Button to clear the selected input files/folders list.
        self._clear_btn = wx.Button(self, label=_("Clear &queue"))
        self._clear_btn.Bind(wx.EVT_BUTTON, self._on_clear_queue)
        pick_row.Add(self._add_files_btn, flag=wx.RIGHT, border=6)
        pick_row.Add(self._add_folder_btn, flag=wx.RIGHT, border=6)
        pick_row.Add(self._clear_btn)
        sh.addItem(pick_row)

        # Translators: Checkbox to scan subfolders recursively.
        self._recursive_cb = sh.addItem(
            wx.CheckBox(self, label=_("Include su&bfolders"))
        )
        self._recursive_cb.SetValue(False)

        self._status_lbl = wx.StaticText(self, label="")
        sh.addItem(self._status_lbl)

        run_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Default button to start batch QR scanning.
        self._start_btn = wx.Button(self, label=_("&Start batch scan"))
        self._start_btn.SetDefault()
        self._start_btn.Bind(wx.EVT_BUTTON, self._on_start)
        # Translators: Button to cancel an in-progress batch scan.
        self._cancel_btn = wx.Button(self, label=_("C&ancel scan"))
        self._cancel_btn.Enable(False)
        self._cancel_btn.Bind(wx.EVT_BUTTON, self._on_cancel)
        run_row.Add(self._start_btn, flag=wx.RIGHT, border=6)
        run_row.Add(self._cancel_btn)
        sh.addItem(run_row)

        # Translators: Label for batch scan results list.
        self._list = sh.addLabeledControl(
            _("Batch &results:"),
            wx.ListCtrl,
            style=wx.LC_REPORT | wx.LC_SINGLE_SEL | wx.BORDER_SUNKEN,
            size=(640, 220),
        )
        # Translators: Column header for image filename.
        self._list.InsertColumn(0, _("File"), width=180)
        # Translators: Column header for number of QR codes decoded.
        self._list.InsertColumn(1, _("QRs"), width=50)
        # Translators: Column header for detected content type.
        self._list.InsertColumn(2, _("Type"), width=85)
        # Translators: Column header for summary or error.
        self._list.InsertColumn(3, _("Summary / Status"), width=310)

        out_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Button to inspect the selected file's decoded QR details.
        self._inspect_btn = wx.Button(self, label=_("&Inspect selected"))
        self._inspect_btn.Bind(wx.EVT_BUTTON, self._on_inspect_selected)
        # Translators: Button to export batch report as TXT.
        self._exp_txt_btn = wx.Button(self, label=_("Export &TXT..."))
        self._exp_txt_btn.Bind(wx.EVT_BUTTON, lambda _e: self._export("txt"))
        # Translators: Button to export batch report as CSV.
        self._exp_csv_btn = wx.Button(self, label=_("Export &CSV..."))
        self._exp_csv_btn.Bind(wx.EVT_BUTTON, lambda _e: self._export("csv"))
        # Translators: Button to export batch report as JSON.
        self._exp_json_btn = wx.Button(self, label=_("Export &JSON..."))
        self._exp_json_btn.Bind(wx.EVT_BUTTON, lambda _e: self._export("json"))
        # Translators: Button to close the dialog.
        self._close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Clos&e"))
        self._close_btn.Bind(wx.EVT_BUTTON, lambda _e: self.Close())

        for b in (self._inspect_btn, self._exp_txt_btn, self._exp_csv_btn, self._exp_json_btn):
            b.Enable(False)
            out_row.Add(b, flag=wx.RIGHT, border=6)
        out_row.Add(self._close_btn)
        sh.addItem(out_row)

        self.SetEscapeId(wx.ID_CANCEL)
        outer.Add(
            sh.sizer,
            border=guiHelper.BORDER_FOR_DIALOGS,
            flag=wx.ALL | wx.EXPAND,
            proportion=1,
        )
        self.SetSizerAndFit(outer)
        self.CentreOnScreen()

        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self.Bind(wx.EVT_CLOSE, self._on_close)
        self._refresh_queue_label()
        self._add_files_btn.SetFocus()

    def _refresh_queue_label(self) -> None:
        # Translators: Status line showing how many input files or folders are queued.
        self._status_lbl.SetLabel(
            _("Queued paths: {count}").format(count=len(self._paths))
        )
        self._start_btn.Enable(bool(self._paths))

    def _on_add_files(self, _event: wx.CommandEvent) -> None:
        if is_secure_desktop():
            return
        # Translators: File dialog title for selecting multiple images to batch scan.
        dlg = wx.FileDialog(
            self,
            message=_("Select image files to scan"),
            wildcard="Images (*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif;*.tif;*.tiff)|*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif;*.tif;*.tiff",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST | wx.FD_MULTIPLE,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                self._paths.extend(dlg.GetPaths())
                self._refresh_queue_label()
                # Translators: Announcement after adding files to batch scan queue.
                announce(_("{count} path(s) queued for batch scan.").format(count=len(self._paths)))
        finally:
            dlg.Destroy()

    def _on_add_folder(self, _event: wx.CommandEvent) -> None:
        if is_secure_desktop():
            return
        # Translators: Directory picker title for batch scanning a folder.
        dlg = wx.DirDialog(self, message=_("Select folder containing QR images"))
        try:
            if dlg.ShowModal() == wx.ID_OK:
                self._paths.append(dlg.GetPath())
                self._refresh_queue_label()
                # Translators: Announcement after queueing a folder.
                announce(_("Folder queued. {count} path(s) in queue.").format(count=len(self._paths)))
        finally:
            dlg.Destroy()

    def _on_clear_queue(self, _event: wx.CommandEvent) -> None:
        self._paths.clear()
        self._refresh_queue_label()
        # Translators: Announcement after clearing the batch queue.
        announce(_("Batch queue cleared."))

    def _on_start(self, _event: wx.CommandEvent) -> None:
        if not self._paths:
            return
        self._list.DeleteAllItems()
        self._results.clear()
        self._start_btn.Enable(False)
        self._cancel_btn.Enable(True)
        for b in (self._inspect_btn, self._exp_txt_btn, self._exp_csv_btn, self._exp_json_btn):
            b.Enable(False)

        recursive = bool(self._recursive_cb.GetValue())
        max_mb = int(get_setting("maxImageSizeMB"))
        tones_on = bool(get_setting("progressTones"))
        paths_copy = list(self._paths)

        def _on_progress(idx: int, total: int, _fname: str) -> None:
            if idx == 1 or idx == total or idx % 5 == 0:
                wx.CallAfter(self._update_progress, idx, total, tones_on)

        def _task(cancel_ev: threading.Event):
            return scan_batch(
                paths_copy,
                recursive=recursive,
                max_mb=max_mb,
                cancel_event=cancel_ev,
                progress_callback=_on_progress,
            )

        def _on_ok(items: List[BatchItemResult]) -> None:
            if not self:
                return
            self._cancel_event = None
            self._start_btn.Enable(True)
            self._cancel_btn.Enable(False)
            self._results = items
            decoded_files = 0
            error_files = 0
            total_qrs = 0
            for row_idx, item in enumerate(items):
                self._list.InsertItem(row_idx, item.file_name)
                if item.report.error:
                    error_files += 1
                    self._list.SetItem(row_idx, 1, "0")
                    self._list.SetItem(row_idx, 2, _("Error"))
                    self._list.SetItem(row_idx, 3, item.report.error)
                elif not item.report.items:
                    self._list.SetItem(row_idx, 1, "0")
                    self._list.SetItem(row_idx, 2, "-")
                    self._list.SetItem(row_idx, 3, _("No QR found"))
                else:
                    decoded_files += 1
                    total_qrs += len(item.report.items)
                    first = item.report.items[0]
                    self._list.SetItem(row_idx, 1, str(len(item.report.items)))
                    self._list.SetItem(
                        row_idx, 2, payload_kind_label(first.analysis.kind, translate=_)
                    )
                    self._list.SetItem(row_idx, 3, first.analysis.safe_summary)

            has_res = bool(items)
            for b in (self._inspect_btn, self._exp_txt_btn, self._exp_csv_btn, self._exp_json_btn):
                b.Enable(has_res)
            if has_res:
                self._list.Select(0)
                self._list.SetFocus()

            safe_log(
                "info",
                "batch_scan_done",
                batch_total=len(items),
                batch_decoded=decoded_files,
                batch_errors=error_files,
            )
            play_success_tone(tones_on)
            # Translators: Summary announcement when a batch scan finishes.
            msg = _(
                "Batch scan finished: {files} file(s) processed, {qrs} QR code(s) decoded, {errors} error(s)."
            ).format(files=len(items), qrs=total_qrs, errors=error_files)
            self._status_lbl.SetLabel(msg)
            announce(msg)

        def _on_err(exc: BaseException) -> None:
            if not self:
                return
            self._cancel_event = None
            self._start_btn.Enable(True)
            self._cancel_btn.Enable(False)
            play_error_tone(tones_on)
            announce(str(exc))

        self._cancel_event = self._workers.submit(
            _task,
            _on_ok,
            _on_err,
            timeout_sec=120.0,
            progress_tones=tones_on,
        )

    def _update_progress(self, idx: int, total: int, tones_on: bool) -> None:
        if not self:
            return
        play_progress_tone(tones_on)
        # Translators: Periodic progress message during batch scanning.
        msg = _("Scanning image {idx} of {total}...").format(idx=idx, total=total)
        self._status_lbl.SetLabel(msg)
        announce(msg)

    def _on_cancel(self, _event: wx.CommandEvent) -> None:
        if self._cancel_event is not None:
            self._cancel_event.set()
            self._cancel_btn.Enable(False)
            # Translators: Announcement when batch scan cancellation is requested.
            announce(_("Cancelling batch scan..."))

    def _on_inspect_selected(self, _event: wx.CommandEvent) -> None:
        idx = self._list.GetFirstSelected()
        if 0 <= idx < len(self._results):
            rep = self._results[idx].report
            if rep.items:
                self._on_inspect_report(rep)
            else:
                # Translators: Announcement when trying to inspect a file with no decoded QR.
                announce(_("No QR codes were decoded from the selected file."))

    def _export(self, fmt: str) -> None:
        if not self._results or is_secure_desktop():
            return
        ext_map = {
            "txt": ("batch-qr-report.txt", "Text report (*.txt)|*.txt", export_batch_txt),
            "csv": ("batch-qr-report.csv", "CSV spreadsheet (*.csv)|*.csv", export_batch_csv),
            "json": ("batch-qr-report.json", "JSON report (*.json)|*.json", export_batch_json),
        }
        default_name, wildcard, fn = ext_map[fmt]
        # Translators: Save dialog title for exporting a batch scan report.
        dlg = wx.FileDialog(
            self,
            message=_("Export batch report ({fmt})").format(fmt=fmt.upper()),
            defaultFile=default_name,
            wildcard=wildcard,
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                content = fn(self._results, mask_sensitive=True)
                Path(dlg.GetPath()).write_text(content, encoding="utf-8", newline="\n")
                # Translators: Announcement after exporting batch scan report.
                announce(_("Batch report saved ({fmt}).").format(fmt=fmt.upper()))
        finally:
            dlg.Destroy()

    def _on_close(self, event: wx.CloseEvent) -> None:
        if self._cancel_event is not None:
            self._cancel_event.set()
        event.Skip()

    def _on_char_hook(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        if key == wx.WXK_ESCAPE:
            if self._cancel_event is not None:
                self._on_cancel(event)  # type: ignore[arg-type]
            else:
                self.Close()
            return
        if key == wx.WXK_F1:
            open_addon_help()
            return
        event.Skip()
