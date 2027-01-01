"""Offline security policies, URL inspection, image safety checks, and log sanitization.

This module uses ZERO network imports (not even urllib) so static offline audits
remain strictly airtight.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

from .i18n import TranslatorLike, resolve_translator
from .models import (
    ImageTooLargeError,
    InvalidImageError,
    UnsupportedLogoFormatError,
    UrlAnalysis,
)

ALLOWED_URL_SCHEMES: FrozenSet[str] = frozenset({"https", "http"})

BLOCKED_URL_SCHEMES: FrozenSet[str] = frozenset(
    {
        "javascript",
        "data",
        "file",
        "vbscript",
        "blob",
        "about",
        "ms-msdt",
        "search-ms",
        "shell",
        "cmd",
        "ftp",
        "ftps",
        "sftp",
        "ws",
        "wss",
        "smb",
        "mhtml",
        "res",
        "mk",
        "view-source",
        "chrome",
        "edge",
        "jar",
        "powershell",
        "ms-word",
        "ms-excel",
        "ms-powerpoint",
        "ms-officecmd",
    }
)

KNOWN_SHORTENERS: FrozenSet[str] = frozenset(
    {
        "bit.ly",
        "tinyurl.com",
        "t.co",
        "is.gd",
        "v.gd",
        "ow.ly",
        "buff.ly",
        "rb.gy",
        "cutt.ly",
        "shorturl.at",
        "qrco.de",
        "qr.ae",
        "rebrand.ly",
        "tiny.cc",
        "goo.gl",
        "s.id",
        "lnkd.in",
        "linktr.ee",
        "encurtador.com.br",
        "migre.me",
        "shorter.me",
    }
)

# Unicode bidirectional override and invisible control characters used in spoofing
BIDI_AND_INVISIBLE_CHARS: FrozenSet[str] = frozenset(
    {
        "\u200b",  # ZERO WIDTH SPACE
        "\u200c",  # ZERO WIDTH NON-JOINER
        "\u200d",  # ZERO WIDTH JOINER
        "\u200e",  # LEFT-TO-RIGHT MARK
        "\u200f",  # RIGHT-TO-LEFT MARK
        "\u061c",  # ARABIC LETTER MARK
        "\u202a",  # LEFT-TO-RIGHT EMBEDDING
        "\u202b",  # RIGHT-TO-LEFT EMBEDDING
        "\u202c",  # POP DIRECTIONAL FORMATTING
        "\u202d",  # LEFT-TO-RIGHT OVERRIDE
        "\u202e",  # RIGHT-TO-LEFT OVERRIDE
        "\u2066",  # LEFT-TO-RIGHT ISOLATE
        "\u2067",  # RIGHT-TO-LEFT ISOLATE
        "\u2068",  # FIRST STRONG ISOLATE
        "\u2069",  # POP DIRECTIONAL ISOLATE
        "\ufeff",  # ZERO WIDTH NO-BREAK SPACE / BOM
    }
)

MAX_IMAGE_PIXELS_SAFE: int = 40_000_000

_WINDOWS_PATH_RE = re.compile(r"^[a-zA-Z]:[\\/]")
_UNC_PATH_RE = re.compile(r"^\\\\[^\\]+")
_SCHEME_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.\-]*):")

# Allowed structured metadata keys for sanitized NVDA logging (no payloads/secrets/paths)
ALLOWED_LOG_KEYS: FrozenSet[str] = frozenset(
    {
        "event",
        "count",
        "width",
        "height",
        "elapsed_ms",
        "types",
        "version",
        "ecc",
        "scale",
        "quiet_zone",
        "contrast_ratio",
        "verified",
        "pass_used",
        "module_shape",
        "eye_shape",
        "logo_coverage_pct",
        "error_type",
        "segno_version",
        "pillow_version",
        "zxing_available",
        "pillow_available",
        "segno_available",
        "batch_total",
        "batch_decoded",
        "batch_errors",
        "file_size_bytes",
    }
)

# Magic byte signatures for raster formats (no imghdr — removed in Python 3.13)
ALLOWED_LOGO_FORMATS: FrozenSet[str] = frozenset({"png", "jpeg", "bmp", "webp"})
ALLOWED_DECODE_FORMATS: FrozenSet[str] = frozenset({"png", "jpeg", "bmp", "webp", "gif", "tiff"})


def detect_image_format(data: bytes) -> Optional[str]:
    """Identify image format purely from magic bytes (Python 3.13+ safe, no imghdr)."""
    if not data or len(data) < 4:
        return None
    stripped = data.lstrip()[:64].lower()
    if stripped.startswith(b"<svg") or stripped.startswith(b"<?xml") or b"<svg" in stripped:
        return "svg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data.startswith(b"BM"):
        return "bmp"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return "gif"
    if data.startswith(b"II*\x00") or data.startswith(b"MM\x00*"):
        return "tiff"
    return None


def validate_image_file_size(path: str | Path, max_mb: int = 20) -> int:
    """Validate that an image file exists and does not exceed max_mb megabytes."""
    _ = resolve_translator()
    p = Path(path)
    if not p.is_file():
        raise InvalidImageError(_("The selected image file does not exist."))
    size = p.stat().st_size
    if size <= 0:
        raise InvalidImageError(_("The selected image file is empty."))
    limit_bytes = max(1, int(max_mb)) * 1024 * 1024
    if size > limit_bytes:
        raise ImageTooLargeError(
            _("Image file is {size_mb:.1f} MB, exceeding the {max_mb} MB safety limit.").format(
                size_mb=size / (1024 * 1024),
                max_mb=max_mb,
            )
        )
    return size


def validate_logo_bytes(data: bytes, max_mb: int = 10) -> str:
    """Validate logo data: allow only raster PNG/JPEG/BMP/WebP; strictly reject SVG/XML."""
    _ = resolve_translator()
    if not data:
        raise InvalidImageError(_("Logo file is empty."))
    if len(data) > max_mb * 1024 * 1024:
        raise ImageTooLargeError(
            _("Logo file exceeds the {max_mb} MB safety limit.").format(max_mb=max_mb)
        )
    fmt = detect_image_format(data)
    if fmt == "svg":
        raise UnsupportedLogoFormatError(
            _("SVG logos are blocked for security reasons. Please use PNG, JPEG, BMP, or WebP.")
        )
    if fmt not in ALLOWED_LOGO_FORMATS:
        raise UnsupportedLogoFormatError(
            _("Unsupported logo format. Please use PNG, JPEG, BMP, or WebP.")
        )
    return fmt


def has_bidi_or_invisible(text: str) -> bool:
    """Return True if text contains bidirectional overrides, zero-width, or control chars."""
    for ch in text:
        if ch in BIDI_AND_INVISIBLE_CHARS:
            return True
        cat = unicodedata.category(ch)
        if cat == "Cc" and ch not in ("\r", "\n", "\t"):
            return True
    return False


def strip_control_and_invisible(text: str) -> str:
    """Remove ASCII control characters and Unicode invisible/bidi spoofing characters."""
    out: List[str] = []
    for ch in text:
        if ch in BIDI_AND_INVISIBLE_CHARS:
            continue
        if ord(ch) < 32 or ord(ch) == 127:
            continue
        out.append(ch)
    return "".join(out)


def _detect_mixed_script_homograph(host: str) -> bool:
    """Detect suspicious script mixing (e.g., Latin + Cyrillic/Greek) inside a domain label."""
    if not host:
        return False
    for label in host.split("."):
        scripts: set[str] = set()
        for ch in label:
            if ch.isascii():
                if ch.isalpha():
                    scripts.add("LATIN")
                continue
            name = unicodedata.name(ch, "")
            if "CYRILLIC" in name:
                scripts.add("CYRILLIC")
            elif "GREEK" in name:
                scripts.add("GREEK")
            elif "LATIN" in name:
                scripts.add("LATIN")
            elif ch.isalpha():
                scripts.add("OTHER")
        if "LATIN" in scripts and ("CYRILLIC" in scripts or "GREEK" in scripts):
            return True
    return False


def _split_authority_and_rest(after_scheme: str) -> Tuple[str, str, str]:
    """Pure-Python RFC-3986 authority/path/query splitter (no urllib import)."""
    # Strip fragment first
    without_frag = after_scheme.split("#", 1)[0]
    # Split query
    if "?" in without_frag:
        before_q, query = without_frag.split("?", 1)
    else:
        before_q, query = without_frag, ""
    if before_q.startswith("//"):
        rest = before_q[2:]
        slash_idx = rest.find("/")
        if slash_idx == -1:
            authority = rest
            path = "/"
        else:
            authority = rest[:slash_idx]
            path = rest[slash_idx:]
    else:
        authority = ""
        path = before_q
    return authority, path, query


def _parse_host_and_port(authority: str) -> Tuple[bool, str, Optional[int]]:
    """Extract (has_credentials, real_host, port) from URL authority component."""
    has_creds = "@" in authority
    hostport = authority.rsplit("@", 1)[-1] if has_creds else authority
    hostport = hostport.strip()
    if hostport.startswith("["):
        # IPv6 literal
        end = hostport.find("]")
        if end != -1:
            host = hostport[: end + 1]
            port_part = hostport[end + 1 :]
            if port_part.startswith(":") and port_part[1:].isdigit():
                return has_creds, host.lower(), int(port_part[1:])
            return has_creds, host.lower(), None
    if ":" in hostport:
        host_part, port_str = hostport.rsplit(":", 1)
        if port_str.isdigit():
            return has_creds, host_part.lower(), int(port_str)
    return has_creds, hostport.lower(), None


def looks_like_url_or_dangerous_uri(text: str) -> bool:
    """Return True if text appears to be a URL, URI scheme, local path, or UNC path."""
    cleaned = strip_control_and_invisible(text).strip()
    if not cleaned:
        return False
    if _WINDOWS_PATH_RE.match(cleaned) or _UNC_PATH_RE.match(cleaned):
        return True
    m = _SCHEME_RE.match(cleaned)
    if not m:
        return False
    scheme = m.group(1).lower()
    if scheme in ALLOWED_URL_SCHEMES or scheme in BLOCKED_URL_SCHEMES:
        return True
    # Any custom scheme://... looks like a URI that must be evaluated fail-closed
    if "://" in cleaned:
        return True
    return False


def analyze_url(
    raw_text: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> UrlAnalysis:
    """Apply fail-closed offline security analysis to a URL/URI or path string."""
    _ = resolve_translator(translate)
    bidi_flag = has_bidi_or_invisible(raw_text)
    # Remove whitespace/control/invisible chars before scheme check to prevent obfuscation bypasses
    compact_for_scheme = re.sub(r"[\s\x00-\x1f\x7f]+", "", strip_control_and_invisible(raw_text))
    normalized = strip_control_and_invisible(raw_text).strip()
    warnings: List[str] = []

    if bidi_flag:
        warnings.append(
            _("Hidden control or bidirectional override characters were detected in this link.")
        )

    # Reject Windows local paths and UNC network shares immediately
    if _WINDOWS_PATH_RE.match(normalized) or _WINDOWS_PATH_RE.match(compact_for_scheme):
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme="local-path",
            host="",
            real_host="",
            port=None,
            path=normalized,
            query="",
            has_credentials=False,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=False,
            allowed_to_open=False,
            block_reason=_("Opening local file paths from QR codes is blocked for security."),
            warnings=tuple(warnings + [_("Blocked local filesystem path.")]),
        )

    if _UNC_PATH_RE.match(normalized) or _UNC_PATH_RE.match(compact_for_scheme):
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme="unc-path",
            host="",
            real_host="",
            port=None,
            path=normalized,
            query="",
            has_credentials=False,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=False,
            allowed_to_open=False,
            block_reason=_("Opening network UNC paths from QR codes is blocked for security."),
            warnings=tuple(warnings + [_("Blocked UNC network share path.")]),
        )

    m = _SCHEME_RE.match(compact_for_scheme)
    if not m:
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme="",
            host="",
            real_host="",
            port=None,
            path=normalized,
            query="",
            has_credentials=False,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=False,
            allowed_to_open=False,
            block_reason=_("Missing or invalid URL scheme."),
            warnings=tuple(warnings + [_("Unrecognized URL format.")]),
        )

    scheme = m.group(1).lower()
    after_scheme = normalized[normalized.find(":") + 1 :] if ":" in normalized else ""

    if scheme in BLOCKED_URL_SCHEMES:
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme=scheme,
            host="",
            real_host="",
            port=None,
            path=after_scheme,
            query="",
            has_credentials=False,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=False,
            allowed_to_open=False,
            block_reason=_(
                "Blocked dangerous scheme '{scheme}:'. Opening is permanently disabled."
            ).format(scheme=scheme),
            warnings=tuple(
                warnings + [_("Dangerous URI scheme blocked: {scheme}:.").format(scheme=scheme)]
            ),
        )

    if scheme not in ALLOWED_URL_SCHEMES:
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme=scheme,
            host="",
            real_host="",
            port=None,
            path=after_scheme,
            query="",
            has_credentials=False,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=False,
            allowed_to_open=False,
            block_reason=_(
                "Unsupported scheme '{scheme}:'. Only https and http links can be opened."
            ).format(scheme=scheme),
            warnings=tuple(
                warnings
                + [_("Unknown or non-web scheme blocked: {scheme}:.").format(scheme=scheme)]
            ),
        )

    # Reject if raw scheme had embedded whitespace/obfuscation (e.g. "ht tp://")
    raw_scheme_match = _SCHEME_RE.match(normalized)
    if not raw_scheme_match or raw_scheme_match.group(1).lower() != scheme:
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme=scheme,
            host="",
            real_host="",
            port=None,
            path=after_scheme,
            query="",
            has_credentials=False,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=(scheme == "http"),
            allowed_to_open=False,
            block_reason=_("Obfuscated characters detected inside the URL scheme."),
            warnings=tuple(warnings + [_("Blocked obfuscated URL scheme.")]),
        )

    if not after_scheme.startswith("//"):
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme=scheme,
            host="",
            real_host="",
            port=None,
            path=after_scheme,
            query="",
            has_credentials=False,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=(scheme == "http"),
            allowed_to_open=False,
            block_reason=_("Malformed web link: missing '//' host separator."),
            warnings=tuple(warnings + [_("Malformed URL without host.")]),
        )

    authority, path, query = _split_authority_and_rest(after_scheme)
    has_creds, real_host, port = _parse_host_and_port(authority)

    if not real_host:
        return UrlAnalysis(
            raw_url=raw_text,
            normalized_url=normalized,
            scheme=scheme,
            host="",
            real_host="",
            port=port,
            path=path,
            query=query,
            has_credentials=has_creds,
            is_punycode=False,
            has_homograph=False,
            has_bidi_or_invisible=bidi_flag,
            is_shortener=False,
            is_http_unencrypted=(scheme == "http"),
            allowed_to_open=False,
            block_reason=_("Malformed web link: domain name is empty."),
            warnings=tuple(warnings + [_("Missing domain name in URL.")]),
        )

    # Check IDN / punycode / homograph
    punycode_host = real_host
    is_punycode = any(lbl.startswith("xn--") for lbl in real_host.split("."))
    has_non_ascii = not real_host.isascii()
    if has_non_ascii:
        try:
            punycode_host = real_host.encode("idna").decode("ascii")
            if any(lbl.startswith("xn--") for lbl in punycode_host.split(".")):
                is_punycode = True
        except UnicodeError:
            is_punycode = True

    has_homograph = _detect_mixed_script_homograph(real_host)

    # Check shortener domain
    bare_host = punycode_host.lstrip("www.") if punycode_host.startswith("www.") else punycode_host
    is_shortener = bare_host in KNOWN_SHORTENERS or punycode_host in KNOWN_SHORTENERS
    is_http = scheme == "http"

    if is_http:
        warnings.append(_("Unencrypted HTTP connection (not HTTPS)."))
    if has_creds:
        warnings.append(
            _(
                "Embedded credentials detected before '@'. "
                "The actual destination domain is '{host}'."
            ).format(host=punycode_host)
        )
    if is_punycode:
        warnings.append(
            _(
                "Internationalized domain (punycode): {host}. "
                "Verify carefully against look-alike domains."
            ).format(host=punycode_host)
        )
    if has_homograph:
        warnings.append(
            _("Mixed alphabet characters detected in domain name (possible homograph spoofing).")
        )
    if is_shortener:
        warnings.append(
            _("Known URL shortener: the final destination cannot be inspected offline.")
        )

    # Build clean openable URL (strip control/bidi characters)
    return UrlAnalysis(
        raw_url=raw_text,
        normalized_url=normalized,
        scheme=scheme,
        host=real_host,
        real_host=punycode_host,
        port=port,
        path=path,
        query=query,
        has_credentials=has_creds,
        is_punycode=is_punycode,
        has_homograph=has_homograph,
        has_bidi_or_invisible=bidi_flag,
        is_shortener=is_shortener,
        is_http_unencrypted=is_http,
        allowed_to_open=True,
        block_reason="",
        warnings=tuple(warnings),
    )


def mask_secret(
    secret: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> str:
    """Return a non-reversible masked placeholder without leaking characters."""
    _ = resolve_translator(translate)
    if not secret:
        return _("(empty)")
    return _("******** ({count} characters hidden)").format(count=len(secret))


def mask_url_credentials(url: str) -> str:
    """Mask user:pass@ credentials inside an HTTP/HTTPS URL if present."""
    idx = url.find("://")
    if idx == -1:
        return url
    rest = url[idx + 3 :]
    slash = rest.find("/")
    authority = rest if slash == -1 else rest[:slash]
    tail = "" if slash == -1 else rest[slash:]
    if "@" not in authority:
        return url
    host_part = authority.rsplit("@", 1)[-1]
    return f"{url[:idx + 3]}***:***@{host_part}{tail}"


def sanitize_log_metadata(meta: Dict[str, Any]) -> Dict[str, Any]:
    """Filter logging metadata through a strict allowlist so no secrets/payloads enter logs."""
    safe: Dict[str, Any] = {}
    for key, value in meta.items():
        if key not in ALLOWED_LOG_KEYS:
            continue
        if isinstance(value, (int, float, bool)):
            safe[key] = value
        elif isinstance(value, str):
            # Cap string length and strip line breaks
            cleaned = value.replace("\r", " ").replace("\n", " ")[:64]
            safe[key] = cleaned
        elif isinstance(value, (list, tuple)):
            safe[key] = [str(v)[:32] for v in value[:20]]
    return safe


def sanitize_error_message(exc: BaseException) -> str:
    """Return only exception class name for log safety (never raw message with payload/paths)."""
    return type(exc).__name__
