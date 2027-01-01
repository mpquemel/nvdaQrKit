# -*- coding: UTF-8 -*-
"""Build customizations for the NVDA QR Kit add-on (AddonTemplate layout)."""

from site_scons.site_tools.NVDATool.typings import (
    AddonInfo,
    BrailleTables,
    SpeechDictionaries,
    SymbolDictionaries,
)
from site_scons.site_tools.NVDATool.utils import _

addon_info = AddonInfo(
    addon_name="nvdaQrKit",
    # Translators: Summary/title for this add-on to be shown on installation and add-on information found in add-on store
    addon_summary=_("NVDA QR Kit"),
    # Translators: Long description to be shown for this add-on on add-on information from add-on store
    addon_description=_(
        "100% offline accessible QR Code generator, customizer, reader, and verifier for NVDA. "
        "Generate PNG, SVG, text, and Unicode Braille QR codes from typed text, selection, clipboard, "
        "navigator object, or structured wizards (URL, Wi-Fi, static Pix BR Code, vCard, Geo, email, "
        "phone, SMS, calendar event) with WCAG contrast checking, visual presets, central logo safety "
        "limits, and local round-trip verification. Decode single or multiple QR codes from files, "
        "clipboard images or copied files, drag-and-drop, active window, screen, navigator object, "
        "or batch folders with offline EMV/CRC16 Pix verification, strict URL safety filtering, "
        "sensitive secret masking, QR comparison, favorites, and opt-in history."
    ),
    addon_version="1.0.0",
    # Translators: What's new content for the add-on version to be shown in the add-on store
    addon_changelog=_(
        "Initial 1.0.0 release for NVDA 2026.1+ (64-bit, Python 3.13+).\n"
        "- Single default shortcut (NVDA+Control+Shift+Q) opens the NVDA QR Kit Hub with direct single-letter commands and optional layered Q-mode.\n"
        "- 100% offline QR generation (PNG, SVG, Unicode text, Unicode Braille) with structured wizards (Wi-Fi, static Pix BR Code, vCard 3.0, Geo, email, phone, SMS, calendar event).\n"
        "- Visual customization (module shapes, eye styles, central logo with ECC H promotion, 22% safety cap, WCAG contrast audit, presets, and local zxing-cpp self-verification).\n"
        "- Robust offline decoding from files, clipboard images/files, drag-and-drop, active window (Screen Curtain compatible), screen, navigator object, and batch folders (TXT/CSV/JSON export).\n"
        "- Strict security: fail-closed URL allowlist, punycode/homograph/shortener warnings, offline Pix EMV+CRC16 validation, masked Wi-Fi/2FA secrets, timed clipboard clear, sanitized logging, and opt-in history.\n"
        "- QR comparison tool, favorites with portable JSON backup, and full localization in 17 languages."
    ),
    addon_author="Melhym Quemel <mpquemel@gmail.com>",
    addon_url="https://github.com/mpquemel/nvdaQrKit",
    addon_sourceURL="https://github.com/mpquemel/nvdaQrKit",
    addon_docFileName="readme.html",
    addon_minimumNVDAVersion="2026.1",
    addon_lastTestedNVDAVersion="2026.3.3",
    addon_updateChannel=None,
    addon_license="GPL 2",
    addon_licenseURL="https://www.gnu.org/licenses/gpl-2.0.html",
)

pythonSources: list[str] = [
    "addon/installTasks.py",
    "addon/globalPlugins/nvdaQrKit/*.py",
    "addon/globalPlugins/nvdaQrKit/core/*.py",
    "addon/globalPlugins/nvdaQrKit/nvda_bridge/*.py",
    "addon/globalPlugins/nvdaQrKit/ui/*.py",
]

i18nSources: list[str] = pythonSources + ["buildVars.py"]

excludedFiles: list[str] = [
    "**/__pycache__/*",
    "**/*.pyc",
    "**/*.pyo",
    "**/*.po",
    "**/*.pot",
    "**/*.md",
    "**/*.tmp",
    "**/.DS_Store",
]

baseLanguage: str = "en"

markdownExtensions: list[str] = [
    "markdown.extensions.tables",
    "markdown.extensions.toc",
    "markdown.extensions.nl2br",
    "markdown.extensions.extra",
]

brailleTables: BrailleTables = {}
symbolDictionaries: SymbolDictionaries = {}
speechDictionaries: SpeechDictionaries = {}
