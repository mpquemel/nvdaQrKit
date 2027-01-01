# -*- coding: UTF-8 -*-
"""Accessible dialogs for managing saved Favorites and opt-in History."""

from __future__ import annotations

from typing import Callable, List, Optional

import gui
import wx
from gui import guiHelper

from ..core.models import FavoriteEntry, HistoryEntry, QrKitError
from ..core.payloads import payload_kind_label
from ..core.storage import QrKitStorage
from ..nvda_bridge.clipboard_media import copy_text_to_clipboard
from ..nvda_bridge.speech import announce, can_write_to_disk, is_secure_desktop, open_addon_help

import addonHandler

addonHandler.initTranslation()



class FavoritesDialog(wx.Dialog):
    """Manage explicitly saved QR favorites with portable JSON export/import."""

    def __init__(
        self,
        parent: Optional[wx.Window],
        *,
        storage: QrKitStorage,
        on_regenerate: Callable[[FavoriteEntry], None],
    ) -> None:
        super().__init__(
            parent,
            # Translators: Title of the Favorites manager dialog.
            title=_("NVDA QR Kit — Favorites"),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self._storage = storage
        self._on_regenerate = on_regenerate
        self._items: List[FavoriteEntry] = []

        outer = wx.BoxSizer(wx.VERTICAL)
        sh = guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        # Translators: Label for the favorites list control.
        self._list = sh.addLabeledControl(
            _("Saved &favorites:"),
            wx.ListCtrl,
            style=wx.LC_REPORT | wx.LC_SINGLE_SEL | wx.BORDER_SUNKEN,
            size=(600, 220),
        )
        # Translators: Column header for favorite name.
        self._list.InsertColumn(0, _("Name"), width=200)
        # Translators: Column header for favorite payload type.
        self._list.InsertColumn(1, _("Type"), width=90)
        # Translators: Column header for favorite ECC level.
        self._list.InsertColumn(2, _("ECC"), width=55)
        # Translators: Column header for favorite preset ID.
        self._list.InsertColumn(3, _("Preset"), width=130)
        # Translators: Column header for favorite creation timestamp.
        self._list.InsertColumn(4, _("Created"), width=120)

        btn_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Default button to open the Generate dialog populated with the selected favorite.
        self._gen_btn = wx.Button(self, label=_("&Generate QR"))
        self._gen_btn.SetDefault()
        self._gen_btn.Bind(wx.EVT_BUTTON, self._on_gen_clicked)
        # Translators: Button to copy the selected favorite's content to clipboard.
        self._copy_btn = wx.Button(self, label=_("&Copy content"))
        self._copy_btn.Bind(wx.EVT_BUTTON, self._on_copy_clicked)
        # Translators: Button to rename the selected favorite.
        self._rename_btn = wx.Button(self, label=_("&Rename..."))
        self._rename_btn.Bind(wx.EVT_BUTTON, self._on_rename_clicked)
        # Translators: Button to delete the selected favorite.
        self._del_btn = wx.Button(self, label=_("&Delete"))
        self._del_btn.Bind(wx.EVT_BUTTON, self._on_delete_clicked)
        # Translators: Button to export all favorites to a portable JSON backup file.
        self._export_btn = wx.Button(self, label=_("E&xport JSON..."))
        self._export_btn.Bind(wx.EVT_BUTTON, self._on_export_clicked)
        # Translators: Button to import favorites from a JSON backup file.
        self._import_btn = wx.Button(self, label=_("&Import JSON..."))
        self._import_btn.Bind(wx.EVT_BUTTON, self._on_import_clicked)
        # Translators: Button to close the dialog.
        self._close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Clos&e"))
        self._close_btn.Bind(wx.EVT_BUTTON, lambda _e: self.Close())

        for b in (
            self._gen_btn,
            self._copy_btn,
            self._rename_btn,
            self._del_btn,
            self._export_btn,
            self._import_btn,
            self._close_btn,
        ):
            btn_row.Add(b, flag=wx.RIGHT, border=6)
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

        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self._reload()
        self._list.SetFocus()

    def _reload(self) -> None:
        self._list.DeleteAllItems()
        self._items = self._storage.load_favorites()
        for i, entry in enumerate(self._items):
            self._list.InsertItem(i, entry.name)
            self._list.SetItem(i, 1, payload_kind_label(entry.payload_kind, translate=_))
            self._list.SetItem(i, 2, entry.ecc)
            self._list.SetItem(i, 3, entry.preset_id)
            self._list.SetItem(i, 4, entry.created_at[:10])
        has_any = bool(self._items)
        if has_any:
            self._list.Select(0)
        for b in (self._gen_btn, self._copy_btn, self._rename_btn, self._del_btn, self._export_btn):
            b.Enable(has_any)

    def _selected_entry(self) -> Optional[FavoriteEntry]:
        idx = self._list.GetFirstSelected()
        if 0 <= idx < len(self._items):
            return self._items[idx]
        return None

    def _on_gen_clicked(self, _event: wx.CommandEvent) -> None:
        entry = self._selected_entry()
        if entry is None:
            return
        self.Close()
        wx.CallAfter(self._on_regenerate, entry)

    def _on_copy_clicked(self, _event: wx.CommandEvent) -> None:
        entry = self._selected_entry()
        if entry is None:
            return
        if copy_text_to_clipboard(entry.content):
            # Translators: Announcement after copying favorite payload text.
            announce(_("Favorite content copied to clipboard."))

    def _on_rename_clicked(self, _event: wx.CommandEvent) -> None:
        entry = self._selected_entry()
        if entry is None or not can_write_to_disk():
            return
        # Translators: Prompt for renaming an existing favorite.
        dlg = wx.TextEntryDialog(self, _("New name for favorite:"), _("Rename favorite"), value=entry.name)
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            new_name = dlg.GetValue().strip()
        finally:
            dlg.Destroy()
        if new_name:
            self._storage.rename_favorite(entry.id, new_name)
            self._reload()
            # Translators: Announcement after renaming a favorite.
            announce(_("Favorite renamed to '{name}'.").format(name=new_name))

    def _on_delete_clicked(self, _event: wx.CommandEvent) -> None:
        entry = self._selected_entry()
        if entry is None or not can_write_to_disk():
            return
        # Translators: Confirmation dialog before deleting a saved favorite.
        dlg = gui.message.MessageDialog(
            self,
            _("Delete favorite '{name}'?").format(name=entry.name),
            _("Confirm delete"),
            gui.message.DialogType.WARNING,
            buttons=gui.message.DefaultButtonSet.YES_NO,
        )
        try:
            res = dlg.ShowModal()
        finally:
            dlg.Destroy()
        if res == gui.message.ReturnCode.YES:
            self._storage.delete_favorite(entry.id)
            self._reload()
            # Translators: Announcement after deleting a favorite.
            announce(_("Favorite deleted."))

    def _on_export_clicked(self, _event: wx.CommandEvent) -> None:
        if is_secure_desktop():
            return
        # Translators: Save dialog title for exporting favorites JSON.
        dlg = wx.FileDialog(
            self,
            message=_("Export favorites backup"),
            defaultFile="nvda-qr-kit-favorites.json",
            wildcard="JSON files (*.json)|*.json",
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                count = self._storage.export_favorites(dlg.GetPath())
                # Translators: Announcement after exporting favorites JSON backup.
                announce(_("Exported {count} favorite(s).").format(count=count))
        finally:
            dlg.Destroy()

    def _on_import_clicked(self, _event: wx.CommandEvent) -> None:
        if is_secure_desktop() or not can_write_to_disk():
            return
        # Translators: Open dialog title for importing favorites JSON.
        dlg = wx.FileDialog(
            self,
            message=_("Import favorites backup"),
            wildcard="JSON files (*.json)|*.json",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                try:
                    added = self._storage.import_favorites(dlg.GetPath(), merge=True)
                    self._reload()
                    # Translators: Announcement after importing favorites JSON backup.
                    announce(_("Imported {count} favorite(s).").format(count=added))
                except QrKitError as exc:
                    announce(str(exc))
        finally:
            dlg.Destroy()

    def _on_char_hook(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        ctrl = event.ControlDown()
        if key == wx.WXK_ESCAPE:
            self.Close()
            return
        if key == wx.WXK_F1:
            open_addon_help()
            return
        if key == wx.WXK_DELETE:
            self._on_delete_clicked(event)  # type: ignore[arg-type]
            return
        if ctrl and key in (ord("C"), ord("c")):
            self._on_copy_clicked(event)  # type: ignore[arg-type]
            return
        event.Skip()


class HistoryDialog(wx.Dialog):
    """Browse and clear opt-in QR Code history."""

    def __init__(
        self,
        parent: Optional[wx.Window],
        *,
        storage: QrKitStorage,
        on_open_content: Callable[[str], None],
    ) -> None:
        super().__init__(
            parent,
            # Translators: Title of the opt-in History dialog.
            title=_("NVDA QR Kit — History"),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self._storage = storage
        self._on_open_content = on_open_content
        self._items: List[HistoryEntry] = []

        outer = wx.BoxSizer(wx.VERTICAL)
        sh = guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        # Translators: Label for the opt-in history list control.
        self._list = sh.addLabeledControl(
            _("Recent QR &history:"),
            wx.ListCtrl,
            style=wx.LC_REPORT | wx.LC_SINGLE_SEL | wx.BORDER_SUNKEN,
            size=(620, 220),
        )
        # Translators: Column header for timestamp.
        self._list.InsertColumn(0, _("Timestamp"), width=140)
        # Translators: Column header for action (generated or decoded).
        self._list.InsertColumn(1, _("Action"), width=85)
        # Translators: Column header for payload type.
        self._list.InsertColumn(2, _("Type"), width=80)
        # Translators: Column header for safe summary.
        self._list.InsertColumn(3, _("Summary"), width=300)

        btn_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Default button to copy selected history content.
        self._copy_btn = wx.Button(self, label=_("&Copy content"))
        self._copy_btn.SetDefault()
        self._copy_btn.Bind(wx.EVT_BUTTON, self._on_copy)
        # Translators: Button to regenerate QR from selected history entry.
        self._regen_btn = wx.Button(self, label=_("&Regenerate QR"))
        self._regen_btn.Bind(wx.EVT_BUTTON, self._on_regen)
        # Translators: Button to delete a single history item.
        self._del_btn = wx.Button(self, label=_("&Delete item"))
        self._del_btn.Bind(wx.EVT_BUTTON, self._on_delete)
        # Translators: Button to clear the entire history file immediately.
        self._clear_btn = wx.Button(self, label=_("C&lear all history"))
        self._clear_btn.Bind(wx.EVT_BUTTON, self._on_clear_all)
        # Translators: Button to close the dialog.
        self._close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Clos&e"))
        self._close_btn.Bind(wx.EVT_BUTTON, lambda _e: self.Close())

        for b in (self._copy_btn, self._regen_btn, self._del_btn, self._clear_btn, self._close_btn):
            btn_row.Add(b, flag=wx.RIGHT, border=6)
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

        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self._reload()
        self._list.SetFocus()

    def _reload(self) -> None:
        self._list.DeleteAllItems()
        self._items = self._storage.load_history()
        action_labels = {
            # Translators: History table action label for a generated QR code.
            "generated": _("Generated"),
            # Translators: History table action label for a decoded QR code.
            "decoded": _("Decoded"),
        }
        for i, entry in enumerate(self._items):
            self._list.InsertItem(i, entry.timestamp.replace("T", " ").replace("Z", ""))
            self._list.SetItem(i, 1, action_labels.get(entry.action, entry.action))
            self._list.SetItem(i, 2, payload_kind_label(entry.payload_kind, translate=_))
            self._list.SetItem(i, 3, entry.summary)
        has_any = bool(self._items)
        if has_any:
            self._list.Select(0)
        for b in (self._copy_btn, self._regen_btn, self._del_btn, self._clear_btn):
            b.Enable(has_any)

    def _selected(self) -> Optional[HistoryEntry]:
        idx = self._list.GetFirstSelected()
        if 0 <= idx < len(self._items):
            return self._items[idx]
        return None

    def _on_copy(self, _event: wx.CommandEvent) -> None:
        entry = self._selected()
        if entry and copy_text_to_clipboard(entry.content):
            # Translators: Announcement after copying a history entry.
            announce(_("History content copied to clipboard."))

    def _on_regen(self, _event: wx.CommandEvent) -> None:
        entry = self._selected()
        if entry is None:
            return
        self.Close()
        wx.CallAfter(self._on_open_content, entry.content)

    def _on_delete(self, _event: wx.CommandEvent) -> None:
        entry = self._selected()
        if entry is None:
            return
        self._storage.delete_history_entry(entry.id)
        self._reload()
        # Translators: Announcement after deleting one history entry.
        announce(_("History item removed."))

    def _on_clear_all(self, _event: wx.CommandEvent) -> None:
        # Translators: Confirmation before clearing all history.
        dlg = gui.message.MessageDialog(
            self,
            _("Permanently delete all saved QR history?"),
            _("Confirm clear history"),
            gui.message.DialogType.WARNING,
            buttons=gui.message.DefaultButtonSet.YES_NO,
        )
        try:
            res = dlg.ShowModal()
        finally:
            dlg.Destroy()
        if res == gui.message.ReturnCode.YES:
            self._storage.clear_history()
            self._reload()
            # Translators: Announcement after clearing all history.
            announce(_("All QR history cleared."))

    def _on_char_hook(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        ctrl = event.ControlDown()
        if key == wx.WXK_ESCAPE:
            self.Close()
            return
        if key == wx.WXK_F1:
            open_addon_help()
            return
        if key == wx.WXK_DELETE:
            self._on_delete(event)  # type: ignore[arg-type]
            return
        if ctrl and key in (ord("C"), ord("c")):
            self._on_copy(event)  # type: ignore[arg-type]
            return
        event.Skip()
