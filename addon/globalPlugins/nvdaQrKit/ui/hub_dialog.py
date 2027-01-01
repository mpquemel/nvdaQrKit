# -*- coding: UTF-8 -*-
"""Central Hub dialog for NVDA QR Kit (opened by NVDA+Control+Shift+Q).

Supports direct single-letter keys (G, F, L, W, S, O, B, C, V, H, R, P),
Ctrl+V for instant clipboard reading, F1 for help, Esc to close, and
drag-and-drop of image files.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional

import gui
import wx
from gui import guiHelper

from ..nvda_bridge.speech import open_addon_help
from ..nvda_bridge.text_sources import ContextSnapshot
from .drop_target import QrImageDropTarget

import addonHandler

addonHandler.initTranslation()



class QrKitHubDialog(wx.Dialog):
    """Accessible single-entry Hub with direct single-letter command dispatch."""

    def __init__(
        self,
        parent: Optional[wx.Window],
        *,
        snapshot: ContextSnapshot,
        history_enabled: bool,
        has_last_result: bool,
        actions: Dict[str, Callable[[], None]],
        on_drop_files: Callable[[List[str]], None],
    ) -> None:
        super().__init__(
            parent,
            # Translators: Title of the main NVDA QR Kit Hub dialog.
            title=_("NVDA QR Kit — Hub"),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self._snapshot = snapshot
        self._actions = actions
        self._on_drop_files = on_drop_files
        self._key_map: Dict[int, str] = {}

        main_sizer = wx.BoxSizer(wx.VERTICAL)
        s_helper = guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        # Translators: Brief hint in the Hub explaining single-letter keys and Ctrl+V.
        intro = wx.StaticText(
            self,
            label=_(
                "Choose an action below, press its shortcut letter directly, "
                "press Ctrl+V to read a QR code from the clipboard, or press F1 for the manual."
            ),
        )
        s_helper.addItem(intro)

        if snapshot.clipboard_has_image:
            # Translators: Button label when an image is detected on the clipboard.
            clip_label = _("Read QR from c&lipboard — image detected (L)")
        else:
            # Translators: Button label to read a QR code from the clipboard.
            clip_label = _("Read QR from c&lipboard (L)")

        button_specs: List[tuple[str, str, int, bool]] = [
            # Translators: Hub button to open the QR Code generator dialog.
            ("generate", _("&Generate QR... (G)"), ord("G"), True),
            # Translators: Hub button to read a QR Code from an image file.
            ("read_file", _("Read QR from &file... (F)"), ord("F"), True),
            ("read_clipboard", clip_label, ord("L"), True),
            # Translators: Hub button to scan the window active before opening the Hub.
            ("scan_window", _("Scan previous &window (W)"), ord("W"), True),
            # Translators: Hub button to scan the entire screen.
            ("scan_screen", _("Scan entire &screen (S)"), ord("S"), True),
            # Translators: Hub button to scan the current NVDA navigator object.
            ("scan_navigator", _("Scan navigator &object (O)"), ord("O"), True),
            # Translators: Hub button to batch scan multiple image files or a folder.
            ("batch_scan", _("&Batch scan folder or files... (B)"), ord("B"), True),
            # Translators: Hub button to compare two QR Codes.
            ("compare", _("&Compare two QRs... (C)"), ord("C"), True),
            # Translators: Hub button to manage saved favorite QR Codes.
            ("favorites", _("Fa&vorites... (V)"), ord("V"), True),
        ]
        if history_enabled:
            # Translators: Hub button to open opt-in QR Code history.
            button_specs.append(("history", _("&History... (H)"), ord("H"), True))

        button_specs.extend(
            [
                # Translators: Hub button to repeat the last decoded QR result.
                ("repeat_last", _("&Repeat last result (R)"), ord("R"), has_last_result),
                # Translators: Hub button to open NVDA QR Kit settings.
                ("settings", _("&Preferences... (P)"), ord("P"), True),
            ]
        )

        self._buttons: Dict[str, wx.Button] = {}
        first_btn: Optional[wx.Button] = None

        for action_id, label, key_code, enabled in button_specs:
            btn = wx.Button(self, label=label)
            btn.Enable(enabled)
            btn.Bind(wx.EVT_BUTTON, lambda _evt, aid=action_id: self._invoke(aid))
            s_helper.addItem(btn, flag=wx.EXPAND)
            self._buttons[action_id] = btn
            if enabled:
                self._key_map[key_code] = action_id
            if first_btn is None:
                first_btn = btn

        # Translators: Button to close the dialog.
        self._close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Clos&e (Esc)"))
        self._close_btn.Bind(wx.EVT_BUTTON, lambda _evt: self.Close())
        s_helper.addItem(self._close_btn, flag=wx.EXPAND)

        self.SetEscapeId(wx.ID_CANCEL)
        main_sizer.Add(
            s_helper.sizer,
            border=guiHelper.BORDER_FOR_DIALOGS,
            flag=wx.ALL | wx.EXPAND,
            proportion=1,
        )
        self.SetSizerAndFit(main_sizer)
        self.SetMinSize((420, -1))
        self.CentreOnScreen()

        self.SetDropTarget(QrImageDropTarget(self._handle_dropped_files))
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)

        if first_btn is not None:
            first_btn.SetFocus()

    def _invoke(self, action_id: str) -> None:
        cb = self._actions.get(action_id)
        self.Close()
        if cb is not None:
            wx.CallAfter(cb)

    def _handle_dropped_files(self, files: List[str]) -> None:
        self.Close()
        wx.CallAfter(self._on_drop_files, files)

    def _on_char_hook(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        ctrl = event.ControlDown()
        alt = event.AltDown()

        if key == wx.WXK_ESCAPE:
            self.Close()
            return
        if key == wx.WXK_F1:
            open_addon_help()
            return
        if ctrl and not alt and key in (ord("V"), ord("v")):
            self._invoke("read_clipboard")
            return
        if not ctrl and not alt:
            upper_key = ord(chr(key).upper()) if 0 < key < 128 else key
            action_id = self._key_map.get(upper_key)
            if action_id is not None:
                self._invoke(action_id)
                return
        event.Skip()
