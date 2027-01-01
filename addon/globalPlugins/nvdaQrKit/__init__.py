# -*- coding: UTF-8 -*-
"""NVDA QR Kit — 100% offline accessible QR Code generator, customizer, reader, and verifier.

Single default global shortcut: NVDA+Control+Shift+Q (opens the Hub with direct
single-letter keys, or activates optional layered Q-key command mode). All
individual commands are also exposed unbound in the "NVDA QR Kit" category of
NVDA Input Gestures. Zero destructive neighbor shortcuts are bound.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Callable, Dict, List, Optional

import addonHandler
import globalPluginHandler
import gui
import scriptHandler
import wx
from gui import settingsDialogs

addonHandler.initTranslation()

from .config_store import get_data_dir, get_setting, init_config
from .core.decoder import decode_image, decode_pil_image
from .core.i18n import set_translator
from .core.models import DecodedQr, FavoriteEntry, QrKitError, QrSpec, ScanReport, StyleOptions
from .core.payloads import payload_kind_label
from .core.presets import get_preset, style_from_preset
from .core.renderer import generate_and_render
from .core.storage import QrKitStorage

set_translator(_)
from .nvda_bridge.clipboard_media import (
    SecretClipboardCleaner,
    capture_rect_pil,
    capture_screen_pil,
    capture_window_pil,
    copy_png_to_clipboard,
    copy_text_to_clipboard,
    read_image_from_clipboard,
)
from .nvda_bridge.speech import (
    announce,
    can_write_to_disk,
    is_secure_desktop,
    play_error_tone,
    play_layer_enter_tone,
    play_layer_exit_tone,
    play_success_tone,
    safe_log,
    safe_log_exception,
)
from .nvda_bridge.text_sources import (
    ContextSnapshot,
    capture_context_snapshot,
    choose_best_text_source,
)
from .nvda_bridge.workers import BackgroundWorkerManager
from .ui.batch_scan_dialog import BatchScanDialog
from .ui.compare_dialog import CompareQrDialog
from .ui.decode_result_dialog import DecodeResultDialog
from .ui.favorites_dialog import FavoritesDialog, HistoryDialog
from .ui.generate_dialog import GenerateQrDialog
from .ui.hub_dialog import QrKitHubDialog
from .ui.settings_panel import QrKitSettingsPanel
from .vendor_loader import cleanup_vendor, init_vendor

# Translators: Script category name shown in NVDA Input Gestures dialog.
SCRCAT_QRKIT = _("NVDA QR Kit")

LAYER_TIMEOUT_SEC = 6.0


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    """Main NVDA GlobalPlugin for NVDA QR Kit."""

    scriptCategory = SCRCAT_QRKIT

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        set_translator(_)
        self._terminated = False
        self._dialogs: Dict[str, wx.Dialog] = {}
        self._last_report: Optional[ScanReport] = None
        self._last_snapshot: ContextSnapshot = ContextSnapshot()
        self._layer_active = False
        self._layer_timer: Optional[threading.Timer] = None
        self._layer_bound_keys: List[str] = []
        self._tools_menu_item: Optional[wx.MenuItem] = None

        # 1. Load vendored libs cleanly (never crash NVDA if native decoder fails)
        try:
            vstatus = init_vendor()
            safe_log(
                "info",
                "vendor_init",
                segno_available=vstatus.segno_available,
                pillow_available=vstatus.pillow_available,
                zxing_available=vstatus.zxing_available,
                segno_version=vstatus.segno_version,
                pillow_version=vstatus.pillow_version,
            )
        except Exception as exc:
            safe_log_exception("vendor_init_error", exc)

        # 2. Register config schema & storage
        init_config()
        self._storage = QrKitStorage(get_data_dir(), allow_write=can_write_to_disk())
        self._workers = BackgroundWorkerManager(max_workers=2)
        self._secret_cleaner = SecretClipboardCleaner()

        # 3. Register Settings panel
        if QrKitSettingsPanel not in settingsDialogs.NVDASettingsDialog.categoryClasses:
            settingsDialogs.NVDASettingsDialog.categoryClasses.append(QrKitSettingsPanel)

        # 4. Register Tools menu entry
        try:
            tools_menu = gui.mainFrame.sysTrayIcon.toolsMenu
            # Translators: Menu item label inside the NVDA Tools menu.
            self._tools_menu_item = tools_menu.Append(wx.ID_ANY, _("NVDA &QR Kit..."))
            gui.mainFrame.sysTrayIcon.Bind(
                wx.EVT_MENU,
                self._on_tools_menu,
                self._tools_menu_item,
            )
        except Exception as exc:
            safe_log_exception("tools_menu_register_failed", exc)

    def terminate(self) -> None:
        self._terminated = True
        self._exit_layered_mode(silent=True)
        self._secret_cleaner.terminate()
        self._workers.shutdown()

        # Close all open dialogs cleanly
        for dlg in list(self._dialogs.values()):
            try:
                if dlg:
                    dlg.Destroy()
            except Exception:
                pass
        self._dialogs.clear()

        # Remove Settings panel
        try:
            if QrKitSettingsPanel in settingsDialogs.NVDASettingsDialog.categoryClasses:
                settingsDialogs.NVDASettingsDialog.categoryClasses.remove(QrKitSettingsPanel)
        except Exception:
            pass

        # Remove Tools menu item
        if self._tools_menu_item is not None:
            try:
                gui.mainFrame.sysTrayIcon.Unbind(wx.EVT_MENU, source=self._tools_menu_item)
                gui.mainFrame.sysTrayIcon.toolsMenu.Remove(self._tools_menu_item)
            except Exception:
                pass
            self._tools_menu_item = None

        cleanup_vendor()
        set_translator(None)
        safe_log("info", "plugin_terminated")
        super().terminate()

    # ------------------------------------------------------------------
    # Singleton dialog lifecycle helpers
    # ------------------------------------------------------------------

    def _focus_existing_dialog(self, key: str) -> bool:
        dlg = self._dialogs.get(key)
        if dlg is not None:
            try:
                if dlg.IsShown():
                    dlg.Raise()
                    dlg.SetFocus()
                    return True
            except Exception:
                self._dialogs.pop(key, None)
        return False

    def _show_dialog(self, key: str, dlg: wx.Dialog) -> None:
        self._dialogs[key] = dlg

        def _on_close(evt: wx.CloseEvent) -> None:
            self._dialogs.pop(key, None)
            try:
                gui.mainFrame.postPopup()
            except Exception:
                pass
            dlg.Destroy()

        dlg.Bind(wx.EVT_CLOSE, _on_close)
        gui.mainFrame.prePopup()
        dlg.Show()
        dlg.Raise()

    def _on_tools_menu(self, _event: wx.CommandEvent) -> None:
        snapshot = capture_context_snapshot()
        self._last_snapshot = snapshot
        wx.CallAfter(self._open_hub_dialog, snapshot)

    # ------------------------------------------------------------------
    # Optional Layered Q-Key Mode (when user enables useLayeredKeyMode
    # or assigns the unbound script_enterLayeredMode)
    # ------------------------------------------------------------------

    def _layer_script_map(self) -> Dict[str, str]:
        return {
            "kb:q": "layerOpenHub",
            "kb:g": "layerGenerate",
            "kb:l": "layerReadClipboard",
            "kb:f": "layerReadFile",
            "kb:w": "layerScanWindow",
            "kb:s": "layerScanScreen",
            "kb:o": "layerScanNavigator",
            "kb:b": "layerBatchScan",
            "kb:c": "layerCompare",
            "kb:v": "layerFavorites",
            "kb:h": "layerHistory",
            "kb:r": "layerRepeatLast",
            "kb:p": "layerSettings",
            "kb:escape": "layerCancel",
        }

    def _enter_layered_mode(self, snapshot: ContextSnapshot) -> None:
        self._last_snapshot = snapshot
        self._exit_layered_mode(silent=True)
        self._layer_active = True
        self._layer_bound_keys = []
        for gesture_id, script_name in self._layer_script_map().items():
            try:
                self.bindGesture(gesture_id, script_name)
                self._layer_bound_keys.append(gesture_id)
            except Exception:
                pass
        play_layer_enter_tone(bool(get_setting("progressTones")))
        # Translators: Spoken prompt when NVDA QR Kit layered Q-key mode activates.
        announce(
            _(
                "NVDA QR Kit command mode. Press Q for Hub, G generate, L clipboard, "
                "F file, W window, S screen, O object, B batch, C compare, V favorites, "
                "H history, R repeat, P preferences, or Escape to cancel."
            )
        )
        t = threading.Timer(LAYER_TIMEOUT_SEC, lambda: wx.CallAfter(self._on_layer_timeout))
        t.daemon = True
        self._layer_timer = t
        t.start()

    def _on_layer_timeout(self) -> None:
        if self._layer_active and not self._terminated:
            self._exit_layered_mode(silent=False)

    def _exit_layered_mode(self, *, silent: bool = False) -> None:
        if self._layer_timer is not None:
            self._layer_timer.cancel()
            self._layer_timer = None
        if not self._layer_active:
            return
        self._layer_active = False
        for gesture_id in self._layer_bound_keys:
            try:
                if hasattr(self, "removeGestureBinding"):
                    self.removeGestureBinding(gesture_id)
            except Exception:
                pass
        self._layer_bound_keys.clear()
        if not silent:
            play_layer_exit_tone(bool(get_setting("progressTones")))
            # Translators: Announcement when leaving layered Q-key mode without executing a command.
            announce(_("NVDA QR Kit command mode cancelled."))

    def _run_layer_action(self, action: Callable[[], None]) -> None:
        self._exit_layered_mode(silent=True)
        wx.CallAfter(action)

    def script_layerOpenHub(self, _gesture) -> None:
        self._run_layer_action(lambda: self._open_hub_dialog(self._last_snapshot))

    def script_layerGenerate(self, _gesture) -> None:
        self._run_layer_action(lambda: self._open_generate_dialog(self._last_snapshot))

    def script_layerReadClipboard(self, _gesture) -> None:
        self._run_layer_action(self._decode_from_clipboard)

    def script_layerReadFile(self, _gesture) -> None:
        self._run_layer_action(self._decode_from_file_picker)

    def script_layerScanWindow(self, _gesture) -> None:
        self._run_layer_action(lambda: self._scan_window(self._last_snapshot.foreground_hwnd))

    def script_layerScanScreen(self, _gesture) -> None:
        self._run_layer_action(self._scan_screen)

    def script_layerScanNavigator(self, _gesture) -> None:
        self._run_layer_action(lambda: self._scan_navigator(self._last_snapshot.navigator_rect))

    def script_layerBatchScan(self, _gesture) -> None:
        self._run_layer_action(self._open_batch_dialog)

    def script_layerCompare(self, _gesture) -> None:
        self._run_layer_action(self._open_compare_dialog)

    def script_layerFavorites(self, _gesture) -> None:
        self._run_layer_action(self._open_favorites_dialog)

    def script_layerHistory(self, _gesture) -> None:
        self._run_layer_action(self._open_history_dialog)

    def script_layerRepeatLast(self, _gesture) -> None:
        self._run_layer_action(self._repeat_last_result)

    def script_layerSettings(self, _gesture) -> None:
        self._run_layer_action(self._open_settings)

    def script_layerCancel(self, _gesture) -> None:
        self._exit_layered_mode(silent=False)

    # ------------------------------------------------------------------
    # Public NVDA Scripts (ONLY ONE default global gesture: NVDA+Control+Shift+Q)
    # ------------------------------------------------------------------

    @scriptHandler.script(
        # Translators: Input gesture description for the primary NVDA QR Kit command.
        description=_("Open the NVDA QR Kit Hub (or enter layered Q-key command mode if enabled)"),
        category=SCRCAT_QRKIT,
        gesture="kb:NVDA+control+shift+q",
    )
    def script_openHubOrLayer(self, _gesture) -> None:
        snapshot = capture_context_snapshot()
        self._last_snapshot = snapshot
        if bool(get_setting("useLayeredKeyMode")):
            self._enter_layered_mode(snapshot)
        else:
            wx.CallAfter(self._open_hub_dialog, snapshot)

    @scriptHandler.script(
        # Translators: Input gesture description for entering layered Q-key command mode directly.
        description=_("Enter NVDA QR Kit layered Q-key command mode"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_enterLayeredMode(self, _gesture) -> None:
        snapshot = capture_context_snapshot()
        self._enter_layered_mode(snapshot)

    @scriptHandler.script(
        # Translators: Input gesture description to open the QR generator dialog.
        description=_("Open Generate QR Code dialog prefilled from current context"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_openGenerateDialog(self, _gesture) -> None:
        snapshot = capture_context_snapshot()
        self._last_snapshot = snapshot
        wx.CallAfter(self._open_generate_dialog, snapshot)

    @scriptHandler.script(
        # Translators: Input gesture description for instant QR generation from selected text.
        description=_("Quickly generate QR from selected text and copy image to clipboard"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_quickGenerateFromSelection(self, _gesture) -> None:
        snap = capture_context_snapshot()
        if not snap.selected_text:
            # Translators: Announcement when no text is selected.
            announce(_("No selected text found."))
            return
        self._quick_generate_and_copy(snap.selected_text)

    @scriptHandler.script(
        # Translators: Input gesture description for instant QR generation from clipboard text.
        description=_("Quickly generate QR from clipboard text and copy image to clipboard"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_quickGenerateFromClipboard(self, _gesture) -> None:
        snap = capture_context_snapshot()
        if not snap.clipboard_text:
            # Translators: Announcement when clipboard contains no text.
            announce(_("No text found on the clipboard."))
            return
        self._quick_generate_and_copy(snap.clipboard_text)

    @scriptHandler.script(
        # Translators: Input gesture description for instant QR generation from navigator object.
        description=_("Quickly generate QR from navigator object text and copy image to clipboard"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_quickGenerateFromNavigator(self, _gesture) -> None:
        snap = capture_context_snapshot()
        if not snap.navigator_text:
            # Translators: Announcement when navigator object has no text.
            announce(_("Navigator object contains no text."))
            return
        self._quick_generate_and_copy(snap.navigator_text)

    @scriptHandler.script(
        # Translators: Input gesture description to read QR from clipboard image or copied file.
        description=_("Read QR code from clipboard image or copied image file"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_readFromClipboard(self, _gesture) -> None:
        wx.CallAfter(self._decode_from_clipboard)

    @scriptHandler.script(
        # Translators: Input gesture description to pick an image file and read QR codes.
        description=_("Read QR code from an image file"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_readFromFile(self, _gesture) -> None:
        wx.CallAfter(self._decode_from_file_picker)

    @scriptHandler.script(
        # Translators: Input gesture description to scan the active window for QR codes.
        description=_("Scan active window for QR codes"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_scanActiveWindow(self, _gesture) -> None:
        snap = capture_context_snapshot()
        wx.CallAfter(self._scan_window, snap.foreground_hwnd)

    @scriptHandler.script(
        # Translators: Input gesture description to scan the entire screen for QR codes.
        description=_("Scan entire screen for QR codes"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_scanScreen(self, _gesture) -> None:
        wx.CallAfter(self._scan_screen)

    @scriptHandler.script(
        # Translators: Input gesture description to scan the current NVDA navigator object.
        description=_("Scan current navigator object for QR codes"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_scanNavigatorObject(self, _gesture) -> None:
        snap = capture_context_snapshot()
        wx.CallAfter(self._scan_navigator, snap.navigator_rect)

    @scriptHandler.script(
        # Translators: Input gesture description to open batch folder/file QR scanning.
        description=_("Open Batch QR Scan dialog"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_openBatchScan(self, _gesture) -> None:
        wx.CallAfter(self._open_batch_dialog)

    @scriptHandler.script(
        # Translators: Input gesture description to open the Compare Two QRs dialog.
        description=_("Open Compare Two QRs dialog"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_openCompare(self, _gesture) -> None:
        wx.CallAfter(self._open_compare_dialog)

    @scriptHandler.script(
        # Translators: Input gesture description to open the Favorites dialog.
        description=_("Open NVDA QR Kit Favorites"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_openFavorites(self, _gesture) -> None:
        wx.CallAfter(self._open_favorites_dialog)

    @scriptHandler.script(
        # Translators: Input gesture description to open the opt-in History dialog.
        description=_("Open NVDA QR Kit History"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_openHistory(self, _gesture) -> None:
        wx.CallAfter(self._open_history_dialog)

    @scriptHandler.script(
        # Translators: Input gesture description to repeat the last decoded QR summary aloud.
        description=_("Repeat the last decoded QR code summary"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_repeatLastResult(self, _gesture) -> None:
        self._repeat_last_result()

    @scriptHandler.script(
        # Translators: Input gesture description to copy the last decoded QR content.
        description=_("Copy the last decoded QR code content to clipboard"),
        category=SCRCAT_QRKIT,
        gesture=None,
    )
    def script_copyLastResult(self, _gesture) -> None:
        self._copy_last_result()

    # ------------------------------------------------------------------
    # Action implementations
    # ------------------------------------------------------------------

    def _open_hub_dialog(self, snapshot: ContextSnapshot) -> None:
        if self._focus_existing_dialog("hub"):
            return
        actions: Dict[str, Callable[[], None]] = {
            "generate": lambda: self._open_generate_dialog(snapshot),
            "read_file": self._decode_from_file_picker,
            "read_clipboard": self._decode_from_clipboard,
            "scan_window": lambda: self._scan_window(snapshot.foreground_hwnd),
            "scan_screen": self._scan_screen,
            "scan_navigator": lambda: self._scan_navigator(snapshot.navigator_rect),
            "batch_scan": self._open_batch_dialog,
            "compare": self._open_compare_dialog,
            "favorites": self._open_favorites_dialog,
            "history": self._open_history_dialog,
            "repeat_last": self._repeat_last_result,
            "settings": self._open_settings,
        }
        dlg = QrKitHubDialog(
            gui.mainFrame,
            snapshot=snapshot,
            history_enabled=bool(get_setting("enableHistory")),
            has_last_result=bool(self._last_report and self._last_report.items),
            actions=actions,
            on_drop_files=self._handle_dropped_files,
        )
        self._show_dialog("hub", dlg)

    def _open_generate_dialog(
        self,
        snapshot: ContextSnapshot,
        *,
        prefill_content: Optional[str] = None,
        preset_id: Optional[str] = None,
        ecc: Optional[str] = None,
    ) -> None:
        if self._focus_existing_dialog("generate"):
            return
        if prefill_content is None:
            best_text, _src = choose_best_text_source(snapshot)
            prefill_content = best_text
        dlg = GenerateQrDialog(
            gui.mainFrame,
            snapshot=snapshot,
            storage=self._storage,
            workers=self._workers,
            initial_content=prefill_content,
            initial_preset_id=preset_id,
            initial_ecc=ecc,
            on_generated_history=lambda txt: self._record_history("generated", txt),
        )
        self._show_dialog("generate", dlg)

    def _quick_generate_and_copy(self, content: str) -> None:
        preset = get_preset(
            str(get_setting("defaultPreset")),
            self._storage.load_custom_presets(),
        )
        spec = QrSpec(
            content=content,
            ecc=str(get_setting("defaultEcc")),  # type: ignore[arg-type]
            scale=int(get_setting("defaultScale")),
            quiet_zone=int(get_setting("defaultQuietZone")),
        )
        style = style_from_preset(preset)
        verify = bool(get_setting("autoVerifyGenerated"))
        tones_on = bool(get_setting("progressTones"))

        def _task(_cancel):
            return generate_and_render(spec, style, verify=verify)

        def _on_ok(res) -> None:
            if copy_png_to_clipboard(res.png_bytes):
                self._record_history("generated", content)
                play_success_tone(tones_on)
                # Translators: Announcement after quick-generating and copying a QR image.
                announce(
                    _("QR generated and copied to clipboard. Version {ver}, {w} by {h} pixels.").format(
                        ver=res.matrix_info.version,
                        w=res.matrix_info.pixel_width,
                        h=res.matrix_info.pixel_height,
                    )
                )
            else:
                play_error_tone(tones_on)
                announce(_("QR generated, but could not copy image to clipboard."))

        def _on_err(exc: BaseException) -> None:
            play_error_tone(tones_on)
            announce(str(exc))

        self._workers.submit(_task, _on_ok, _on_err, progress_tones=tones_on)

    def _decode_from_clipboard(self) -> None:
        clip = read_image_from_clipboard()
        if clip is None:
            play_error_tone(bool(get_setting("progressTones")))
            # Translators: Announcement when clipboard holds neither a bitmap nor an image file.
            announce(
                _("The clipboard does not contain an image or an image file.")
            )
            return
        source, label = clip
        # Translators: Source label shown when decoding an image from the clipboard.
        display_label = _("clipboard") if label == "clipboard" else label
        self._run_decode_source(source, display_label)

    def _decode_from_file_picker(self) -> None:
        if is_secure_desktop():
            # Translators: Announcement when file dialogs are blocked on the Windows secure desktop.
            announce(_("File dialogs are unavailable on the secure desktop."))
            return
        # Translators: Open file dialog title to pick a QR code image.
        dlg = wx.FileDialog(
            gui.mainFrame,
            message=_("Select an image file containing a QR code"),
            wildcard="Images (*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif;*.tif;*.tiff)|*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif;*.tif;*.tiff",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        )
        gui.mainFrame.prePopup()
        try:
            if dlg.ShowModal() == wx.ID_OK:
                path = dlg.GetPath()
                self._run_decode_source(path, Path(path).name)
        finally:
            dlg.Destroy()
            gui.mainFrame.postPopup()

    def _handle_dropped_files(self, files: List[str]) -> None:
        if not files:
            return
        if len(files) == 1:
            self._run_decode_source(files[0], Path(files[0]).name)
        else:
            self._open_batch_dialog(initial_paths=files)

    def _run_decode_source(self, source: str | bytes, label: str) -> None:
        max_mb = int(get_setting("maxImageSizeMB"))
        tones_on = bool(get_setting("progressTones"))

        def _task(cancel_ev: threading.Event):
            return decode_image(source, source_label=label, max_mb=max_mb, cancel_event=cancel_ev)

        self._workers.submit(
            _task,
            self._handle_scan_report,
            lambda exc: self._handle_decode_error(exc, tones_on),
            on_slow=lambda: announce(_("Processing image...")),
            progress_tones=tones_on,
        )

    def _scan_window(self, hwnd: int) -> None:
        if is_secure_desktop():
            announce(_("Screen scanning is disabled on the secure desktop."))
            return
        tones_on = bool(get_setting("progressTones"))
        try:
            pil_img = capture_window_pil(hwnd)
        except QrKitError as exc:
            play_error_tone(tones_on)
            announce(str(exc))
            return
        self._run_decode_pil(pil_img, _("active window"))

    def _scan_screen(self) -> None:
        if is_secure_desktop():
            announce(_("Screen scanning is disabled on the secure desktop."))
            return
        tones_on = bool(get_setting("progressTones"))
        try:
            pil_img = capture_screen_pil()
        except QrKitError as exc:
            play_error_tone(tones_on)
            announce(str(exc))
            return
        self._run_decode_pil(pil_img, _("screen"))

    def _scan_navigator(self, rect: Optional[tuple[int, int, int, int]]) -> None:
        if is_secure_desktop():
            announce(_("Screen scanning is disabled on the secure desktop."))
            return
        tones_on = bool(get_setting("progressTones"))
        if rect is None:
            play_error_tone(tones_on)
            # Translators: Announcement when navigator object has no visible screen rectangle.
            announce(_("The current navigator object has no visible screen coordinates."))
            return
        try:
            pil_img = capture_rect_pil(rect)
        except QrKitError as exc:
            play_error_tone(tones_on)
            announce(str(exc))
            return
        self._run_decode_pil(pil_img, _("navigator object"))

    def _run_decode_pil(self, pil_img, label: str) -> None:
        tones_on = bool(get_setting("progressTones"))

        def _task(cancel_ev: threading.Event):
            return decode_pil_image(pil_img, source_label=label, cancel_event=cancel_ev)

        self._workers.submit(
            _task,
            self._handle_scan_report,
            lambda exc: self._handle_decode_error(exc, tones_on),
            on_slow=lambda: announce(_("Scanning captured image for QR codes...")),
            progress_tones=tones_on,
        )

    def _handle_decode_error(self, exc: BaseException, tones_on: bool) -> None:
        play_error_tone(tones_on)
        announce(str(exc))

    def _handle_scan_report(self, report: ScanReport) -> None:
        tones_on = bool(get_setting("progressTones"))
        safe_log(
            "info",
            "decode_done",
            count=len(report.items),
            width=report.image_width,
            height=report.image_height,
            elapsed_ms=report.elapsed_ms,
            pass_used=report.pass_used,
            types=[i.analysis.kind for i in report.items],
        )
        if not report.items:
            play_error_tone(tones_on)
            # Translators: Announcement when no QR code is detected in the image.
            announce(
                _(
                    "No QR code found in the {w} by {h} pixel image. "
                    "Check that the code is not cropped or heavily blurred."
                ).format(w=report.image_width, h=report.image_height)
            )
            return

        self._last_report = report
        for item in report.items:
            self._record_history("decoded", item.raw_text)

        play_success_tone(tones_on)
        if len(report.items) == 1:
            # Translators: Announcement when a single QR code is decoded.
            announce(
                _("1 QR code read: {summary} Opening details.").format(
                    summary=report.items[0].analysis.safe_summary
                )
            )
        else:
            # Translators: Announcement when multiple QR codes are decoded from one image.
            announce(
                _("{count} QR codes found in the image. Opening results list.").format(
                    count=len(report.items)
                )
            )

        self._open_decode_result_dialog(report)

    def _open_decode_result_dialog(self, report: ScanReport) -> None:
        old = self._dialogs.pop("decode_result", None)
        if old is not None:
            try:
                old.Destroy()
            except Exception:
                pass
        dlg = DecodeResultDialog(
            gui.mainFrame,
            report=report,
            on_copy_secret=self._copy_sensitive_secret,
            on_save_favorite=self._save_decoded_favorite,
            on_decode_clipboard=self._decode_from_clipboard,
            on_drop_files=self._handle_dropped_files,
        )
        self._show_dialog("decode_result", dlg)

    def _copy_sensitive_secret(self, secret: str) -> None:
        if not copy_text_to_clipboard(secret):
            announce(_("Could not copy secret to clipboard."))
            return
        timeout = int(get_setting("clipboardSecretTimeoutSec"))
        if timeout > 0:
            self._secret_cleaner.schedule_clear(
                secret,
                timeout,
                # Translators: Spoken announcement when timed clipboard clear erases a sensitive secret.
                on_cleared_message=_("Sensitive QR secret cleared from clipboard."),
            )
            # Translators: Announcement when sensitive secret is copied with timed auto-clear.
            announce(
                _("Secret copied to clipboard. It will be cleared automatically in {sec} seconds.").format(
                    sec=timeout
                )
            )
        else:
            # Translators: Announcement when sensitive secret is copied without auto-clear.
            announce(_("Secret copied to clipboard."))

    def _save_decoded_favorite(self, item: DecodedQr) -> None:
        if not can_write_to_disk():
            return
        dlg = wx.TextEntryDialog(
            gui.mainFrame,
            _("Enter a name for this favorite QR:"),
            _("Save to favorites"),
            value=payload_kind_label(item.analysis.kind, translate=_),
        )
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            name = dlg.GetValue().strip()
        finally:
            dlg.Destroy()
        if name:
            self._storage.add_favorite(name=name, content=item.raw_text)
            announce(_("Saved '{name}' to favorites.").format(name=name))

    def _record_history(self, action: str, content: str) -> None:
        self._storage.record_history(
            action=action,
            content=content,
            enable_history=bool(get_setting("enableHistory")),
            exclude_sensitive=bool(get_setting("excludeSensitiveFromHistory")),
            max_items=int(get_setting("historyMaxItems")),
        )

    def _open_batch_dialog(self, initial_paths: Optional[List[str]] = None) -> None:
        if self._focus_existing_dialog("batch"):
            return
        dlg = BatchScanDialog(
            gui.mainFrame,
            workers=self._workers,
            on_inspect_report=self._open_decode_result_dialog,
            initial_paths=initial_paths,
        )
        self._show_dialog("batch", dlg)

    def _open_compare_dialog(self) -> None:
        if self._focus_existing_dialog("compare"):
            return
        dlg = CompareQrDialog(
            gui.mainFrame,
            storage=self._storage,
            workers=self._workers,
        )
        self._show_dialog("compare", dlg)

    def _open_favorites_dialog(self) -> None:
        if self._focus_existing_dialog("favorites"):
            return

        def _regen(entry: FavoriteEntry) -> None:
            self._open_generate_dialog(
                self._last_snapshot,
                prefill_content=entry.content,
                preset_id=entry.preset_id,
                ecc=entry.ecc,
            )

        dlg = FavoritesDialog(gui.mainFrame, storage=self._storage, on_regenerate=_regen)
        self._show_dialog("favorites", dlg)

    def _open_history_dialog(self) -> None:
        if not bool(get_setting("enableHistory")):
            # Translators: Announcement when opening history while it is turned off in Settings.
            announce(
                _(
                    "QR history is disabled by default for privacy. "
                    "You can enable it in NVDA Settings under NVDA QR Kit."
                )
            )
            return
        if self._focus_existing_dialog("history"):
            return
        dlg = HistoryDialog(
            gui.mainFrame,
            storage=self._storage,
            on_open_content=lambda txt: self._open_generate_dialog(
                self._last_snapshot, prefill_content=txt
            ),
        )
        self._show_dialog("history", dlg)

    def _open_settings(self) -> None:
        try:
            gui.mainFrame.popupSettingsDialog(
                settingsDialogs.NVDASettingsDialog,
                QrKitSettingsPanel,
            )
        except Exception as exc:
            safe_log_exception("open_settings_failed", exc)

    def _repeat_last_result(self) -> None:
        if not self._last_report or not self._last_report.items:
            # Translators: Announcement when user asks to repeat last result but none exists yet.
            announce(_("No QR code has been read in this session yet."))
            return
        if len(self._last_report.items) == 1:
            announce(self._last_report.items[0].analysis.safe_summary)
        else:
            summaries = "; ".join(
                f"#{i.index} ({i.position_label}): {i.analysis.safe_summary}"
                for i in self._last_report.items
            )
            announce(
                _("{count} QR codes: {details}").format(
                    count=len(self._last_report.items), details=summaries
                )
            )

    def _copy_last_result(self) -> None:
        if not self._last_report or not self._last_report.items:
            announce(_("No QR code has been read in this session yet."))
            return
        item = self._last_report.items[0]
        if item.analysis.is_sensitive:
            self._copy_sensitive_secret(item.raw_text)
        elif copy_text_to_clipboard(item.raw_text):
            announce(_("Last decoded QR content copied to clipboard."))
