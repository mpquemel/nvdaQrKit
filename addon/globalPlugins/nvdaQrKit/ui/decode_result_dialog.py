# -*- coding: UTF-8 -*-
"""Accessible QR decode result inspection dialog with strict security controls.

Enter ALWAYS triggers Copy content (never opens a URL automatically).
Opening an allowed https/http URL requires clicking the explicit button and
confirming the exact scheme and destination domain in a confirmation dialog.
"""

from __future__ import annotations

from typing import Callable, List, Optional

import gui
import wx
from gui import guiHelper

from ..core.models import DecodedQr, ScanReport
from ..core.payloads import format_structured_summary, payload_kind_label
from ..nvda_bridge.clipboard_media import copy_text_to_clipboard
from ..nvda_bridge.speech import (

    announce,
    is_secure_desktop,
    open_addon_help,
    open_safe_url,
)
from .drop_target import QrImageDropTarget

import addonHandler

addonHandler.initTranslation()


class DecodeResultDialog(wx.Dialog):
    """Inspect single or multiple decoded QR codes safely and accessibly."""

    def __init__(
        self,
        parent: Optional[wx.Window],
        *,
        report: ScanReport,
        on_copy_secret: Callable[[str], None],
        on_save_favorite: Callable[[DecodedQr], None],
        on_decode_clipboard: Callable[[], None],
        on_drop_files: Callable[[List[str]], None],
    ) -> None:
        super().__init__(
            parent,
            # Translators: Title of the QR decoding results dialog.
            title=_("NVDA QR Kit — Decoded QR Result"),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self._report = report
        self._on_copy_secret = on_copy_secret
        self._on_save_favorite = on_save_favorite
        self._on_decode_clipboard = on_decode_clipboard
        self._on_drop_files = on_drop_files
        self._selected_index = 0

        main_sizer = wx.BoxSizer(wx.VERTICAL)
        s_helper = guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        # Translators: Header summarizing source image size and number of QR codes found.
        header_text = _(
            "Source: {source} ({width} x {height} px) — {count} QR code(s) found in {ms} ms."
        ).format(
            source=report.source_label,
            width=report.image_width,
            height=report.image_height,
            count=len(report.items),
            ms=report.elapsed_ms,
        )
        s_helper.addItem(wx.StaticText(self, label=header_text))

        # 1. Multi-QR list (displayed when > 1 QR found)
        self._list_ctrl: Optional[wx.ListCtrl] = None
        if len(report.items) > 1:
            # Translators: Label for the list of multiple decoded QR codes.
            self._list_ctrl = s_helper.addLabeledControl(
                _("Detected &QR codes:"),
                wx.ListCtrl,
                style=wx.LC_REPORT | wx.LC_SINGLE_SEL | wx.BORDER_SUNKEN,
                size=(620, 140),
            )
            # Translators: Column header for QR index number.
            self._list_ctrl.InsertColumn(0, _("#"), width=40)
            # Translators: Column header for payload type (URL, Pix, Wi-Fi, etc.).
            self._list_ctrl.InsertColumn(1, _("Type"), width=85)
            # Translators: Column header for brief safe summary.
            self._list_ctrl.InsertColumn(2, _("Summary"), width=285)
            # Translators: Column header for spatial position inside the image.
            self._list_ctrl.InsertColumn(3, _("Position"), width=110)
            # Translators: Column header for security status.
            self._list_ctrl.InsertColumn(4, _("Security"), width=90)

            for row_idx, item in enumerate(report.items):
                self._list_ctrl.InsertItem(row_idx, str(item.index))
                self._list_ctrl.SetItem(
                    row_idx, 1, payload_kind_label(item.analysis.kind, translate=_)
                )
                self._list_ctrl.SetItem(row_idx, 2, item.analysis.safe_summary)
                self._list_ctrl.SetItem(row_idx, 3, item.position_label)
                self._list_ctrl.SetItem(row_idx, 4, self._status_label(item.analysis.security_status))

            self._list_ctrl.Select(0)
            self._list_ctrl.Bind(wx.EVT_LIST_ITEM_SELECTED, self._on_list_selected)

        # 2. Structured summary (read-only multiline)
        # Translators: Label for the structured summary of the selected QR code.
        self._summary_ctrl = s_helper.addLabeledControl(
            _("&Structured summary:"),
            wx.TextCtrl,
            style=wx.TE_MULTILINE | wx.TE_READONLY,
            size=(620, 170),
        )

        # 3. Sensitive secret controls (shown only when item contains secret)
        self._secret_sizer = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Checkbox to reveal hidden Wi-Fi password or 2FA secret on screen.
        self._show_secret_cb = wx.CheckBox(self, label=_("Show &hidden secret on screen"))
        self._show_secret_cb.SetValue(False)
        self._show_secret_cb.Bind(wx.EVT_CHECKBOX, self._on_toggle_secret)
        # Translators: Button to copy the hidden password or 2FA secret to clipboard.
        self._copy_secret_btn = wx.Button(self, label=_("Copy &key/secret"))
        self._copy_secret_btn.Bind(wx.EVT_BUTTON, self._on_copy_secret_clicked)
        self._secret_sizer.Add(self._show_secret_cb, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=12)
        self._secret_sizer.Add(self._copy_secret_btn)
        s_helper.addItem(self._secret_sizer)

        # 4. Raw content (masked when sensitive until checkbox checked)
        # Translators: Label for the full raw payload text control.
        self._raw_ctrl = s_helper.addLabeledControl(
            _("Full &raw content:"),
            wx.TextCtrl,
            style=wx.TE_MULTILINE | wx.TE_READONLY,
            size=(620, 95),
        )

        # 5. Action buttons — Enter ALWAYS copies content (never opens URL!)
        btn_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Default button to copy QR content to clipboard.
        self._copy_btn = wx.Button(self, label=_("&Copy content"))
        self._copy_btn.SetDefault()
        self._copy_btn.Bind(wx.EVT_BUTTON, self._on_copy_content)
        btn_row.Add(self._copy_btn, flag=wx.RIGHT, border=8)

        # Translators: Contextual action button (Open URL or Copy Pix).
        self._context_btn = wx.Button(self, label=_("&Open in browser..."))
        self._context_btn.Bind(wx.EVT_BUTTON, self._on_context_action)
        btn_row.Add(self._context_btn, flag=wx.RIGHT, border=8)

        # Translators: Button to save the decoded QR into favorites.
        self._fav_btn = wx.Button(self, label=_("Save to fa&vorites..."))
        self._fav_btn.Bind(wx.EVT_BUTTON, self._on_save_favorite_clicked)
        btn_row.Add(self._fav_btn, flag=wx.RIGHT, border=8)

        # Translators: Button to close the dialog.
        self._close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Clos&e"))
        self._close_btn.Bind(wx.EVT_BUTTON, lambda _evt: self.Close())
        btn_row.Add(self._close_btn)
        s_helper.addItem(btn_row)

        self.SetEscapeId(wx.ID_CANCEL)
        main_sizer.Add(
            s_helper.sizer,
            border=guiHelper.BORDER_FOR_DIALOGS,
            flag=wx.ALL | wx.EXPAND,
            proportion=1,
        )
        self.SetSizerAndFit(main_sizer)
        self.CentreOnScreen()

        self.SetDropTarget(QrImageDropTarget(self._handle_drop))
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)

        self._populate_selected(0)
        if self._list_ctrl is not None:
            self._list_ctrl.SetFocus()
        else:
            self._summary_ctrl.SetFocus()

    def _status_label(self, status: str) -> str:
        mapping = {
            # Translators: Security status indicator for safe QR payloads.
            "safe": _("Safe"),
            # Translators: Security status indicator for QR payloads with warnings.
            "warning": _("Warning"),
            # Translators: Security status indicator for sensitive secrets (Wi-Fi/2FA).
            "sensitive": _("Sensitive"),
            # Translators: Security status indicator for blocked dangerous links.
            "blocked": _("Blocked"),
        }
        return mapping.get(status, status)

    def _current_item(self) -> Optional[DecodedQr]:
        if 0 <= self._selected_index < len(self._report.items):
            return self._report.items[self._selected_index]
        return None

    def _on_list_selected(self, event: wx.ListEvent) -> None:
        idx = event.GetIndex()
        if idx >= 0:
            self._populate_selected(idx)
        event.Skip()

    def _populate_selected(self, index: int) -> None:
        self._selected_index = index
        item = self._current_item()
        if item is None:
            return
        self._show_secret_cb.SetValue(False)
        self._refresh_fields(item, reveal=False)

    def _refresh_fields(self, item: DecodedQr, reveal: bool) -> None:
        analysis = item.analysis
        self._summary_ctrl.SetValue(
            format_structured_summary(analysis, reveal_secrets=reveal, translate=_)
        )
        raw_display = item.raw_text if (reveal or not analysis.is_sensitive) else analysis.masked_raw_text
        self._raw_ctrl.SetValue(raw_display)

        has_secret = bool(analysis.sensitive_fields)
        self._show_secret_cb.Show(has_secret)
        self._copy_secret_btn.Show(has_secret)

        # Configure contextual action button safely
        if analysis.kind == "url" and analysis.url_analysis is not None:
            ua = analysis.url_analysis
            self._context_btn.Show(True)
            if ua.allowed_to_open and not is_secure_desktop():
                # Translators: Button to open a verified https/http URL after user confirmation.
                self._context_btn.SetLabel(_("&Open in browser..."))
                self._context_btn.Enable(True)
            else:
                # Translators: Disabled button label when a dangerous URL scheme is blocked.
                self._context_btn.SetLabel(_("Opening blocked for security"))
                self._context_btn.Enable(False)
        elif analysis.kind == "pix":
            self._context_btn.Show(True)
            # Translators: Button to copy the Pix Copy-and-Paste BR Code string.
            self._context_btn.SetLabel(_("Copy &Pix Copy and Paste"))
            self._context_btn.Enable(True)
        else:
            self._context_btn.Show(False)

        self.Layout()

    def _on_toggle_secret(self, _event: wx.CommandEvent) -> None:
        item = self._current_item()
        if item is not None:
            self._refresh_fields(item, reveal=bool(self._show_secret_cb.GetValue()))

    def _on_copy_content(self, _event: wx.CommandEvent) -> None:
        item = self._current_item()
        if item is None:
            return
        if item.analysis.is_sensitive and not self._show_secret_cb.GetValue():
            # Copy full payload via timed secret handler so sensitive content gets auto-clear protection
            self._on_copy_secret(item.raw_text)
            return
        if copy_text_to_clipboard(item.raw_text):
            # Translators: Announcement after copying QR payload text.
            announce(_("QR content copied to clipboard."))
        else:
            # Translators: Error when clipboard could not be opened.
            announce(_("Could not copy to clipboard."))

    def _on_copy_secret_clicked(self, _event: wx.CommandEvent) -> None:
        item = self._current_item()
        if item is None or not item.analysis.sensitive_fields:
            return
        secret_val = next(iter(item.analysis.sensitive_fields.values()))
        self._on_copy_secret(secret_val)

    def _on_context_action(self, _event: wx.CommandEvent) -> None:
        item = self._current_item()
        if item is None:
            return
        analysis = item.analysis
        if analysis.kind == "pix":
            if copy_text_to_clipboard(item.raw_text):
                # Translators: Announcement after copying a Pix BR Code.
                announce(_("Pix Copy and Paste code copied to clipboard."))
            return

        if analysis.kind == "url" and analysis.url_analysis is not None:
            ua = analysis.url_analysis
            if not ua.allowed_to_open:
                # Translators: Announcement when opening a blocked URL is attempted.
                announce(_("Opening this link is blocked for security."))
                return
            warn_block = ""
            if ua.warnings:
                warn_block = "\n\n" + "\n".join(f"- {w}" for w in ua.warnings)
            # Translators: Confirmation message shown before opening a web URL in the browser.
            msg = _(
                "Open this web link in your default browser?\n\n"
                "Scheme: {scheme}\n"
                "Destination domain: {domain}\n"
                "Full link: {url}{warnings}"
            ).format(
                scheme=ua.scheme.upper(),
                domain=ua.real_host,
                url=ua.normalized_url,
                warnings=warn_block,
            )
            # Translators: Title of confirmation dialog before opening a URL.
            dlg = gui.message.MessageDialog(
                self,
                msg,
                _("Confirm opening web link"),
                gui.message.DialogType.WARNING if ua.warnings else gui.message.DialogType.STANDARD,
                buttons=gui.message.DefaultButtonSet.YES_NO,
            )
            try:
                res = dlg.ShowModal()
            finally:
                dlg.Destroy()
            if res == gui.message.ReturnCode.YES:
                if open_safe_url(ua):
                    # Translators: Announcement after opening a confirmed link.
                    announce(_("Opening link in browser."))
                else:
                    # Translators: Announcement if opening the link failed.
                    announce(_("Could not open link in browser."))

    def _on_save_favorite_clicked(self, _event: wx.CommandEvent) -> None:
        item = self._current_item()
        if item is not None:
            self._on_save_favorite(item)

    def _handle_drop(self, files: List[str]) -> None:
        self.Close()
        wx.CallAfter(self._on_drop_files, files)

    def _on_char_hook(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        ctrl = event.ControlDown()
        if key == wx.WXK_ESCAPE:
            self.Close()
            return
        if key == wx.WXK_F1:
            open_addon_help()
            return
        if ctrl and key in (ord("V"), ord("v")):
            self.Close()
            wx.CallAfter(self._on_decode_clipboard)
            return
        if ctrl and key in (ord("C"), ord("c")) and self._list_ctrl is not None and self.FindFocus() is self._list_ctrl:
            self._on_copy_content(event)  # type: ignore[arg-type]
            return
        event.Skip()
