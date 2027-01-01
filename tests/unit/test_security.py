"""Unit tests for core/security.py — URL attack matrix, decompression bombs, and sanitized logging."""

from __future__ import annotations

import logging
import struct
import zlib
from pathlib import Path

import pytest

from globalPlugins.nvdaQrKit.core.decoder import load_image_safely
from globalPlugins.nvdaQrKit.core.models import (
    DecompressionBombDetectedError,
    ImageTooLargeError,
    InvalidImageError,
)
from globalPlugins.nvdaQrKit.core.payloads import analyze_payload
from globalPlugins.nvdaQrKit.core.security import (
    analyze_url,
    detect_image_format,
    sanitize_log_metadata,
)
from globalPlugins.nvdaQrKit.nvda_bridge.speech import open_safe_url, safe_log


@pytest.mark.parametrize(
    "malicious_uri",
    [
        "javascript:alert(1)",
        "   JaVa\tScRiPt:alert(document.cookie)",
        "data:text/html,<script>alert(1)</script>",
        "file:///C:/Windows/System32/calc.exe",
        "vbscript:msgbox(1)",
        "ms-msdt:/id PCWDiagnostic /skip force",
        "search-ms:query=passwords",
        "shell:startup",
        "cmd:calc",
        "ftp://example.org/payload.exe",
        "customscheme://evil.test/run",
        r"C:\Windows\System32\cmd.exe",
        r"\\attacker-server\share\malware.exe",
        "blob:https://example.org/1234",
        "about:blank",
    ],
)
def test_dangerous_uris_are_strictly_blocked(malicious_uri: str) -> None:
    ua = analyze_url(malicious_uri)
    assert ua.allowed_to_open is False
    assert ua.block_reason
    # open_safe_url must also fail-closed!
    assert open_safe_url(ua) is False

    pa = analyze_payload(malicious_uri)
    assert pa.kind == "url"
    assert pa.can_open_url is False
    assert pa.security_status == "blocked"


def test_url_spoofing_defenses_credentials_bidi_punycode_homograph_shortener() -> None:
    # 1. Embedded credentials hiding real host
    ua_cred = analyze_url("https://meubanco.com.br:pass@golpe.xyz/login")
    assert ua_cred.allowed_to_open is True
    assert ua_cred.has_credentials is True
    assert ua_cred.real_host == "golpe.xyz"
    assert any("golpe.xyz" in w for w in ua_cred.warnings)
    pa_cred = analyze_payload("https://meubanco.com.br:superpass@golpe.xyz/login")
    assert "superpass" not in pa_cred.masked_raw_text
    assert pa_cred.is_sensitive is True

    # 2. Bidirectional RTL override (U+202E)
    ua_bidi = analyze_url("https://example.org/file\u202egnp.exe")
    assert ua_bidi.has_bidi_or_invisible is True
    assert any("bidirectional" in w.lower() for w in ua_bidi.warnings)

    # 3. Punycode IDN
    ua_puny = analyze_url("https://xn--pypal-4ve.com/signin")
    assert ua_puny.is_punycode is True
    assert any("punycode" in w.lower() for w in ua_puny.warnings)

    # 4. Mixed Latin + Cyrillic homograph ("pаypal.com" with Cyrillic 'а' U+0430)
    ua_homo = analyze_url("https://p\u0430ypal.com/signin")
    assert ua_homo.has_homograph is True
    assert ua_homo.is_punycode is True

    # 5. Known URL shortener + HTTP unencrypted
    ua_short = analyze_url("http://bit.ly/3xyz999")
    assert ua_short.is_shortener is True
    assert ua_short.is_http_unencrypted is True
    assert any("shortener" in w.lower() for w in ua_short.warnings)
    assert any("HTTP" in w for w in ua_short.warnings)


def test_magic_bytes_detection_and_decompression_bomb(tmp_path: Path) -> None:
    assert detect_image_format(b"\x89PNG\r\n\x1a\nxxxx") == "png"
    assert detect_image_format(b"\xff\xd8\xff\xe0xxxx") == "jpeg"
    assert detect_image_format(b"RIFF1234WEBPxxxx") == "webp"
    assert detect_image_format(b"<svg xmlns='http://www.w3.org/2000/svg'/>") == "svg"
    assert detect_image_format(b"hello world") is None

    # Synthetic 50,000 x 50,000 PNG decompression bomb
    ihdr_data = struct.pack(">IIBBBBB", 50_000, 50_000, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b"IHDR" + ihdr_data) & 0xFFFFFFFF
    ihdr = struct.pack(">I", len(ihdr_data)) + b"IHDR" + ihdr_data + struct.pack(">I", ihdr_crc)
    idat_data = zlib.compress(b"\x00" * 16)
    idat_crc = zlib.crc32(b"IDAT" + idat_data) & 0xFFFFFFFF
    idat = struct.pack(">I", len(idat_data)) + b"IDAT" + idat_data + struct.pack(">I", idat_crc)
    iend_crc = zlib.crc32(b"IEND") & 0xFFFFFFFF
    iend = struct.pack(">I", 0) + b"IEND" + struct.pack(">I", iend_crc)
    bomb_bytes = b"\x89PNG\r\n\x1a\n" + ihdr + idat + iend

    with pytest.raises(DecompressionBombDetectedError):
        load_image_safely(bomb_bytes)

    # Oversized file guard
    big_file = tmp_path / "big.png"
    big_file.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * (2 * 1024 * 1024))
    with pytest.raises(ImageTooLargeError):
        load_image_safely(big_file, max_mb=1)

    with pytest.raises(InvalidImageError):
        load_image_safely(b"not an image")


def test_sanitized_logging_never_leaks_secrets_payloads_or_paths(caplog) -> None:
    secret_wifi_pw = "ULTRA_SECRET_WIFI_PASS_999"
    secret_otp = "JBSWY3DPEHPK3PXP_2FA"
    personal_path = r"C:\Users\Melhym\Documents\segredo.png"
    secret_url = "https://private.bank.example/token=XYZ987"

    with caplog.at_level(logging.INFO, logger="nvdaQrKit.test"):
        safe_log(
            "info",
            "decode_done",
            count=2,
            width=1280,
            height=720,
            elapsed_ms=19,
            types=["wifi", "otpauth"],
            # Forbidden keys deliberately passed to verify allowlist drops them completely!
            payload=secret_url,
            password=secret_wifi_pw,
            secret=secret_otp,
            file_path=personal_path,
        )

    joined_logs = "\n".join(rec.getMessage() for rec in caplog.records)
    assert "decode_done" in joined_logs
    assert "count=2" in joined_logs
    assert secret_wifi_pw not in joined_logs
    assert secret_otp not in joined_logs
    assert personal_path not in joined_logs
    assert secret_url not in joined_logs

    cleaned = sanitize_log_metadata({"event": "ok", "password": "abc", "url": "https://a.com"})
    assert cleaned == {"event": "ok"}
