# -*- coding: UTF-8 -*-
"""Accessible dialog for comparing two QR Codes (files, clipboard, favorites, or raw text)."""

from __future__ import annotations

from typing import List, Optional, Tuple

import wx
from gui import guiHelper

from ..config_store import get_setting
from ..core.decoder import decode_image
from ..core.models import ComparisonResult, FavoriteEntry, QrKitError
from ..core.payloads import compare_payloads
from ..core.storage import QrKitStorage
from ..nvda_bridge.clipboard_media import copy_text_to_clipboard, read_image_from_clipboard
from ..nvda_bridge.speech import (

    announce,
    is_secure_desktop,
    open_addon_help,
    play_error_tone,
    play_success_tone,
)
from ..nvda_bridge.workers import BackgroundWorkerManager

import addonHandler

addonHandler.initTranslation()


class CompareQrDialog(wx.Dialog):
    """Compare any two QR sources and report exact match or structured differences."""

    def __init__(
        self,
        parent: Optional[wx.Window],
        *,
        storage: QrKitStorage,
        workers: BackgroundWorkerManager,
    ) -> None:
        super().__init__(
            parent,
            # Translators: Title of the QR comparison dialog.
            title=_("NVDA QR Kit — Compare Two QRs"),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self._storage = storage
        self._workers = workers
        self._favorites: List[FavoriteEntry] = self._storage.load_favorites()

        outer = wx.BoxSizer(wx.VERTICAL)
        sh = guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        self._source_modes = ["file", "clipboard", "favorite", "text"]
        mode_labels = [
            # Translators: Compare source option for an image file.
            _("Image file"),
            # Translators: Compare source option for the current clipboard image.
            _("Clipboard image"),
            # Translators: Compare source option for a saved favorite.
            _("Saved favorite"),
            # Translators: Compare source option for raw text/payload.
            _("Raw text"),
        ]

        # Left QR side
        # Translators: Label for choosing the first QR source type.
        self._left_mode = sh.addLabeledControl(_("QR &1 source:"), wx.Choice, choices=mode_labels)
        self._left_mode.SetSelection(0)
        self._left_mode.Bind(wx.EVT_CHOICE, lambda _e: self._sync_side("left"))
        self._left_input, self._left_browse, self._left_fav = self._build_side_row(sh, "left")

        # Right QR side
        # Translators: Label for choosing the second QR source type.
        self._right_mode = sh.addLabeledControl(_("QR &2 source:"), wx.Choice, choices=mode_labels)
        self._right_mode.SetSelection(2 if self._favorites else 0)
        self._right_mode.Bind(wx.EVT_CHOICE, lambda _e: self._sync_side("right"))
        self._right_input, self._right_browse, self._right_fav = self._build_side_row(sh, "right")

        # Compare default button
        # Translators: Default button to run the QR comparison.
        self._compare_btn = wx.Button(self, label=_("C&ompare QRs"))
        self._compare_btn.SetDefault()
        self._compare_btn.Bind(wx.EVT_BUTTON, self._on_compare)
        sh.addItem(self._compare_btn)

        # Comparison report
        # Translators: Read-only multiline text showing QR comparison results.
        self._report_ctrl = sh.addLabeledControl(
            _("Comparison &report:"),
            wx.TextCtrl,
            style=wx.TE_MULTILINE | wx.TE_READONLY,
            size=(600, 180),
        )

        btn_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Button to copy the comparison report text.
        self._copy_btn = wx.Button(self, label=_("&Copy report"))
        self._copy_btn.Enable(False)
        self._copy_btn.Bind(wx.EVT_BUTTON, self._on_copy_report)
        # Translators: Button to close the dialog.
        self._close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Clos&e"))
        self._close_btn.Bind(wx.EVT_BUTTON, lambda _e: self.Close())
        btn_row.Add(self._copy_btn, flag=wx.RIGHT, border=8)
        btn_row.Add(self._close_btn)
        sh.addItem(btn_row)

        self.SetEscapeId(wx.ID_CANCEL)
        outer.Add(
            sh.sizer,
            border=guiHelper.BORDER_FOR_DIALOGS,
            flag=wx.ALL | wx.EXPAND,
            proportion=1,
        )
        self.SetSizerAndFit(outer)
        self.CentreOnScreen()

        self._sync_side("left")
        self._sync_side("right")
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self._left_mode.SetFocus()

    def _build_side_row(
        self, sh: guiHelper.BoxSizerHelper, side: str
    ) -> Tuple[wx.TextCtrl, wx.Button, wx.Choice]:
        row = wx.BoxSizer(wx.HORIZONTAL)
        txt = wx.TextCtrl(self, size=(380, -1))
        txt.SetName(_("QR 1 file path or text") if side == "left" else _("QR 2 file path or text"))
        # Translators: Button to browse for a QR image file to compare.
        btn = wx.Button(self, label=_("Browse..."))
        btn.Bind(wx.EVT_BUTTON, lambda _e, s=side: self._on_browse(s))
        fav_choices = [f.name for f in self._favorites] or [_("(No favorites saved)")]
        fav = wx.Choice(self, choices=fav_choices)
        fav.SetName(_("QR 1 favorite") if side == "left" else _("QR 2 favorite"))
        fav.SetSelection(0)
        row.Add(txt, proportion=1, flag=wx.RIGHT, border=6)
        row.Add(btn, flag=wx.RIGHT, border=6)
        row.Add(fav)
        sh.addItem(row, flag=wx.EXPAND)
        return txt, btn, fav

    def _sync_side(self, side: str) -> None:
        mode_ctrl = self._left_mode if side == "left" else self._right_mode
        inp = self._left_input if side == "left" else self._right_input
        btn = self._left_browse if side == "left" else self._right_browse
        fav = self._left_fav if side == "left" else self._right_fav
        mode = self._source_modes[max(0, mode_ctrl.GetSelection())]
        inp.Show(mode in ("file", "text"))
        btn.Show(mode == "file")
        fav.Show(mode == "favorite")
        self.Layout()

    def _on_browse(self, side: str) -> None:
        if is_secure_desktop():
            return
        # Translators: File picker title when choosing a QR image for comparison.
        dlg = wx.FileDialog(
            self,
            message=_("Select QR image file"),
            wildcard="Images (*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif;*.tif;*.tiff)|*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif;*.tif;*.tiff",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                target = self._left_input if side == "left" else self._right_input
                target.SetValue(dlg.GetPath())
        finally:
            dlg.Destroy()

    def _capture_side_spec(self, side: str) -> Tuple[str, object, str]:
        """Return (kind: 'text'|'image', value, label) on the main thread."""
        mode_ctrl = self._left_mode if side == "left" else self._right_mode
        inp = self._left_input if side == "left" else self._right_input
        fav = self._left_fav if side == "left" else self._right_fav
        mode = self._source_modes[max(0, mode_ctrl.GetSelection())]
        prefix = "QR 1" if side == "left" else "QR 2"

        if mode == "text":
            val = inp.GetValue().strip()
            if not val:
                raise QrKitError(_("{side}: please enter text to compare.").format(side=prefix))
            # Translators: Label identifying a raw text input side in QR comparison (e.g. 'QR 1 (text)').
            return ("text", val, _("{side} (text)").format(side=prefix))
        if mode == "favorite":
            idx = fav.GetSelection()
            if not self._favorites or idx < 0 or idx >= len(self._favorites):
                raise QrKitError(_("{side}: no saved favorite available.").format(side=prefix))
            entry = self._favorites[idx]
            return ("text", entry.content, f"{prefix} ({entry.name})")
        if mode == "clipboard":
            clip = read_image_from_clipboard()
            if clip is None:
                raise QrKitError(
                    _("{side}: clipboard does not contain an image or image file.").format(side=prefix)
                )
            return ("image", clip[0], f"{prefix} ({clip[1]})")
        # file
        path_str = inp.GetValue().strip()
        if not path_str:
            raise QrKitError(_("{side}: please select an image file.").format(side=prefix))
        return ("image", path_str, f"{prefix} ({path_str.split('/')[-1].split(chr(92))[-1]})")

    def _on_compare(self, _event: wx.CommandEvent) -> None:
        tones_on = bool(get_setting("progressTones"))
        try:
            left_spec = self._capture_side_spec("left")
            right_spec = self._capture_side_spec("right")
        except QrKitError as exc:
            play_error_tone(tones_on)
            announce(str(exc))
            return

        max_mb = int(get_setting("maxImageSizeMB"))
        self._compare_btn.Enable(False)

        def _resolve(spec: Tuple[str, object, str]) -> Tuple[str, str]:
            kind, val, label = spec
            if kind == "text":
                return str(val), label
            rep = decode_image(val, source_label=label, max_mb=max_mb)  # type: ignore[arg-type]
            if not rep.items:
                raise QrKitError(_("No QR code found in {label}.").format(label=label))
            return rep.items[0].raw_text, label

        def _task(_cancel):
            l_txt, l_lbl = _resolve(left_spec)
            r_txt, r_lbl = _resolve(right_spec)
            return compare_payloads(
                l_txt, r_txt, left_label=l_lbl, right_label=r_lbl, translate=_
            )

        def _on_ok(res: ComparisonResult) -> None:
            if not self:
                return
            self._compare_btn.Enable(True)
            lines = [res.summary, ""]
            lines.append(f"{res.left_label}: {res.left_analysis.safe_summary}")
            lines.append(f"{res.right_label}: {res.right_analysis.safe_summary}")
            if res.differences:
                lines.append("")
                lines.append(_("Differences:"))
                for d in res.differences:
                    lines.append(f"- {d}")
            self._report_ctrl.SetValue("\n".join(lines))
            self._copy_btn.Enable(True)
            self._report_ctrl.SetFocus()
            if res.identical:
                play_success_tone(tones_on)
            else:
                play_error_tone(tones_on)
            announce(res.summary)

        def _on_err(exc: BaseException) -> None:
            if not self:
                return
            self._compare_btn.Enable(True)
            play_error_tone(tones_on)
            announce(str(exc))

        self._workers.submit(_task, _on_ok, _on_err, progress_tones=tones_on)

    def _on_copy_report(self, _event: wx.CommandEvent) -> None:
        if copy_text_to_clipboard(self._report_ctrl.GetValue()):
            # Translators: Announcement after copying the QR comparison report.
            announce(_("Comparison report copied to clipboard."))

    def _on_char_hook(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        if key == wx.WXK_ESCAPE:
            self.Close()
            return
        if key == wx.WXK_F1:
            open_addon_help()
            return
        event.Skip()
