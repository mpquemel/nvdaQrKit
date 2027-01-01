# -*- coding: UTF-8 -*-
"""Accessible QR Code generator, structured payload wizard, and customizer dialog."""

from __future__ import annotations

import io
import uuid
from pathlib import Path
from typing import Callable, Dict, List, Optional

import gui
import wx
from gui import guiHelper

from ..config_store import get_setting
from ..core.contrast import contrast_rating_label, evaluate_contrast
from ..core.generator import estimate_byte_capacity
from ..core.models import (

    EccLevel,
    EyeShape,
    GenerationResult,
    ModuleShape,
    QrKitError,
    QrPreset,
    QrSpec,
    StyleOptions,
)
from ..core.payloads import (
    build_email_payload,
    build_event_payload,
    build_geo_payload,
    build_phone_payload,
    build_pix_payload,
    build_sms_payload,
    build_vcard_payload,
    build_wifi_payload,
)
from ..core.presets import list_all_presets, style_from_preset
from ..core.renderer import format_generation_summary, generate_and_render
from ..core.storage import QrKitStorage
from ..nvda_bridge.clipboard_media import copy_png_to_clipboard, copy_text_to_clipboard
from ..nvda_bridge.speech import (
    announce,
    can_write_to_disk,
    is_secure_desktop,
    open_addon_help,
    play_error_tone,
    play_success_tone,
    safe_log,
)
from ..nvda_bridge.text_sources import ContextSnapshot
from ..nvda_bridge.workers import BackgroundWorkerManager

import addonHandler

addonHandler.initTranslation()


class _NonFocusableBitmap(wx.StaticBitmap):
    """Visual QR preview excluded from keyboard focus for clean screen-reader Tab order."""

    def AcceptsFocus(self) -> bool:
        return False

    def AcceptsFocusFromKeyboard(self) -> bool:
        return False


class GenerateQrDialog(wx.Dialog):
    """Full-featured accessible QR generation and visual customization dialog."""

    def __init__(
        self,
        parent: Optional[wx.Window],
        *,
        snapshot: ContextSnapshot,
        storage: QrKitStorage,
        workers: BackgroundWorkerManager,
        initial_content: str = "",
        initial_preset_id: Optional[str] = None,
        initial_ecc: Optional[str] = None,
        on_generated_history: Optional[Callable[[str], None]] = None,
    ) -> None:
        super().__init__(
            parent,
            # Translators: Title of the QR Code generator and customizer dialog.
            title=_("NVDA QR Kit — Generate QR Code"),
            style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
        )
        self._snapshot = snapshot
        self._storage = storage
        self._workers = workers
        self._on_generated_history = on_generated_history
        self._result: Optional[GenerationResult] = None
        self._presets: List[QrPreset] = list_all_presets(self._storage.load_custom_presets())
        self._advanced_visible = False
        self._wizard_controls: Dict[str, wx.Window] = {}

        outer = wx.BoxSizer(wx.VERTICAL)
        s_helper = guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        # 1. Content type selector (MVP + v1 structured wizards)
        self._mode_ids = [
            "text",
            "url",
            "wifi",
            "pix",
            "vcard",
            "geo",
            "email",
            "phone",
            "sms",
            "event",
        ]
        mode_labels = [
            # Translators: QR content wizard mode for free text.
            _("Free text"),
            # Translators: QR content wizard mode for a web link (URL).
            _("Web link (URL)"),
            # Translators: QR content wizard mode for Wi-Fi network credentials.
            _("Wi-Fi network"),
            # Translators: QR content wizard mode for Brazilian static Pix BR Code.
            _("Pix static (BR Code)"),
            # Translators: QR content wizard mode for a vCard 3.0 contact.
            _("Contact (vCard 3.0)"),
            # Translators: QR content wizard mode for geographic coordinates.
            _("Location (Geo)"),
            # Translators: QR content wizard mode for an email address.
            _("Email (mailto)"),
            # Translators: QR content wizard mode for a telephone number.
            _("Phone number (tel)"),
            # Translators: QR content wizard mode for an SMS message.
            _("SMS message"),
            # Translators: QR content wizard mode for a calendar event.
            _("Calendar event (iCalendar)"),
        ]
        # Translators: Label for choosing the QR content type or wizard.
        self._mode_choice = s_helper.addLabeledControl(
            _("Content &type:"),
            wx.Choice,
            choices=mode_labels,
        )
        self._mode_choice.SetSelection(0)
        self._mode_choice.Bind(wx.EVT_CHOICE, self._on_mode_changed)

        # Dynamic wizard container (hidden when Free text / URL)
        self._wizard_panel = wx.Panel(self)
        self._wizard_sizer = wx.BoxSizer(wx.VERTICAL)
        self._wizard_panel.SetSizer(self._wizard_sizer)
        self._wizard_panel.Hide()
        s_helper.addItem(self._wizard_panel, flag=wx.EXPAND)

        # 2. Quick fill source row
        fill_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Button to fill QR content from currently selected text.
        self._fill_sel_btn = wx.Button(self, label=_("Fill from se&lection"))
        self._fill_sel_btn.Enable(bool(snapshot.selected_text))
        self._fill_sel_btn.Bind(wx.EVT_BUTTON, lambda _e: self._fill_content(snapshot.selected_text, _("Selection")))
        # Translators: Button to fill QR content from clipboard text.
        self._fill_clip_btn = wx.Button(self, label=_("Fill from clipb&oard"))
        self._fill_clip_btn.Enable(bool(snapshot.clipboard_text))
        self._fill_clip_btn.Bind(wx.EVT_BUTTON, lambda _e: self._fill_content(snapshot.clipboard_text, _("Clipboard")))
        # Translators: Button to fill QR content from NVDA navigator object.
        self._fill_nav_btn = wx.Button(self, label=_("Fill from &navigator object"))
        self._fill_nav_btn.Enable(bool(snapshot.navigator_text))
        self._fill_nav_btn.Bind(wx.EVT_BUTTON, lambda _e: self._fill_content(snapshot.navigator_text, _("Navigator object")))
        fill_row.Add(self._fill_sel_btn, flag=wx.RIGHT, border=6)
        fill_row.Add(self._fill_clip_btn, flag=wx.RIGHT, border=6)
        fill_row.Add(self._fill_nav_btn)
        s_helper.addItem(fill_row)

        # 3. Multiline content input + live capacity status
        # Translators: Label for the text content to encode into the QR code.
        self._content_ctrl = s_helper.addLabeledControl(
            _("&Content:"),
            wx.TextCtrl,
            style=wx.TE_MULTILINE,
            size=(600, 88),
        )
        if initial_content:
            self._content_ctrl.SetValue(initial_content)
        self._content_ctrl.Bind(wx.EVT_TEXT, self._on_content_changed)

        self._capacity_lbl = wx.StaticText(self, label="")
        s_helper.addItem(self._capacity_lbl)

        # 4. Appearance preset row
        preset_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Label for selecting a QR visual appearance preset.
        preset_lbl = wx.StaticText(self, label=_("Appearance &preset:"))
        self._preset_choice = wx.Choice(self, choices=[p.name for p in self._presets])
        self._preset_choice.SetName(_("Appearance preset"))
        target_preset = initial_preset_id or str(get_setting("defaultPreset"))
        preset_ids = [p.id for p in self._presets]
        self._preset_choice.SetSelection(
            preset_ids.index(target_preset) if target_preset in preset_ids else 0
        )
        self._preset_choice.Bind(wx.EVT_CHOICE, self._on_preset_changed)
        # Translators: Button to save current styling options as a reusable custom preset.
        self._save_preset_btn = wx.Button(self, label=_("Save c&ustom preset..."))
        self._save_preset_btn.Bind(wx.EVT_BUTTON, self._on_save_custom_preset)
        preset_row.Add(preset_lbl, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=6)
        preset_row.Add(self._preset_choice, proportion=1, flag=wx.RIGHT, border=6)
        preset_row.Add(self._save_preset_btn)
        s_helper.addItem(preset_row, flag=wx.EXPAND)

        # 5. Collapsible advanced options toggle (keeps Tab order short by default!)
        # Translators: Button to show or hide advanced error correction, color, shape, and logo options.
        self._adv_toggle_btn = wx.Button(
            self, label=_("&Advanced appearance and error options...")
        )
        self._adv_toggle_btn.Bind(wx.EVT_BUTTON, self._on_toggle_advanced)
        s_helper.addItem(self._adv_toggle_btn)

        self._adv_panel = self._build_advanced_panel(initial_ecc)
        self._adv_panel.Hide()
        s_helper.addItem(self._adv_panel, flag=wx.EXPAND)

        # Apply initial preset defaults to advanced controls
        self._apply_selected_preset(announce_change=False)
        if initial_ecc and initial_ecc.upper() in self._ecc_codes:
            self._ecc_choice.SetSelection(self._ecc_codes.index(initial_ecc.upper()))

        # 6. Primary action button (Default on Enter)
        # Translators: Default button to generate and locally verify the QR code.
        self._generate_btn = wx.Button(self, label=_("&Generate QR"))
        self._generate_btn.SetDefault()
        self._generate_btn.Bind(wx.EVT_BUTTON, self._on_generate)
        s_helper.addItem(self._generate_btn)

        # 7. Accessible summary + non-focusable low-vision preview side by side
        result_row = wx.BoxSizer(wx.HORIZONTAL)
        summary_col = wx.BoxSizer(wx.VERTICAL)
        # Translators: Label for the read-only objective description of the generated QR image.
        summary_col.Add(wx.StaticText(self, label=_("Generated image su&mmary:")))
        self._summary_ctrl = wx.TextCtrl(
            self,
            style=wx.TE_MULTILINE | wx.TE_READONLY,
            size=(450, 140),
        )
        self._summary_ctrl.SetName(_("Generated image summary"))
        summary_col.Add(self._summary_ctrl, proportion=1, flag=wx.EXPAND | wx.TOP, border=4)
        result_row.Add(summary_col, proportion=1, flag=wx.EXPAND | wx.RIGHT, border=10)

        self._preview_bmp = _NonFocusableBitmap(self, size=(140, 140))
        result_row.Add(self._preview_bmp, flag=wx.ALIGN_CENTER_VERTICAL)
        s_helper.addItem(result_row, flag=wx.EXPAND)

        # 8. Output buttons (disabled until QR is generated)
        out_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Button to copy the generated QR PNG bitmap to the clipboard.
        self._copy_img_btn = wx.Button(self, label=_("Copy &image"))
        self._copy_img_btn.Bind(wx.EVT_BUTTON, self._on_copy_image)
        # Translators: Button to save the generated QR as a PNG file.
        self._save_png_btn = wx.Button(self, label=_("Save PNG &file..."))
        self._save_png_btn.Bind(wx.EVT_BUTTON, self._on_save_png)
        # Translators: Button to save the generated QR as a vector SVG file.
        self._save_svg_btn = wx.Button(self, label=_("Save &SVG..."))
        self._save_svg_btn.Bind(wx.EVT_BUTTON, self._on_save_svg)
        # Translators: Button to export the QR matrix as Unicode text or Unicode Braille.
        self._export_txt_btn = wx.Button(self, label=_("Export text / &Braille..."))
        self._export_txt_btn.Bind(wx.EVT_BUTTON, self._on_export_text_braille)
        # Translators: Button to add the generated QR to favorites.
        self._add_fav_btn = wx.Button(self, label=_("Add to fa&vorites..."))
        self._add_fav_btn.Bind(wx.EVT_BUTTON, self._on_add_favorite)
        # Translators: Button to close the dialog.
        self._close_btn = wx.Button(self, id=wx.ID_CANCEL, label=_("Clos&e"))
        self._close_btn.Bind(wx.EVT_BUTTON, lambda _e: self.Close())

        for b in (
            self._copy_img_btn,
            self._save_png_btn,
            self._save_svg_btn,
            self._export_txt_btn,
            self._add_fav_btn,
        ):
            b.Enable(False)
            out_row.Add(b, flag=wx.RIGHT, border=6)
        out_row.Add(self._close_btn)
        s_helper.addItem(out_row)

        self.SetEscapeId(wx.ID_CANCEL)
        outer.Add(
            s_helper.sizer,
            border=guiHelper.BORDER_FOR_DIALOGS,
            flag=wx.ALL | wx.EXPAND,
            proportion=1,
        )
        self.SetSizerAndFit(outer)
        self.CentreOnScreen()

        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self._update_capacity_label()
        self._content_ctrl.SetFocus()

    def _build_advanced_panel(self, initial_ecc: Optional[str]) -> wx.Panel:
        panel = wx.Panel(self)
        sh = guiHelper.BoxSizerHelper(panel, orientation=wx.VERTICAL)

        self._ecc_codes: List[EccLevel] = ["L", "M", "Q", "H"]
        # Translators: Label for error correction level selector in advanced QR options.
        self._ecc_choice = sh.addLabeledControl(
            _("Error correction level:"),
            wx.Choice,
            choices=["L (7%)", "M (15%)", "Q (25%)", "H (30%)"],
        )
        default_ecc = (initial_ecc or str(get_setting("defaultEcc"))).upper()
        self._ecc_choice.SetSelection(
            self._ecc_codes.index(default_ecc) if default_ecc in self._ecc_codes else 1  # type: ignore[arg-type]
        )
        self._ecc_choice.Bind(wx.EVT_CHOICE, lambda _e: self._update_capacity_label())

        # Translators: Label for pixels per module scale spinner.
        self._scale_spin = sh.addLabeledControl(
            _("Scale (pixels per module):"),
            wx.SpinCtrl,
            min=2,
            max=40,
            initial=int(get_setting("defaultScale")),
        )
        # Translators: Label for quiet zone border width spinner.
        self._qz_spin = sh.addLabeledControl(
            _("Quiet zone (modules, recommended 4+):"),
            wx.SpinCtrl,
            min=0,
            max=16,
            initial=int(get_setting("defaultQuietZone")),
        )

        # Translators: Label for fixed QR version choice (Auto or 1 to 40).
        self._version_choice = sh.addLabeledControl(
            _("QR version:"),
            wx.Choice,
            choices=[_("Auto")] + [str(v) for v in range(1, 41)],
        )
        self._version_choice.SetSelection(0)

        # Translators: Checkbox to include explicit UTF-8 ECI marker for international text.
        self._eci_cb = sh.addItem(
            wx.CheckBox(panel, label=_("Use explicit UTF-8 ECI encoding for international text"))
        )
        self._eci_cb.SetValue(True)

        # Colors + live WCAG contrast label
        color_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Label for module foreground color in hex format.
        color_row.Add(wx.StaticText(panel, label=_("Module color (hex):")), flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=4)
        self._dark_ctrl = wx.TextCtrl(panel, value="#000000", size=(90, -1))
        self._dark_ctrl.SetName(_("Module color (hex)"))
        self._dark_ctrl.Bind(wx.EVT_TEXT, self._update_contrast_label)
        color_row.Add(self._dark_ctrl, flag=wx.RIGHT, border=12)
        # Translators: Label for background color in hex format.
        color_row.Add(wx.StaticText(panel, label=_("Background color (hex):")), flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=4)
        self._light_ctrl = wx.TextCtrl(panel, value="#FFFFFF", size=(90, -1))
        self._light_ctrl.SetName(_("Background color (hex)"))
        self._light_ctrl.Bind(wx.EVT_TEXT, self._update_contrast_label)
        color_row.Add(self._light_ctrl)
        sh.addItem(color_row)

        self._contrast_lbl = wx.StaticText(panel, label="")
        sh.addItem(self._contrast_lbl)

        # Shapes
        self._module_shapes: List[ModuleShape] = ["square", "rounded", "dots", "diamond"]
        # Translators: Label for QR data module shape choice.
        self._module_shape_choice = sh.addLabeledControl(
            _("Module shape:"),
            wx.Choice,
            choices=[
                # Translators: Square QR module shape.
                _("Square (standard)"),
                # Translators: Rounded QR module shape.
                _("Rounded"),
                # Translators: Circular dot QR module shape.
                _("Dots / Circles"),
                # Translators: Diamond QR module shape.
                _("Diamonds"),
            ],
        )
        self._module_shape_choice.SetSelection(0)

        self._eye_shapes: List[EyeShape] = ["square", "rounded", "circle"]
        # Translators: Label for QR finder eye shape choice.
        self._eye_shape_choice = sh.addLabeledControl(
            _("Corner eye style:"),
            wx.Choice,
            choices=[
                # Translators: Square corner finder eye style.
                _("Square"),
                # Translators: Rounded corner finder eye style.
                _("Rounded"),
                # Translators: Circular corner finder eye style.
                _("Circular"),
            ],
        )
        self._eye_shape_choice.SetSelection(0)

        # Central Logo controls (raster only, max 22%)
        logo_row = wx.BoxSizer(wx.HORIZONTAL)
        # Translators: Label for optional central raster logo file path.
        logo_row.Add(wx.StaticText(panel, label=_("Central logo (PNG/JPG/BMP/WebP):")), flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=4)
        self._logo_ctrl = wx.TextCtrl(panel, value="", size=(240, -1))
        self._logo_ctrl.SetName(_("Central logo file path"))
        # Translators: Button to browse for a raster logo image.
        browse_btn = wx.Button(panel, label=_("Browse..."))
        browse_btn.Bind(wx.EVT_BUTTON, self._on_browse_logo)
        # Translators: Button to clear the selected central logo.
        clear_btn = wx.Button(panel, label=_("Clear"))
        clear_btn.Bind(wx.EVT_BUTTON, lambda _e: self._logo_ctrl.SetValue(""))
        logo_row.Add(self._logo_ctrl, proportion=1, flag=wx.RIGHT, border=4)
        logo_row.Add(browse_btn, flag=wx.RIGHT, border=4)
        logo_row.Add(clear_btn)
        sh.addItem(logo_row, flag=wx.EXPAND)

        # Translators: Label for central logo coverage percentage (safe cap 22%).
        self._logo_pct_spin = sh.addLabeledControl(
            _("Logo coverage percentage (8 to 22%, ECC H enforced):"),
            wx.SpinCtrl,
            min=8,
            max=22,
            initial=16,
        )

        panel.SetSizer(sh.sizer)
        self._update_contrast_label()
        return panel

    # ------------------------------------------------------------------
    # Structured payload wizards
    # ------------------------------------------------------------------

    def _on_mode_changed(self, _event: wx.CommandEvent) -> None:
        idx = max(0, self._mode_choice.GetSelection())
        mode = self._mode_ids[idx]
        self._rebuild_wizard_panel(mode)
        # Changing the content type must not silently keep a payload built for
        # the previous type: clear the Content box when leaving a structured mode
        # or switching to another structured type.
        if mode not in ("text", "url"):
            self._content_ctrl.SetValue("")
            self._update_capacity_label()
        # Translators: Announcement when switching the QR content wizard mode.
        announce(_("Content type set to {mode}.").format(mode=self._mode_choice.GetStringSelection()))

    def _rebuild_wizard_panel(self, mode: str) -> None:
        self._wizard_sizer.Clear(delete_windows=True)
        self._wizard_controls.clear()

        if mode in ("text", "url"):
            self._wizard_panel.Hide()
            self.Layout()
            self.Fit()
            return

        sh = guiHelper.BoxSizerHelper(self._wizard_panel, orientation=wx.VERTICAL)

        def _add_text(key: str, label: str, style: int = 0, default: str = "") -> wx.TextCtrl:
            ctrl = sh.addLabeledControl(label, wx.TextCtrl, style=style)
            if default:
                ctrl.SetValue(default)
            self._wizard_controls[key] = ctrl
            return ctrl

        if mode == "wifi":
            # Translators: Wi-Fi wizard SSID label.
            _add_text("ssid", _("Wi-Fi network name (SSID):"))
            # Translators: Wi-Fi wizard security choice label.
            sec = sh.addLabeledControl(
                _("Security:"),
                wx.Choice,
                choices=["WPA/WPA2/WPA3", "WEP", _("Open (no password)")],
            )
            sec.SetSelection(0)
            self._wizard_controls["security"] = sec
            # Translators: Wi-Fi wizard password field label.
            _add_text("password", _("Password:"), style=wx.TE_PASSWORD)
            # Translators: Wi-Fi wizard hidden network checkbox.
            hid = sh.addItem(wx.CheckBox(self._wizard_panel, label=_("Hidden network")))
            self._wizard_controls["hidden"] = hid
        elif mode == "pix":
            # Translators: Pix wizard key input label.
            _add_text("pix_key", _("Pix key (CPF, CNPJ, email, +55 phone, or UUID):"))
            # Translators: Pix wizard merchant/recipient name label.
            _add_text("merchant_name", _("Recipient name (max 25 ASCII chars):"))
            # Translators: Pix wizard city label.
            _add_text("merchant_city", _("City (max 15 ASCII chars):"))
            # Translators: Pix wizard optional fixed amount label.
            _add_text("amount", _("Amount in BRL (optional, e.g. 24.50):"))
            # Translators: Pix wizard optional transaction ID label.
            _add_text("txid", _("Transaction ID / TxID (optional, default ***):"), default="***")
            # Translators: Pix wizard optional description label.
            _add_text("description", _("Description (optional):"))
        elif mode == "vcard":
            # Translators: vCard wizard full name label.
            _add_text("full_name", _("Full name:"))
            # Translators: vCard wizard phone label.
            _add_text("phone", _("Phone number:"))
            # Translators: vCard wizard email label.
            _add_text("email", _("Email address:"))
            # Translators: vCard wizard organization label.
            _add_text("organization", _("Company / Organization:"))
            # Translators: vCard wizard website label.
            _add_text("website", _("Website URL:"))
            # Translators: vCard wizard note label.
            _add_text("note", _("Note:"))
        elif mode == "geo":
            # Translators: Geo wizard latitude label.
            _add_text("latitude", _("Latitude (e.g. -22.9068):"))
            # Translators: Geo wizard longitude label.
            _add_text("longitude", _("Longitude (e.g. -43.1729):"))
            # Translators: Geo wizard optional place label.
            _add_text("label", _("Place label (optional):"))
        elif mode == "email":
            # Translators: Email wizard recipient address label.
            _add_text("address", _("Recipient email address:"))
            # Translators: Email wizard subject label.
            _add_text("subject", _("Subject (optional):"))
            # Translators: Email wizard body label.
            _add_text("body", _("Message body (optional):"))
        elif mode == "phone":
            # Translators: Phone wizard number label.
            _add_text("number", _("Telephone number (e.g. +5521999999999):"))
        elif mode == "sms":
            # Translators: SMS wizard number label.
            _add_text("number", _("Phone number:"))
            # Translators: SMS wizard message text label.
            _add_text("message", _("SMS message text:"))
        elif mode == "event":
            # Translators: Calendar event wizard title label.
            _add_text("summary", _("Event title:"))
            # Translators: Calendar event wizard start timestamp label.
            _add_text("start_dt", _("Start date/time (YYYYMMDD or YYYYMMDDTHHMMSS):"))
            # Translators: Calendar event wizard end timestamp label.
            _add_text("end_dt", _("End date/time (optional):"))
            # Translators: Calendar event wizard location label.
            _add_text("location", _("Location (optional):"))
            # Translators: Calendar event wizard description label.
            _add_text("description", _("Description (optional):"))

        # Translators: Button to build the structured QR payload string from wizard fields.
        apply_btn = wx.Button(self._wizard_panel, label=_("Build content from &wizard fields"))
        apply_btn.Bind(wx.EVT_BUTTON, self._on_apply_wizard)
        sh.addItem(apply_btn)

        self._wizard_sizer.Add(sh.sizer, proportion=1, flag=wx.EXPAND)
        self._wizard_panel.Show()
        self.Layout()
        self.Fit()

    def _build_from_wizard(self) -> Optional[str]:
        mode = self._mode_ids[max(0, self._mode_choice.GetSelection())]
        if mode in ("text", "url"):
            return None

        def _val(key: str) -> str:
            ctrl = self._wizard_controls.get(key)
            if ctrl is None:
                return ""
            if isinstance(ctrl, wx.Choice):
                return ctrl.GetStringSelection()
            return str(ctrl.GetValue())

        if mode == "wifi":
            sec_idx = self._wizard_controls["security"].GetSelection()  # type: ignore[attr-defined]
            sec_val = ("WPA", "WEP", "nopass")[max(0, sec_idx)]
            hidden = bool(self._wizard_controls["hidden"].GetValue())  # type: ignore[attr-defined]
            return build_wifi_payload(
                ssid=_val("ssid"),
                security=sec_val,
                password=_val("password"),
                hidden=hidden,
            )
        if mode == "pix":
            return build_pix_payload(
                pix_key=_val("pix_key"),
                merchant_name=_val("merchant_name"),
                merchant_city=_val("merchant_city"),
                amount=_val("amount") or None,
                txid=_val("txid") or "***",
                description=_val("description"),
            )
        if mode == "vcard":
            return build_vcard_payload(
                full_name=_val("full_name"),
                phone=_val("phone"),
                email=_val("email"),
                organization=_val("organization"),
                website=_val("website"),
                note=_val("note"),
            )
        if mode == "geo":
            return build_geo_payload(
                latitude=_val("latitude"),
                longitude=_val("longitude"),
                label=_val("label"),
            )
        if mode == "email":
            return build_email_payload(
                address=_val("address"),
                subject=_val("subject"),
                body=_val("body"),
            )
        if mode == "phone":
            return build_phone_payload(number=_val("number"))
        if mode == "sms":
            return build_sms_payload(number=_val("number"), message=_val("message"))
        if mode == "event":
            return build_event_payload(
                summary=_val("summary"),
                start_dt=_val("start_dt"),
                end_dt=_val("end_dt"),
                location=_val("location"),
                description=_val("description"),
            )
        return None

    def _on_apply_wizard(self, _event: wx.CommandEvent) -> None:
        try:
            built = self._build_from_wizard()
        except QrKitError as exc:
            play_error_tone(bool(get_setting("progressTones")))
            announce(str(exc))
            return
        if built:
            self._content_ctrl.SetValue(built)
            # Translators: Announcement after structured wizard fields populate the QR content field.
            announce(_("Structured QR content built and verified."))

    # ------------------------------------------------------------------
    # Presets, Advanced options, Live indicators
    # ------------------------------------------------------------------

    def _fill_content(self, text: str, source_name: str) -> None:
        self._content_ctrl.SetValue(text)
        self._content_ctrl.SetFocus()
        # Translators: Announcement when content is filled from selection, clipboard, or navigator object.
        announce(_("Filled content from {source} ({count} characters).").format(source=source_name, count=len(text)))

    def _on_content_changed(self, _event: wx.CommandEvent) -> None:
        self._update_capacity_label()

    def _current_ecc(self) -> EccLevel:
        idx = max(0, self._ecc_choice.GetSelection())
        return self._ecc_codes[idx]

    def _update_capacity_label(self) -> None:
        ecc = self._current_ecc()
        used, limit = estimate_byte_capacity(self._content_ctrl.GetValue(), ecc)
        # Translators: Live byte counter below the QR content box.
        self._capacity_lbl.SetLabel(
            _("{used} of {limit} bytes available at error correction level {ecc}").format(
                used=used, limit=limit, ecc=ecc
            )
        )

    def _update_contrast_label(self, _event: Optional[wx.CommandEvent] = None) -> None:
        try:
            rep = evaluate_contrast(self._dark_ctrl.GetValue(), self._light_ctrl.GetValue())
            # Translators: Live WCAG contrast readout in advanced options.
            msg = _("Contrast ratio: {ratio:.2f}:1 ({rating})").format(
                ratio=rep.ratio,
                rating=contrast_rating_label(rep.rating, translate=_),
            )
            if rep.is_inverted:
                # Translators: Suffix added when QR module/background colors are inverted.
                msg += " — " + _("inverted polarity")
            self._contrast_lbl.SetLabel(msg)
        except QrKitError:
            # Translators: Message shown when hex color input is invalid.
            self._contrast_lbl.SetLabel(_("Enter valid hex colors such as #000000 and #FFFFFF."))

    def _on_preset_changed(self, _event: wx.CommandEvent) -> None:
        self._apply_selected_preset(announce_change=True)

    def _apply_selected_preset(self, announce_change: bool = True) -> None:
        idx = max(0, self._preset_choice.GetSelection())
        if idx >= len(self._presets):
            return
        p = self._presets[idx]
        if p.ecc in self._ecc_codes:
            self._ecc_choice.SetSelection(self._ecc_codes.index(p.ecc))
        self._scale_spin.SetValue(p.scale)
        self._qz_spin.SetValue(p.quiet_zone)
        self._dark_ctrl.SetValue(p.dark_color)
        self._light_ctrl.SetValue(p.light_color)
        if p.module_shape in self._module_shapes:
            self._module_shape_choice.SetSelection(self._module_shapes.index(p.module_shape))
        if p.eye_shape in self._eye_shapes:
            self._eye_shape_choice.SetSelection(self._eye_shapes.index(p.eye_shape))
        self._update_contrast_label()
        self._update_capacity_label()
        if announce_change:
            # Translators: Announcement when a visual preset is applied.
            announce(_("Preset applied: {name}. {desc}").format(name=p.name, desc=p.description))

    def _on_toggle_advanced(self, _event: wx.CommandEvent) -> None:
        self._advanced_visible = not self._advanced_visible
        self._adv_panel.Show(self._advanced_visible)
        self.Layout()
        self.Fit()
        if self._advanced_visible:
            # Translators: Announcement when advanced options panel is expanded.
            announce(_("Advanced options shown."))
            self._ecc_choice.SetFocus()
        else:
            # Translators: Announcement when advanced options panel is collapsed.
            announce(_("Advanced options hidden."))

    def _on_browse_logo(self, _event: wx.CommandEvent) -> None:
        if is_secure_desktop():
            return
        # Translators: File dialog title for selecting a raster central logo image.
        dlg = wx.FileDialog(
            self,
            message=_("Select central logo image (PNG, JPEG, BMP, or WebP)"),
            wildcard="Raster images (*.png;*.jpg;*.jpeg;*.bmp;*.webp)|*.png;*.jpg;*.jpeg;*.bmp;*.webp",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                self._logo_ctrl.SetValue(dlg.GetPath())
        finally:
            dlg.Destroy()

    def _on_save_custom_preset(self, _event: wx.CommandEvent) -> None:
        if not can_write_to_disk():
            return
        # Translators: Prompt asking for a name for a new custom QR visual preset.
        dlg = wx.TextEntryDialog(self, _("Enter a name for this custom preset:"), _("Save custom preset"))
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            name = dlg.GetValue().strip()
        finally:
            dlg.Destroy()
        if not name:
            return
        preset = QrPreset(
            id=f"custom_{uuid.uuid4().hex[:8]}",
            name=name,
            description=f"ECC {self._current_ecc()}, scale {self._scale_spin.GetValue()}",
            ecc=self._current_ecc(),
            scale=int(self._scale_spin.GetValue()),
            quiet_zone=int(self._qz_spin.GetValue()),
            dark_color=self._dark_ctrl.GetValue().strip() or "#000000",
            light_color=self._light_ctrl.GetValue().strip() or "#FFFFFF",
            module_shape=self._module_shapes[max(0, self._module_shape_choice.GetSelection())],
            eye_shape=self._eye_shapes[max(0, self._eye_shape_choice.GetSelection())],
            builtin=False,
        )
        self._storage.save_custom_preset(preset)
        self._presets = list_all_presets(self._storage.load_custom_presets())
        self._preset_choice.SetItems([p.name for p in self._presets])
        self._preset_choice.SetSelection(len(self._presets) - 1)
        # Translators: Announcement after saving a custom preset.
        announce(_("Custom preset '{name}' saved.").format(name=name))

    # ------------------------------------------------------------------
    # Generation & Output actions
    # ------------------------------------------------------------------

    def _wizard_fields_have_content(self) -> bool:
        """Return True if any text field of the current structured wizard is non-empty."""
        for key, ctrl in self._wizard_controls.items():
            if isinstance(ctrl, wx.Choice):
                continue
            if isinstance(ctrl, wx.CheckBox):
                continue
            try:
                if str(ctrl.GetValue()).strip():
                    return True
            except Exception:
                continue
        return False

    def _on_generate(self, _event: wx.CommandEvent) -> None:
        mode = self._mode_ids[max(0, self._mode_choice.GetSelection())]
        # In a structured mode, the wizard fields are the source of truth:
        # rebuild the payload from them whenever at least one field is filled.
        # (Previously the wizard was only consulted when the Content box was
        # empty, so leftover text silently produced a plain-text QR.)
        if mode not in ("text", "url") and (
            self._wizard_fields_have_content() or not self._content_ctrl.GetValue().strip()
        ):
            try:
                built = self._build_from_wizard()
                if built:
                    self._content_ctrl.SetValue(built)
            except QrKitError as exc:
                play_error_tone(bool(get_setting("progressTones")))
                announce(str(exc))
                return

        content = self._content_ctrl.GetValue()
        if not content.strip():
            play_error_tone(bool(get_setting("progressTones")))
            # Translators: Error when user tries to generate a QR code with no text.
            announce(_("Please enter or fill some content before generating a QR code."))
            self._content_ctrl.SetFocus()
            return

        ver_sel = self._version_choice.GetSelection()
        fixed_ver = ver_sel if ver_sel > 0 else None
        spec = QrSpec(
            content=content,
            ecc=self._current_ecc(),
            scale=int(self._scale_spin.GetValue()),
            quiet_zone=int(self._qz_spin.GetValue()),
            version=fixed_ver,
            eci=bool(self._eci_cb.GetValue()),
        )
        preset_idx = max(0, self._preset_choice.GetSelection())
        preset_id = self._presets[preset_idx].id if preset_idx < len(self._presets) else "high_contrast"
        logo_path = self._logo_ctrl.GetValue().strip() or None
        style = StyleOptions(
            dark_color=self._dark_ctrl.GetValue().strip() or "#000000",
            light_color=self._light_ctrl.GetValue().strip() or "#FFFFFF",
            module_shape=self._module_shapes[max(0, self._module_shape_choice.GetSelection())],
            eye_shape=self._eye_shapes[max(0, self._eye_shape_choice.GetSelection())],
            logo_path=logo_path,
            logo_fraction=int(self._logo_pct_spin.GetValue()) / 100.0,
            preset_id=preset_id,
        )
        verify = bool(get_setting("autoVerifyGenerated")) or bool(logo_path)
        tones_on = bool(get_setting("progressTones"))

        self._generate_btn.Enable(False)

        def _task(_cancel):
            return generate_and_render(spec, style, verify=verify, translate=_)

        def _on_ok(result: GenerationResult) -> None:
            if not self:
                return
            self._generate_btn.Enable(True)
            self._result = result
            self._summary_ctrl.SetValue(format_generation_summary(result, translate=_))
            self._update_preview(result.png_bytes)
            for b in (
                self._copy_img_btn,
                self._save_png_btn,
                self._save_svg_btn,
                self._export_txt_btn,
                self._add_fav_btn,
            ):
                b.Enable(True)

            safe_log(
                "info",
                "generate_ok",
                version=result.matrix_info.version,
                ecc=result.matrix_info.ecc,
                scale=result.matrix_info.scale,
                contrast_ratio=result.contrast.ratio,
                verified=bool(result.verification_match),
            )
            if self._on_generated_history is not None:
                self._on_generated_history(result.spec.content)

            if result.verification_match is False:
                play_error_tone(tones_on)
                # Translators: Warning spoken when a generated QR fails local round-trip decoding.
                announce(
                    _(
                        "Warning: generated QR failed local readability verification. "
                        "Reduce logo size or improve contrast before sharing."
                    )
                )
            elif not result.contrast.passes_aa:
                play_error_tone(tones_on)
                # Translators: Announcement when QR is generated with low WCAG contrast.
                announce(
                    _(
                        "QR generated with low contrast warning ({ratio:.1f} to 1). Scanners may fail."
                    ).format(ratio=result.contrast.ratio)
                )
            else:
                play_success_tone(tones_on)
                # Translators: Announcement when QR is generated and verified cleanly.
                announce(
                    _(
                        "QR generated and verified. Version {ver}, {w} by {h} pixels, contrast {ratio:.1f} to 1."
                    ).format(
                        ver=result.matrix_info.version,
                        w=result.matrix_info.pixel_width,
                        h=result.matrix_info.pixel_height,
                        ratio=result.contrast.ratio,
                    )
                )

        def _on_err(exc: BaseException) -> None:
            if not self:
                return
            self._generate_btn.Enable(True)
            play_error_tone(tones_on)
            announce(str(exc))

        self._workers.submit(
            _task,
            _on_ok,
            _on_err,
            on_slow=lambda: announce(_("Generating and verifying QR code...")),
            progress_tones=tones_on,
        )

    def _update_preview(self, png_bytes: bytes) -> None:
        try:
            img = wx.Image(io.BytesIO(png_bytes), wx.BITMAP_TYPE_PNG)
            if img.IsOk():
                img = img.Scale(140, 140, wx.IMAGE_QUALITY_HIGH)
                self._preview_bmp.SetBitmap(wx.Bitmap(img))
        except Exception:
            pass

    def _on_copy_image(self, _event: wx.CommandEvent) -> None:
        if self._result is None:
            return
        if copy_png_to_clipboard(self._result.png_bytes):
            # Translators: Announcement after copying QR image bitmap to clipboard.
            announce(_("QR image copied to clipboard."))
        else:
            # Translators: Error when clipboard image copy fails.
            announce(_("Could not copy QR image to clipboard."))

    def _on_save_png(self, _event: wx.CommandEvent) -> None:
        if self._result is None or is_secure_desktop():
            return
        # Translators: Save dialog title for PNG export.
        dlg = wx.FileDialog(
            self,
            message=_("Save QR Code as PNG"),
            defaultFile="qrcode.png",
            wildcard="PNG image (*.png)|*.png",
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                Path(dlg.GetPath()).write_bytes(self._result.png_bytes)
                # Translators: Announcement after saving PNG file.
                announce(_("PNG file saved."))
        except OSError:
            # Translators: Error saving file to disk.
            announce(_("Could not save PNG file."))
        finally:
            dlg.Destroy()

    def _on_save_svg(self, _event: wx.CommandEvent) -> None:
        if self._result is None or is_secure_desktop():
            return
        # Translators: Save dialog title for SVG export.
        dlg = wx.FileDialog(
            self,
            message=_("Save QR Code as SVG"),
            defaultFile="qrcode.svg",
            wildcard="SVG vector image (*.svg)|*.svg",
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
        )
        try:
            if dlg.ShowModal() == wx.ID_OK:
                Path(dlg.GetPath()).write_text(self._result.svg_text, encoding="utf-8", newline="\n")
                # Translators: Announcement after saving SVG file.
                announce(_("SVG vector file saved."))
        except OSError:
            # Translators: Error saving SVG file.
            announce(_("Could not save SVG file."))
        finally:
            dlg.Destroy()

    def _on_export_text_braille(self, _event: wx.CommandEvent) -> None:
        if self._result is None:
            return
        # Translators: Choice dialog prompt for exporting text or Unicode Braille QR matrix.
        choices = [
            _("Copy Unicode half-block text to clipboard"),
            _("Copy Unicode Braille pattern (U+2800-U+28FF) to clipboard"),
            _("Save Unicode text / Braille to .txt file..."),
        ]
        dlg = wx.SingleChoiceDialog(
            self,
            _(
                "Choose tactile or text export format. Note: Unicode Braille is intended for "
                "tactile exploration or embossing; a single-line Braille display shows one row at a time "
                "and does not replace a PNG/SVG image for phone cameras."
            ),
            _("Export text or Braille QR"),
            choices,
        )
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            sel = dlg.GetSelection()
        finally:
            dlg.Destroy()

        if sel == 0:
            copy_text_to_clipboard(self._result.unicode_text)
            # Translators: Announcement after copying Unicode text QR.
            announce(_("Unicode text QR copied to clipboard."))
        elif sel == 1:
            copy_text_to_clipboard(self._result.braille_text)
            # Translators: Announcement after copying Unicode Braille QR.
            announce(_("Unicode Braille QR copied to clipboard."))
        elif sel == 2 and not is_secure_desktop():
            fdlg = wx.FileDialog(
                self,
                message=_("Save text and Braille QR"),
                defaultFile="qrcode-braille.txt",
                wildcard="Text file (*.txt)|*.txt",
                style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT,
            )
            try:
                if fdlg.ShowModal() == wx.ID_OK:
                    body = (
                        "=== Unicode Half-Block QR ===\n"
                        + self._result.unicode_text
                        + "\n=== Unicode Braille QR (U+2800-U+28FF) ===\n"
                        + self._result.braille_text
                    )
                    Path(fdlg.GetPath()).write_text(body, encoding="utf-8", newline="\n")
                    # Translators: Announcement after saving text/Braille file.
                    announce(_("Text and Braille QR file saved."))
            finally:
                fdlg.Destroy()

    def _on_add_favorite(self, _event: wx.CommandEvent) -> None:
        if self._result is None or not can_write_to_disk():
            return
        # Translators: Prompt for saving a generated QR code as a named favorite.
        dlg = wx.TextEntryDialog(self, _("Enter a name for this favorite QR:"), _("Add to favorites"))
        try:
            if dlg.ShowModal() != wx.ID_OK:
                return
            name = dlg.GetValue().strip()
        finally:
            dlg.Destroy()
        if not name:
            return
        self._storage.add_favorite(
            name=name,
            content=self._result.spec.content,
            ecc=self._result.matrix_info.ecc,
            preset_id=self._result.style.preset_id,
        )
        # Translators: Announcement after saving a favorite QR.
        announce(_("Saved '{name}' to favorites.").format(name=name))

    def _on_char_hook(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        ctrl = event.ControlDown()
        shift = event.ShiftDown()
        if key == wx.WXK_ESCAPE:
            self.Close()
            return
        if key == wx.WXK_F1:
            open_addon_help()
            return
        if ctrl and shift and key in (ord("C"), ord("c")) and self._result is not None:
            self._on_copy_image(event)  # type: ignore[arg-type]
            return
        if ctrl and not shift and key in (ord("S"), ord("s")) and self._result is not None:
            self._on_save_png(event)  # type: ignore[arg-type]
            return
        event.Skip()
