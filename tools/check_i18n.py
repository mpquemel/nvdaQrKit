#!/usr/bin/env python3
"""Audit all 17 locale .po catalogs and 17 doc readme.md manuals for NVDA QR Kit."""

from __future__ import annotations

import gettext
import io
import re
import sys
import tempfile
from pathlib import Path
from typing import List, Set

import polib

REPO_ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = REPO_ROOT / "addon"
POT_PATH = REPO_ROOT / "build" / "nvda.pot"

REQUIRED_LANGUAGES: tuple[str, ...] = (
    "ar",
    "de",
    "en",
    "es",
    "fr",
    "it",
    "ja",
    "ko",
    "nl",
    "pl",
    "pt_BR",
    "pt_PT",
    "ru",
    "sv",
    "tr",
    "zh_CN",
    "zh_TW",
)

_PLACEHOLDER_RE = re.compile(r"\{[a-zA-Z0-9_]+(?:[:!][^}]*)?\}|%[a-zA-Z]")


def _extract_placeholders(text: str) -> Set[str]:
    return set(_PLACEHOLDER_RE.findall(text))


def check_i18n() -> List[str]:
    errors: List[str] = []
    if not POT_PATH.is_file():
        return [f"Missing {POT_PATH}. Run 'python3 tools/build.py --pot-only' first."]

    pot = polib.pofile(str(POT_PATH))
    pot_ids = {e.msgid for e in pot if e.msgid}

    for lang in REQUIRED_LANGUAGES:
        po_path = ADDON_DIR / "locale" / lang / "LC_MESSAGES" / "nvda.po"
        if not po_path.is_file():
            errors.append(f"[{lang}] Missing {po_path.relative_to(REPO_ROOT)}")
        else:
            po = polib.pofile(str(po_path))
            po_map = {e.msgid: e for e in po if e.msgid}
            missing = pot_ids - set(po_map.keys())
            if missing:
                errors.append(f"[{lang}] Missing {len(missing)} POT msgids (e.g. {next(iter(missing))!r})")
            untranslated = [
                e.msgid for e in po if e.msgid in pot_ids and not e.msgstr.strip()
            ]
            if lang != "en" and untranslated:
                errors.append(
                    f"[{lang}] {len(untranslated)} untranslated messages (e.g. {untranslated[0]!r})"
                )
            for msgid, entry in po_map.items():
                if not entry.msgstr.strip():
                    continue
                src_ph = _extract_placeholders(msgid)
                dst_ph = _extract_placeholders(entry.msgstr)
                if src_ph != dst_ph:
                    errors.append(
                        f"[{lang}] Placeholder mismatch for {msgid!r}: expected {sorted(src_ph)}, got {sorted(dst_ph)}"
                    )
            # Verify binary compilation & GNUTranslations loading
            try:
                with tempfile.NamedTemporaryFile(suffix=".mo") as tf:
                    po.save_as_mofile(tf.name)
                    with open(tf.name, "rb") as fh:
                        gettext.GNUTranslations(fh)
            except Exception as exc:
                errors.append(f"[{lang}] Failed to compile/load .mo: {exc}")

        md_path = ADDON_DIR / "doc" / lang / "readme.md"
        if not md_path.is_file():
            errors.append(f"[{lang}] Missing {md_path.relative_to(REPO_ROOT)}")
        else:
            text = md_path.read_text(encoding="utf-8")
            if len(text) < 2500:
                errors.append(f"[{lang}] Manual {md_path.name} is too short ({len(text)} chars)")
            if not text.lstrip().startswith("# "):
                errors.append(f"[{lang}] Manual {md_path.name} must start with an H1 heading (# ...)")

    return errors


def main() -> int:
    errors = check_i18n()
    if errors:
        print("I18N AUDIT FAILED:")
        for e in errors:
            print("  -", e)
        return 1
    pot_count = len(polib.pofile(str(POT_PATH)))
    print(
        f"I18N audit PASSED: all {len(REQUIRED_LANGUAGES)} languages verified "
        f"({pot_count} POT strings + 17 manuals)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
