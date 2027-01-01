# -*- coding: UTF-8 -*-
"""NVDA Settings panel for NVDA QR Kit (inherits public gui.settingsDialogs.SettingsPanel)."""

from __future__ import annotations

from typing import List

import gui
import wx
from gui import guiHelper

from ..config_store import get_data_dir, get_setting, set_setting
from ..core.presets import list_all_presets
from ..core.storage import QrKitStorage
from ..nvda_bridge.speech import announce, can_write_to_disk

import addonHandler

addonHandler.initTranslation()



class QrKitSettingsPanel(gui.settingsDialogs.SettingsPanel):
    """Settings category panel registered under NVDA Preferences -> Settings -> NVDA QR Kit."""

    # Translators: Title of the NVDA QR Kit category in NVDA Settings.
    title = _("NVDA QR Kit")

    def makeSettings(self, settingsSizer: wx.Sizer) -> None:
        s_helper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
        self._storage = QrKitStorage(get_data_dir(), allow_write=can_write_to_disk())
        self._presets = list_all_presets(self._storage.load_custom_presets())
        self._initial_history_enabled = bool(get_setting("enableHistory"))

        # Translators: Setting label for default QR error correction level.
        self._ecc_choice = s_helper.addLabeledControl(
            _("Default &error correction level:"),
            wx.Choice,
            choices=[
                # Translators: ECC Level L choice label.
                _("L — Low (7% recovery)"),
                # Translators: ECC Level M choice label.
                _("M — Medium (15% recovery, recommended)"),
                # Translators: ECC Level Q choice label.
                _("Q — Quartile (25% recovery)"),
                # Translators: ECC Level H choice label.
                _("H — High (30% recovery, best for logos)"),
            ],
        )
        self._ecc_codes = ["L", "M", "Q", "H"]
        cur_ecc = str(get_setting("defaultEcc")).upper()
        self._ecc_choice.SetSelection(
            self._ecc_codes.index(cur_ecc) if cur_ecc in self._ecc_codes else 1
        )

        # Translators: Setting label for default module size in pixels.
        self._scale_spin = s_helper.addLabeledControl(
            _("Default module &scale (pixels per module):"),
            wx.SpinCtrl,
            min=2,
            max=40,
            initial=int(get_setting("defaultScale")),
        )

        # Translators: Setting label for default quiet zone margin in modules.
        self._qz_spin = s_helper.addLabeledControl(
            _("Default &quiet zone (modules, ISO minimum 4):"),
            wx.SpinCtrl,
            min=0,
            max=16,
            initial=int(get_setting("defaultQuietZone")),
        )

        preset_labels: List[str] = [p.name for p in self._presets]
        # Translators: Setting label for default visual appearance preset.
        self._preset_choice = s_helper.addLabeledControl(
            _("Default appearance &preset:"),
            wx.Choice,
            choices=preset_labels,
        )
        cur_preset = str(get_setting("defaultPreset"))
        preset_ids = [p.id for p in self._presets]
        self._preset_choice.SetSelection(
            preset_ids.index(cur_preset) if cur_preset in preset_ids else 0
        )

        # Translators: Setting checkbox to verify every generated QR locally with zxing-cpp.
        self._auto_verify_cb = s_helper.addItem(
            wx.CheckBox(
                self,
                label=_("&Automatically verify generated QR codes locally"),
            )
        )
        self._auto_verify_cb.SetValue(bool(get_setting("autoVerifyGenerated")))

        # Translators: Setting checkbox to play subtle tones during longer scans or layer mode.
        self._tones_cb = s_helper.addItem(
            wx.CheckBox(self, label=_("Play subtle progress &tones"))
        )
        self._tones_cb.SetValue(bool(get_setting("progressTones")))

        # Translators: Setting label for maximum raster image file size in megabytes.
        self._max_mb_spin = s_helper.addLabeledControl(
            _("&Maximum image file size to decode (MB):"),
            wx.SpinCtrl,
            min=1,
            max=50,
            initial=int(get_setting("maxImageSizeMB")),
        )

        # Translators: Setting label for timed auto-clear of copied sensitive secrets.
        self._secret_timeout_spin = s_helper.addLabeledControl(
            _("Auto-clear copied se&crets from clipboard after (seconds, 0 to disable):"),
            wx.SpinCtrl,
            min=0,
            max=300,
            initial=int(get_setting("clipboardSecretTimeoutSec")),
        )

        # Translators: Setting checkbox for layered Q-key mode vs opening the Hub directly.
        self._layered_cb = s_helper.addItem(
            wx.CheckBox(
                self,
                label=_(
                    "Use &layered Q-key command mode on NVDA+Control+Shift+Q "
                    "(instead of opening the Hub immediately)"
                ),
            )
        )
        self._layered_cb.SetValue(bool(get_setting("useLayeredKeyMode")))

        # Translators: Privacy setting checkbox to opt in to saving QR history locally.
        self._history_cb = s_helper.addItem(
            wx.CheckBox(
                self,
                label=_("Enable local QR &history (off by default for privacy)"),
            )
        )
        self._history_cb.SetValue(self._initial_history_enabled)

        # Translators: Setting label for maximum history entries retained on disk.
        self._hist_max_spin = s_helper.addLabeledControl(
            _("Maximum history &items to keep:"),
            wx.SpinCtrl,
            min=5,
            max=200,
            initial=int(get_setting("historyMaxItems")),
        )

        # Translators: Privacy setting checkbox to exclude Wi-Fi passwords and 2FA from history.
        self._excl_sens_cb = s_helper.addItem(
            wx.CheckBox(
                self,
                label=_("E&xclude sensitive codes (Wi-Fi passwords, 2FA) from history"),
            )
        )
        self._excl_sens_cb.SetValue(bool(get_setting("excludeSensitiveFromHistory")))

        # Translators: Button in Settings to permanently erase history.json immediately.
        self._clear_hist_btn = s_helper.addItem(
            wx.Button(self, label=_("Clear sa&ved history now"))
        )
        self._clear_hist_btn.Bind(wx.EVT_BUTTON, self._on_clear_history)

    def _on_clear_history(self, _event: wx.CommandEvent) -> None:
        if self._storage.clear_history():
            # Translators: Announcement after clearing QR history from disk.
            announce(_("Saved QR history deleted."))
        else:
            # Translators: Announcement when no QR history file exists on disk.
            announce(_("No saved QR history file was found."))

    def onSave(self) -> None:
        ecc_idx = max(0, self._ecc_choice.GetSelection())
        set_setting("defaultEcc", self._ecc_codes[ecc_idx])
        set_setting("defaultScale", int(self._scale_spin.GetValue()))
        set_setting("defaultQuietZone", int(self._qz_spin.GetValue()))

        p_idx = max(0, self._preset_choice.GetSelection())
        if p_idx < len(self._presets):
            set_setting("defaultPreset", self._presets[p_idx].id)

        set_setting("autoVerifyGenerated", bool(self._auto_verify_cb.GetValue()))
        set_setting("progressTones", bool(self._tones_cb.GetValue()))
        set_setting("maxImageSizeMB", int(self._max_mb_spin.GetValue()))
        set_setting("clipboardSecretTimeoutSec", int(self._secret_timeout_spin.GetValue()))
        set_setting("useLayeredKeyMode", bool(self._layered_cb.GetValue()))

        new_hist = bool(self._history_cb.GetValue())
        set_setting("enableHistory", new_hist)
        set_setting("historyMaxItems", int(self._hist_max_spin.GetValue()))
        set_setting("excludeSensitiveFromHistory", bool(self._excl_sens_cb.GetValue()))

        # If user turned off history while history.json exists, offer immediate deletion
        if self._initial_history_enabled and not new_hist and self._storage.history_path.is_file():
            # Translators: Prompt asking whether to delete history.json when disabling history.
            dlg = gui.message.MessageDialog(
                self,
                _(
                    "You disabled QR history, but an existing history file is still on disk. "
                    "Do you want to delete it permanently now?"
                ),
                _("Delete existing QR history?"),
                gui.message.DialogType.WARNING,
                buttons=gui.message.DefaultButtonSet.YES_NO,
            )
            try:
                res = dlg.ShowModal()
            finally:
                dlg.Destroy()
            if res == gui.message.ReturnCode.YES:
                self._storage.clear_history()
