# -*- coding: UTF-8 -*-
"""Sanitized logging, speech/tone feedback, help launcher, and gated safe URL opener."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Optional

import tones
import ui
from logHandler import log

from ..core.models import UrlAnalysis
from ..core.security import ALLOWED_URL_SCHEMES, sanitize_error_message, sanitize_log_metadata


def is_secure_desktop() -> bool:
    """Return True when NVDA runs on the Windows secure desktop (UAC/lock screen)."""
    try:
        import utils.security

        if utils.security.isRunningOnSecureDesktop():
            return True
    except Exception:
        pass
    try:
        import globalVars

        return bool(getattr(globalVars.appArgs, "secure", False))
    except Exception:
        return False


def can_write_to_disk() -> bool:
    """Return True if NVDA allows writing user data to disk."""
    if is_secure_desktop():
        return False
    try:
        import NVDAState

        return bool(NVDAState.shouldWriteToDisk())
    except Exception:
        return True


def safe_log(level: str, event: str, **meta: Any) -> None:
    """Emit a strictly sanitized structured log entry (never logs payloads, secrets, or paths)."""
    cleaned = sanitize_log_metadata({"event": event, **meta})
    parts = [f"{k}={v}" for k, v in sorted(cleaned.items())]
    msg = "nvdaQrKit: " + " ".join(parts)
    fn = getattr(log, level, log.info)
    try:
        fn(msg)
    except Exception:
        pass


def safe_log_exception(event: str, exc: BaseException, **meta: Any) -> None:
    """Log an exception class name without leaking sensitive exception message contents."""
    safe_log("error", event, error_type=sanitize_error_message(exc), **meta)


def announce(message: str) -> None:
    """Speak/braille one concise status announcement via NVDA ui.message."""
    if message:
        ui.message(message)


def play_progress_tone(enabled: bool = True) -> None:
    if enabled:
        tones.beep(520, 45)


def play_success_tone(enabled: bool = True) -> None:
    if enabled:
        tones.beep(880, 50)


def play_error_tone(enabled: bool = True) -> None:
    if enabled:
        tones.beep(260, 120)


def play_layer_enter_tone(enabled: bool = True) -> None:
    if enabled:
        tones.beep(1040, 45)


def play_layer_exit_tone(enabled: bool = True) -> None:
    if enabled:
        tones.beep(440, 45)


def open_safe_url(url_analysis: UrlAnalysis) -> bool:
    """Open an explicitly confirmed safe https/http URL in the default browser.

    This is the ONLY function in the entire add-on permitted to import webbrowser,
    and it runs strictly after fail-closed scheme checks and user confirmation.
    """
    if is_secure_desktop():
        return False
    if not url_analysis.allowed_to_open:
        return False
    if url_analysis.scheme.lower() not in ALLOWED_URL_SCHEMES:
        return False
    target = url_analysis.normalized_url.strip()
    if not (target.lower().startswith("https://") or target.lower().startswith("http://")):
        return False

    import webbrowser

    safe_log("info", "open_confirmed_url", types=["url"])
    return bool(webbrowser.open(target, new=2))


def find_addon_doc_html(lang_code: Optional[str] = None) -> Optional[Path]:
    """Locate the localized addon/doc/<lang>/readme.html (with English fallback)."""
    addon_root = Path(__file__).resolve().parents[3]
    doc_root = addon_root / "doc"
    candidates = []
    if lang_code:
        candidates.append(lang_code)
        if "_" in lang_code:
            candidates.append(lang_code.split("_", 1)[0])
    else:
        try:
            import languageHandler

            cur = languageHandler.getLanguage()
            if cur:
                candidates.append(cur)
                if "_" in cur:
                    candidates.append(cur.split("_", 1)[0])
        except Exception:
            pass
    candidates.append("en")

    for lang in candidates:
        p = doc_root / lang / "readme.html"
        if p.is_file():
            return p
    return None


def open_addon_help() -> bool:
    """Open the local HTML user manual for the active NVDA language."""
    if is_secure_desktop():
        return False
    html_path = find_addon_doc_html()
    if html_path is None:
        return False
    try:
        if hasattr(os, "startfile"):
            os.startfile(str(html_path))  # type: ignore[attr-defined]
            return True
    except Exception:
        pass
    return False
