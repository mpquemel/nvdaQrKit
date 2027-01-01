"""Structured QR payload parsers, builders, Pix EMV/CRC16 validator, and comparator.

Supports:
- URL / URI (with strict offline security inspection)
- Wi-Fi (WIFI:T:...;S:...;P:...;H:...;;)
- Pix / BR Code (EMVCo MPM recursive TLV + CRC16-CCITT offline verification and static builder)
- vCard 3.0 & MECARD
- 2FA OTPAuth (otpauth://totp and otpauth://hotp with secret masking)
- Geo (geo:lat,lon)
- Email (mailto: and MATMSG:)
- Phone (tel:)
- SMS (sms: and smsto:)
- Calendar Event (BEGIN:VEVENT ... END:VEVENT)
- Plain text
"""

from __future__ import annotations

import re
import unicodedata
from typing import Dict, List, Optional, Tuple

from .i18n import TranslatorLike, resolve_translator
from .models import (
    ComparisonResult,
    InvalidPayloadBuildError,
    PayloadAnalysis,
    PayloadKind,
    PixData,
    SecurityStatus,
)
from .security import (
    analyze_url,
    looks_like_url_or_dangerous_uri,
    mask_secret,
    mask_url_credentials,
    strip_control_and_invisible,
)

# ---------------------------------------------------------------------------
# CRC16-CCITT (EMVCo / BACEN Pix: poly 0x1021, init 0xFFFF, no reflect)
# ---------------------------------------------------------------------------


def crc16_ccitt(data: bytes) -> str:
    """Compute 4-character uppercase hex CRC16-CCITT (poly 0x1021, init 0xFFFF)."""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def _parse_emv_tlv(
    raw: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> Tuple[List[Tuple[str, str]], List[str]]:
    """Parse an EMVCo Tag-Length-Value string into [(tag, value), ...]."""
    _ = resolve_translator(translate)
    items: List[Tuple[str, str]] = []
    errors: List[str] = []
    idx = 0
    length = len(raw)
    while idx < length:
        if idx + 4 > length:
            errors.append(_("Truncated TLV header at position {pos}.").format(pos=idx))
            break
        tag = raw[idx : idx + 2]
        len_str = raw[idx + 2 : idx + 4]
        if not (tag.isdigit() and len_str.isdigit()):
            errors.append(_("Non-numeric TLV tag/length at position {pos}.").format(pos=idx))
            break
        val_len = int(len_str)
        start = idx + 4
        end = start + val_len
        if end > length:
            errors.append(
                _("Tag {tag} declares length {length} exceeding payload size.").format(
                    tag=tag, length=val_len
                )
            )
            break
        items.append((tag, raw[start:end]))
        idx = end
    return items, errors


def _format_tlv(tag: str, value: str) -> str:
    return f"{tag}{len(value):02d}{value}"


def looks_like_pix_emv(text: str) -> bool:
    """Fast heuristic check for an EMVCo MPM / Pix BR Code payload."""
    s = text.strip()
    if len(s) < 20 or not s.startswith("000201"):
        return False
    lower = s.lower()
    return "br.gov.bcb.pix" in lower or ("5802br" in lower and "6304" in lower)


def parse_pix_emv(
    raw_text: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> PixData:
    """Parse and offline-verify a Pix / EMVCo BR Code payload including CRC16-CCITT."""
    _ = resolve_translator(translate)
    s = raw_text.strip()
    tags, errors = _parse_emv_tlv(s, translate=_)
    tag_map: Dict[str, str] = {}
    for t, v in tags:
        if t not in tag_map:
            tag_map[t] = v

    if tag_map.get("00") != "01":
        errors.append(_("Missing or invalid EMV Payload Format Indicator (tag 00 != '01')."))

    # Verify CRC16 (tag 63 must be the final 4-char hex value)
    actual_crc = ""
    expected_crc = ""
    crc_valid = False
    if tags and tags[-1][0] == "63" and len(tags[-1][1]) == 4:
        actual_crc = tags[-1][1].upper()
        crc_prefix = s[:-4]
        expected_crc = crc16_ccitt(crc_prefix.encode("utf-8"))
        crc_valid = actual_crc == expected_crc
        if not crc_valid:
            errors.append(
                _("CRC16 checksum mismatch: payload has {actual}, expected {expected}.").format(
                    actual=actual_crc, expected=expected_crc
                )
            )
    else:
        errors.append(_("Missing or malformed trailing CRC16 tag (6304)."))

    # Merchant Account Information (tags 26..51, Pix uses GUI br.gov.bcb.pix)
    gui = ""
    pix_key = ""
    dynamic_url = ""
    description = ""
    for t, v in tags:
        if "26" <= t <= "51":
            sub_tags, sub_errs = _parse_emv_tlv(v, translate=_)
            sub_map = dict(sub_tags)
            sub_gui = sub_map.get("00", "")
            if sub_gui.lower() == "br.gov.bcb.pix":
                errors.extend(sub_errs)
                gui = sub_gui
                pix_key = sub_map.get("01", "")
                description = sub_map.get("02", "")
                dynamic_url = sub_map.get("25", "")
                break

    if not gui:
        errors.append(_("Pix GUI identifier (br.gov.bcb.pix) not found in merchant account info."))

    # Additional data field template (tag 62 -> subtag 05 = TxID)
    txid = ""
    if "62" in tag_map:
        sub62, sub62_errs = _parse_emv_tlv(tag_map["62"], translate=_)
        errors.extend(sub62_errs)
        txid = dict(sub62).get("05", "")

    poi = tag_map.get("01", "11")
    is_dynamic = bool(dynamic_url) or poi == "12"
    currency = tag_map.get("53", "")
    amount = tag_map.get("54", "")
    merchant_name = tag_map.get("59", "")
    merchant_city = tag_map.get("60", "")

    if not merchant_name:
        errors.append(_("Merchant name (tag 59) is missing."))
    if not merchant_city:
        errors.append(_("Merchant city (tag 60) is missing."))

    valid_emv = len(errors) == 0 and crc_valid and bool(gui)
    return PixData(
        valid_emv=valid_emv,
        crc_valid=crc_valid,
        expected_crc=expected_crc,
        actual_crc=actual_crc,
        is_dynamic=is_dynamic,
        merchant_name=merchant_name,
        merchant_city=merchant_city,
        amount=amount,
        currency=currency,
        pix_key=pix_key,
        dynamic_url=dynamic_url,
        txid=txid,
        description=description,
        gui=gui,
        errors=tuple(errors),
    )


def _strip_accents_ascii(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_only = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return "".join(ch for ch in ascii_only if 32 <= ord(ch) <= 126).strip()


def _validate_cpf(digits: str) -> bool:
    if len(digits) != 11 or digits == digits[0] * 11:
        return False
    s1 = sum(int(digits[i]) * (10 - i) for i in range(9))
    d1 = (s1 * 10) % 11
    d1 = 0 if d1 == 10 else d1
    s2 = sum(int(digits[i]) * (11 - i) for i in range(10))
    d2 = (s2 * 10) % 11
    d2 = 0 if d2 == 10 else d2
    return digits[-2:] == f"{d1}{d2}"


def _validate_cnpj(digits: str) -> bool:
    if len(digits) != 14 or digits == digits[0] * 14:
        return False
    w1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    w2 = [6] + w1
    r1 = sum(int(digits[i]) * w1[i] for i in range(12)) % 11
    d1 = 0 if r1 < 2 else 11 - r1
    r2 = sum(int(digits[i]) * w2[i] for i in range(13)) % 11
    d2 = 0 if r2 < 2 else 11 - r2
    return digits[-2:] == f"{d1}{d2}"


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_E164_RE = re.compile(r"^\+[1-9]\d{6,14}$")
_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)


def validate_pix_key(pix_key: str) -> str:
    """Validate and normalize a Brazilian Pix key (CPF, CNPJ, email, E.164 phone, or UUID)."""
    _ = resolve_translator()
    key = pix_key.strip()
    if not key:
        raise InvalidPayloadBuildError(_("Pix key cannot be empty."))
    if len(key) > 77:
        raise InvalidPayloadBuildError(_("Pix key exceeds the 77-character BACEN limit."))
    if _UUID_RE.match(key):
        return key.lower()
    if _EMAIL_RE.match(key):
        return key.lower()
    if _E164_RE.match(key):
        return key
    digits = re.sub(r"[\.\-/]", "", key)
    if digits.isdigit():
        if len(digits) == 11 and _validate_cpf(digits):
            return digits
        if len(digits) == 14 and _validate_cnpj(digits):
            return digits
    raise InvalidPayloadBuildError(
        _(
            "Invalid Pix key format. Expected a valid CPF (11 digits), CNPJ (14 digits), "
            "email address, E.164 phone (+5511999999999), or UUID."
        )
    )


def build_pix_payload(
    *,
    pix_key: str,
    merchant_name: str,
    merchant_city: str,
    amount: Optional[str] = None,
    txid: str = "***",
    description: str = "",
    strict_key: bool = True,
) -> str:
    """Construct a valid static BACEN Pix EMVCo BR Code with CRC16-CCITT."""
    _ = resolve_translator()
    key_norm = validate_pix_key(pix_key) if strict_key else pix_key.strip()
    if not key_norm:
        raise InvalidPayloadBuildError(_("Pix key cannot be empty."))

    name_clean = _strip_accents_ascii(merchant_name)[:25]
    city_clean = _strip_accents_ascii(merchant_city)[:15]
    if not name_clean:
        raise InvalidPayloadBuildError(_("Merchant name cannot be empty."))
    if not city_clean:
        raise InvalidPayloadBuildError(_("Merchant city cannot be empty."))

    # Subtags inside Tag 26
    sub26_parts = [
        _format_tlv("00", "br.gov.bcb.pix"),
        _format_tlv("01", key_norm),
    ]
    desc_clean = _strip_accents_ascii(description)[:72]
    if desc_clean:
        sub26_parts.append(_format_tlv("02", desc_clean))
    tag26_val = "".join(sub26_parts)
    if len(tag26_val) > 99:
        raise InvalidPayloadBuildError(
            _("Pix key and description exceed EMV tag 26 length limit.")
        )

    parts = [
        _format_tlv("00", "01"),
        _format_tlv("26", tag26_val),
        _format_tlv("52", "0000"),
        _format_tlv("53", "986"),
    ]

    if amount is not None and str(amount).strip():
        amt_str = str(amount).strip().replace(",", ".")
        try:
            amt_val = float(amt_str)
        except ValueError as exc:
            raise InvalidPayloadBuildError(_("Pix amount must be a valid number.")) from exc
        if amt_val <= 0 or amt_val > 999999999.99:
            raise InvalidPayloadBuildError(_("Pix amount must be greater than zero."))
        parts.append(_format_tlv("54", f"{amt_val:.2f}"))

    parts.append(_format_tlv("58", "BR"))
    parts.append(_format_tlv("59", name_clean))
    parts.append(_format_tlv("60", city_clean))

    tx_clean = txid.strip() or "***"
    if tx_clean != "***":
        tx_clean = re.sub(r"[^A-Za-z0-9]", "", _strip_accents_ascii(tx_clean))[:25] or "***"
    parts.append(_format_tlv("62", _format_tlv("05", tx_clean)))

    payload_no_crc = "".join(parts) + "6304"
    crc = crc16_ccitt(payload_no_crc.encode("utf-8"))
    return payload_no_crc + crc


# ---------------------------------------------------------------------------
# Wi-Fi parser and builder
# ---------------------------------------------------------------------------


def _wifi_escape(value: str) -> str:
    out: List[str] = []
    for ch in value:
        if ch in ("\\", ";", ",", ":", '"'):
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def _wifi_unescape(value: str) -> str:
    out: List[str] = []
    i = 0
    n = len(value)
    while i < n:
        if value[i] == "\\" and i + 1 < n:
            out.append(value[i + 1])
            i += 2
        else:
            out.append(value[i])
            i += 1
    return "".join(out)


def build_wifi_payload(
    *,
    ssid: str,
    security: str = "WPA",
    password: str = "",
    hidden: bool = False,
) -> str:
    """Build a standard WIFI: QR payload with proper escaping."""
    _ = resolve_translator()
    if not ssid.strip():
        raise InvalidPayloadBuildError(_("Wi-Fi network name (SSID) cannot be empty."))
    sec = security.strip().upper()
    if sec in ("WPA", "WPA2", "WPA3", "WPA/WPA2", "WPA/WPA2/WPA3"):
        sec = "WPA"
    elif sec in ("OPEN", "NONE", "NOPASS", ""):
        sec = "nopass"
    elif sec != "WEP":
        raise InvalidPayloadBuildError(
            _("Unsupported Wi-Fi security type: {security}").format(security=security)
        )

    if sec != "nopass" and not password:
        raise InvalidPayloadBuildError(_("Password is required for WPA/WEP Wi-Fi networks."))

    parts = [f"T:{sec}", f"S:{_wifi_escape(ssid)}"]
    if sec != "nopass":
        parts.append(f"P:{_wifi_escape(password)}")
    if hidden:
        parts.append("H:true")
    return "WIFI:" + ";".join(parts) + ";;"


def _parse_wifi(raw_text: str) -> Tuple[Dict[str, str], str]:
    """Parse WIFI:... payload preserving escaped characters. Returns (fields, masked_raw)."""
    body = raw_text[5:]  # Strip 'WIFI:'
    tokens: List[str] = []
    buf: List[str] = []
    escaped = False
    for ch in body:
        if escaped:
            buf.append("\\" + ch)
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == ";":
            tokens.append("".join(buf))
            buf.clear()
        else:
            buf.append(ch)
    if buf:
        tokens.append("".join(buf))

    parsed: Dict[str, str] = {}
    masked_parts: List[str] = []
    for tok in tokens:
        if not tok:
            continue
        if ":" in tok:
            k, v = tok.split(":", 1)
            k_up = k.upper()
            parsed[k_up] = _wifi_unescape(v)
            if k_up == "P":
                masked_parts.append("P:********")
            else:
                masked_parts.append(f"{k}:{v}")
        else:
            masked_parts.append(tok)

    masked_raw = "WIFI:" + ";".join(masked_parts) + ";;"
    return parsed, masked_raw


# ---------------------------------------------------------------------------
# vCard, Geo, Email, Phone, SMS, Calendar Event builders
# ---------------------------------------------------------------------------


def build_vcard_payload(
    *,
    full_name: str,
    phone: str = "",
    email: str = "",
    organization: str = "",
    website: str = "",
    note: str = "",
) -> str:
    """Build a compact vCard 3.0 payload optimized for lower QR density."""
    _ = resolve_translator()
    fn = full_name.strip()
    if not fn:
        raise InvalidPayloadBuildError(_("Full name is required for a vCard."))
    parts_name = fn.split()
    last_name = parts_name[-1] if len(parts_name) > 1 else ""
    first_name = " ".join(parts_name[:-1]) if len(parts_name) > 1 else fn

    def _esc(val: str) -> str:
        return (
            val.replace("\\", "\\\\")
            .replace("\n", "\\n")
            .replace(";", "\\;")
            .replace(",", "\\,")
        )

    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{_esc(last_name)};{_esc(first_name)};;;",
        f"FN:{_esc(fn)}",
    ]
    if organization.strip():
        lines.append(f"ORG:{_esc(organization.strip())}")
    if phone.strip():
        lines.append(f"TEL;TYPE=CELL:{phone.strip()}")
    if email.strip():
        lines.append(f"EMAIL:{email.strip()}")
    if website.strip():
        lines.append(f"URL:{website.strip()}")
    if note.strip():
        lines.append(f"NOTE:{_esc(note.strip())}")
    lines.append("END:VCARD")
    return "\n".join(lines)


def build_geo_payload(*, latitude: str, longitude: str, label: str = "") -> str:
    """Build a geo:lat,lon payload."""
    _ = resolve_translator()
    try:
        lat = float(latitude.strip().replace(",", "."))
        lon = float(longitude.strip().replace(",", "."))
    except ValueError as exc:
        raise InvalidPayloadBuildError(_("Latitude and longitude must be valid numbers.")) from exc
    if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
        raise InvalidPayloadBuildError(
            _("Latitude must be between -90 and 90, and longitude between -180 and 180.")
        )
    base = f"geo:{lat:.6f},{lon:.6f}"
    if label.strip():
        safe_label = strip_control_and_invisible(label).strip().replace(" ", "%20")
        return f"{base}?q={lat:.6f},{lon:.6f}({safe_label})"
    return base


def build_email_payload(*, address: str, subject: str = "", body: str = "") -> str:
    """Build a mailto: QR payload."""
    _ = resolve_translator()
    addr = address.strip()
    if not _EMAIL_RE.match(addr):
        raise InvalidPayloadBuildError(_("Please enter a valid email address."))

    def _pct(val: str) -> str:
        out: List[str] = []
        for b in val.encode("utf-8"):
            ch = chr(b)
            if ch.isalnum() or ch in "-_.~":
                out.append(ch)
            else:
                out.append(f"%{b:02X}")
        return "".join(out)

    params: List[str] = []
    if subject.strip():
        params.append(f"subject={_pct(subject.strip())}")
    if body.strip():
        params.append(f"body={_pct(body.strip())}")
    return f"mailto:{addr}" + (f"?{'&'.join(params)}" if params else "")


def build_phone_payload(*, number: str) -> str:
    """Build a tel: QR payload."""
    _ = resolve_translator()
    cleaned = re.sub(r"[\s\-().]", "", number.strip())
    if not re.match(r"^\+?\d{3,20}$", cleaned):
        raise InvalidPayloadBuildError(_("Please enter a valid telephone number."))
    return f"tel:{cleaned}"


def build_sms_payload(*, number: str, message: str = "") -> str:
    """Build an smsto: QR payload."""
    _ = resolve_translator()
    cleaned = re.sub(r"[\s\-().]", "", number.strip())
    if not re.match(r"^\+?\d{3,20}$", cleaned):
        raise InvalidPayloadBuildError(_("Please enter a valid SMS phone number."))
    return f"smsto:{cleaned}:{message.strip()}"


def build_event_payload(
    *,
    summary: str,
    start_dt: str,
    end_dt: str = "",
    location: str = "",
    description: str = "",
) -> str:
    """Build an iCalendar VEVENT payload (YYYYMMDDTHHMMSS[Z])."""
    _ = resolve_translator()
    title = summary.strip()
    if not title:
        raise InvalidPayloadBuildError(_("Event title cannot be empty."))
    dt_re = re.compile(r"^\d{8}(T\d{6}Z?)?$")
    s_clean = start_dt.strip().upper()
    if not dt_re.match(s_clean):
        raise InvalidPayloadBuildError(
            _("Start date/time must use format YYYYMMDD or YYYYMMDDTHHMMSS (optional trailing Z).")
        )
    lines = ["BEGIN:VEVENT", f"SUMMARY:{title}", f"DTSTART:{s_clean}"]
    if end_dt.strip():
        e_clean = end_dt.strip().upper()
        if not dt_re.match(e_clean):
            raise InvalidPayloadBuildError(
                _("End date/time must use format YYYYMMDD or YYYYMMDDTHHMMSS (optional trailing Z).")
            )
        lines.append(f"DTEND:{e_clean}")
    if location.strip():
        lines.append(f"LOCATION:{location.strip()}")
    if description.strip():
        lines.append(f"DESCRIPTION:{description.strip()}")
    lines.append("END:VEVENT")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Percent-decoding helper (pure Python, no urllib)
# ---------------------------------------------------------------------------


def _percent_decode(text: str) -> str:
    raw = bytearray()
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "%" and i + 2 < n:
            hex_part = text[i + 1 : i + 3]
            try:
                raw.append(int(hex_part, 16))
                i += 3
                continue
            except ValueError:
                pass
        if text[i] == "+":
            raw.extend(b" ")
            i += 1
        else:
            raw.extend(text[i].encode("utf-8"))
            i += 1
    return raw.decode("utf-8", errors="replace")


def _parse_query_params(query: str) -> Dict[str, str]:
    params: Dict[str, str] = {}
    if not query:
        return params
    for pair in query.split("&"):
        if not pair:
            continue
        if "=" in pair:
            k, v = pair.split("=", 1)
            params[_percent_decode(k)] = _percent_decode(v)
        else:
            params[_percent_decode(pair)] = ""
    return params


# ---------------------------------------------------------------------------
# Payload analyzer (dispatcher across all types)
# ---------------------------------------------------------------------------


def payload_kind_label(
    kind: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> str:
    """Return a localized human-readable label for a PayloadKind identifier."""
    _ = resolve_translator(translate)
    labels = {
        "url": _("URL"),
        "wifi": _("Wi-Fi"),
        "pix": _("Pix"),
        "vcard": _("vCard"),
        "mecard": _("MECARD"),
        "geo": _("Location"),
        "email": _("Email"),
        "phone": _("Phone"),
        "sms": _("SMS"),
        "event": _("Calendar event"),
        "otpauth": _("2FA (OTPAuth)"),
        "text": _("Plain text"),
    }
    return labels.get(kind, kind.upper())


def analyze_payload(
    raw_text: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> PayloadAnalysis:
    """Classify, parse, and evaluate the security of any decoded or generated QR payload."""
    _ = resolve_translator(translate)
    text = raw_text or ""
    stripped = text.strip()
    upper = stripped.upper()
    lower = stripped.lower()

    # 1. 2FA OTPAuth (sensitive!)
    if lower.startswith("otpauth://"):
        after = stripped[len("otpauth://") :]
        if "?" in after:
            path_part, query_part = after.split("?", 1)
        else:
            path_part, query_part = after, ""
        otp_type, _sep, raw_label = path_part.partition("/")
        otp_type_up = otp_type.upper() or "TOTP"
        label = _percent_decode(raw_label)
        params = _parse_query_params(query_part)
        issuer = params.get("issuer", "")
        account = label
        if ":" in label:
            lbl_issuer, lbl_account = label.split(":", 1)
            if not issuer:
                issuer = lbl_issuer.strip()
            account = lbl_account.strip()
        secret = params.get("secret", "")
        masked_query_parts: List[str] = []
        for pair in query_part.split("&"):
            if not pair:
                continue
            k, sep, v = pair.partition("=")
            if k.lower() == "secret":
                masked_query_parts.append(f"{k}=********")
            else:
                masked_query_parts.append(f"{k}{sep}{v}")
        masked_raw = f"otpauth://{path_part}" + (
            f"?{'&'.join(masked_query_parts)}" if masked_query_parts else ""
        )
        secret_lbl = _("Secret")
        fields = {
            _("Type"): otp_type_up,
            _("Issuer"): issuer or _("(not specified)"),
            _("Account"): account or _("(not specified)"),
            _("Algorithm"): params.get("algorithm", "SHA1").upper(),
            _("Digits"): params.get("digits", "6"),
            _("Period/Counter"): params.get("period", params.get("counter", "30")),
            secret_lbl: _("Hidden for security (use Show or Copy secret)"),
        }
        sensitive = {secret_lbl: secret} if secret else {}
        target_label = issuer or account or _("2FA account")
        return PayloadAnalysis(
            kind="otpauth",
            raw_text=text,
            safe_summary=_(
                "2FA authentication code ({otp_type}) for {target}. Secret hidden."
            ).format(otp_type=otp_type_up, target=target_label),
            fields=fields,
            sensitive_fields=sensitive,
            masked_raw_text=masked_raw,
            security_status="sensitive",
            warnings=(_("Contains a two-factor authentication secret. Keep it private."),),
            is_sensitive=True,
            can_open_url=False,
        )

    # 2. Wi-Fi (sensitive when password is present)
    if upper.startswith("WIFI:"):
        wifi, masked_raw = _parse_wifi(stripped)
        ssid = wifi.get("S", _("(unnamed)"))
        sec = wifi.get("T", "nopass") or "nopass"
        sec_display = _("Open (no password)") if sec.lower() == "nopass" else sec
        pwd = wifi.get("P", "")
        hidden = wifi.get("H", "").lower() in ("true", "1", "yes")
        is_sens = bool(pwd)
        pwd_lbl = _("Password")
        fields = {
            _("Network (SSID)"): ssid,
            _("Security"): sec_display,
            _("Hidden network"): _("Yes") if hidden else _("No"),
            pwd_lbl: _("Hidden for security (use Show or Copy secret)") if pwd else _("(none)"),
        }
        sensitive = {pwd_lbl: pwd} if pwd else {}
        summary = (
            _("Wi-Fi network {ssid}, security {security}. Password hidden.").format(
                ssid=ssid, security=sec_display
            )
            if is_sens
            else _("Open Wi-Fi network {ssid}.").format(ssid=ssid)
        )
        return PayloadAnalysis(
            kind="wifi",
            raw_text=text,
            safe_summary=summary,
            fields=fields,
            sensitive_fields=sensitive,
            masked_raw_text=masked_raw,
            security_status="sensitive" if is_sens else "safe",
            warnings=(_("Contains Wi-Fi credentials. Password is hidden by default."),)
            if is_sens
            else (),
            is_sensitive=is_sens,
            can_open_url=False,
        )

    # 3. Pix / BR Code (EMVCo offline validation)
    if looks_like_pix_emv(stripped):
        pix = parse_pix_emv(stripped, translate=_)
        status_text = (
            _("Valid EMV structure, CRC16 verified")
            if pix.valid_emv
            else _("INVALID EMV/CRC16 structure")
        )
        pix_type = _("Dynamic") if pix.is_dynamic else _("Static")
        amount_display = (
            _("BRL {amount}").format(amount=pix.amount)
            if pix.amount
            else _("No fixed amount")
        )
        fields = {
            _("Validation"): status_text,
            _("Pix type"): pix_type,
            _("Recipient"): pix.merchant_name or _("(not specified)"),
            _("City"): pix.merchant_city or _("(not specified)"),
            _("Amount"): amount_display,
            _("Currency"): pix.currency or "986",
            _("Pix key"): pix.pix_key or _("(none — dynamic URL)"),
            _("TxID"): pix.txid or _("(none)"),
        }
        if pix.dynamic_url:
            fields[_("Dynamic URL")] = pix.dynamic_url
        if pix.description:
            fields[_("Description")] = pix.description
        fields[_("CRC16")] = _("{actual} (expected {expected})").format(
            actual=pix.actual_crc, expected=pix.expected_crc
        )

        warnings_list = list(pix.errors)
        if pix.valid_emv:
            if pix.amount:
                summary = _(
                    "Valid Pix ({pix_type}), recipient {recipient}, amount BRL {amount}."
                ).format(
                    pix_type=pix_type,
                    recipient=pix.merchant_name,
                    amount=pix.amount,
                )
            else:
                summary = _(
                    "Valid Pix ({pix_type}), recipient {recipient}, no fixed amount."
                ).format(
                    pix_type=pix_type,
                    recipient=pix.merchant_name,
                )
            sec_status: SecurityStatus = "safe"
        else:
            summary = _(
                "Invalid Pix BR Code (CRC16 or EMV error). Recipient field: {recipient}."
            ).format(recipient=pix.merchant_name or _("unknown"))
            sec_status = "warning"

        return PayloadAnalysis(
            kind="pix",
            raw_text=text,
            safe_summary=summary,
            fields=fields,
            masked_raw_text=text,
            security_status=sec_status,
            warnings=tuple(warnings_list),
            pix_data=pix,
            is_sensitive=False,
            can_open_url=False,
        )

    # 4. vCard
    if upper.startswith("BEGIN:VCARD"):
        fields = {}
        full_name_lbl = _("Full name")
        name_lbl = _("Name")
        for line in stripped.splitlines():
            if ":" not in line:
                continue
            key_raw, val = line.split(":", 1)
            key = key_raw.split(";", 1)[0].upper().strip()
            val_clean = val.replace("\\n", " ").replace("\\;", ";").replace("\\,", ",").strip()
            if key == "FN":
                fields[full_name_lbl] = val_clean
            elif key == "N" and full_name_lbl not in fields:
                fields[name_lbl] = val_clean.replace(";", " ").strip()
            elif key == "TEL":
                fields[_("Phone")] = val_clean
            elif key == "EMAIL":
                fields[_("Email")] = val_clean
            elif key == "ORG":
                fields[_("Organization")] = val_clean
            elif key == "URL":
                fields[_("Website")] = val_clean
            elif key == "NOTE":
                fields[_("Note")] = val_clean
        person = fields.get(full_name_lbl) or fields.get(name_lbl) or _("contact")
        return PayloadAnalysis(
            kind="vcard",
            raw_text=text,
            safe_summary=_("Contact card (vCard): {person}.").format(person=person),
            fields=fields,
            masked_raw_text=text,
            security_status="safe",
        )

    # 5. MECARD
    if upper.startswith("MECARD:"):
        fields = {}
        name_lbl = _("Name")
        for item in stripped[7:].split(";"):
            if ":" not in item:
                continue
            k, v = item.split(":", 1)
            ku = k.upper()
            if ku == "N":
                fields[name_lbl] = v
            elif ku == "TEL":
                fields[_("Phone")] = v
            elif ku == "EMAIL":
                fields[_("Email")] = v
            elif ku == "ORG":
                fields[_("Organization")] = v
            elif ku == "URL":
                fields[_("Website")] = v
            elif ku == "NOTE":
                fields[_("Note")] = v
        person = fields.get(name_lbl, _("contact"))
        return PayloadAnalysis(
            kind="mecard",
            raw_text=text,
            safe_summary=_("Contact card (MECARD): {person}.").format(person=person),
            fields=fields,
            masked_raw_text=text,
            security_status="safe",
        )

    # 6. Calendar Event (iCalendar)
    if "BEGIN:VEVENT" in upper:
        fields = {}
        title_lbl = _("Title")
        for line in stripped.splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            ku = k.split(";", 1)[0].upper().strip()
            if ku == "SUMMARY":
                fields[title_lbl] = v.strip()
            elif ku == "DTSTART":
                fields[_("Start")] = v.strip()
            elif ku == "DTEND":
                fields[_("End")] = v.strip()
            elif ku == "LOCATION":
                fields[_("Location")] = v.strip()
            elif ku == "DESCRIPTION":
                fields[_("Description")] = v.strip()
        title = fields.get(title_lbl, _("calendar event"))
        return PayloadAnalysis(
            kind="event",
            raw_text=text,
            safe_summary=_("Calendar event: {title}.").format(title=title),
            fields=fields,
            masked_raw_text=text,
            security_status="safe",
        )

    # 7. Geo location
    if lower.startswith("geo:"):
        body = stripped[4:]
        coords, _sep, q = body.partition("?")
        coord_parts = coords.split(",")
        lat_val = coord_parts[0] if len(coord_parts) > 0 else ""
        lon_val = coord_parts[1] if len(coord_parts) > 1 else ""
        fields = {
            _("Latitude"): lat_val,
            _("Longitude"): lon_val,
        }
        if q:
            fields[_("Query")] = _percent_decode(q)
        return PayloadAnalysis(
            kind="geo",
            raw_text=text,
            safe_summary=_("Geographic coordinates: {lat}, {lon}.").format(
                lat=lat_val, lon=lon_val
            ),
            fields=fields,
            masked_raw_text=text,
            security_status="safe",
        )

    # 8. Email (mailto: / MATMSG:)
    if lower.startswith("mailto:"):
        body = stripped[7:]
        addr, _sep, q = body.partition("?")
        params = _parse_query_params(q)
        fields = {_("Address"): addr}
        if "subject" in params:
            fields[_("Subject")] = params["subject"]
        if "body" in params:
            fields[_("Body")] = params["body"]
        return PayloadAnalysis(
            kind="email",
            raw_text=text,
            safe_summary=_("Email address: {address}.").format(address=addr),
            fields=fields,
            masked_raw_text=text,
            security_status="safe",
        )

    if upper.startswith("MATMSG:"):
        fields = {}
        addr_lbl = _("Address")
        for part in stripped[7:].split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                ku = k.upper()
                if ku == "TO":
                    fields[addr_lbl] = v
                elif ku == "SUB":
                    fields[_("Subject")] = v
                elif ku == "BODY":
                    fields[_("Body")] = v
        addr = fields.get(addr_lbl, _("unknown"))
        return PayloadAnalysis(
            kind="email",
            raw_text=text,
            safe_summary=_("Email message to {address}.").format(address=addr),
            fields=fields,
            masked_raw_text=text,
            security_status="safe",
        )

    # 9. Phone
    if lower.startswith("tel:"):
        num = stripped[4:].strip()
        return PayloadAnalysis(
            kind="phone",
            raw_text=text,
            safe_summary=_("Telephone number: {number}.").format(number=num),
            fields={_("Phone number"): num},
            masked_raw_text=text,
            security_status="safe",
        )

    # 10. SMS
    if lower.startswith("smsto:") or lower.startswith("sms:"):
        prefix_len = 6 if lower.startswith("smsto:") else 4
        rest = stripped[prefix_len:]
        num, _sep, msg = rest.partition(":")
        fields = {_("Phone number"): num}
        if msg:
            fields[_("Message")] = msg
        return PayloadAnalysis(
            kind="sms",
            raw_text=text,
            safe_summary=_("SMS to {number}.").format(number=num),
            fields=fields,
            masked_raw_text=text,
            security_status="safe",
        )

    # 11. URL or Dangerous URI/Path (fail-closed)
    if looks_like_url_or_dangerous_uri(stripped):
        ua = analyze_url(stripped, translate=_)
        fields = {
            _("Scheme"): ua.scheme.upper() if ua.scheme else _("(unknown)"),
            _("Domain"): ua.real_host or _("(none)"),
            _("Path"): ua.path or "/",
        }
        if ua.port is not None:
            fields[_("Port")] = str(ua.port)
        if ua.query:
            fields[_("Parameters")] = ua.query
        if ua.block_reason:
            fields[_("Security status")] = ua.block_reason
        elif ua.warnings:
            fields[_("Security warnings")] = " ".join(ua.warnings)
        else:
            fields[_("Security status")] = _("HTTPS web link (review domain before opening)")

        masked = mask_url_credentials(text) if ua.has_credentials else text
        sensitive: Dict[str, str] = {}
        if ua.has_credentials:
            sensitive[_("Raw URL with credentials")] = text

        if not ua.allowed_to_open:
            sec_status = "blocked"
            summary = _("Blocked link ({scheme}): opening disabled for security.").format(
                scheme=ua.scheme or _("unknown")
            )
        elif ua.has_credentials:
            sec_status = "sensitive"
            summary = _("{scheme} link to {domain} with embedded credentials (warning).").format(
                scheme=ua.scheme.upper(), domain=ua.real_host
            )
        elif ua.warnings:
            sec_status = "warning"
            summary = _("{scheme} link to {domain} (review security warnings).").format(
                scheme=ua.scheme.upper(), domain=ua.real_host
            )
        else:
            sec_status = "safe"
            summary = _("{scheme} link to {domain}.").format(
                scheme=ua.scheme.upper(), domain=ua.real_host
            )

        return PayloadAnalysis(
            kind="url",
            raw_text=text,
            safe_summary=summary,
            fields=fields,
            sensitive_fields=sensitive,
            masked_raw_text=masked,
            security_status=sec_status,
            warnings=ua.warnings,
            url_analysis=ua,
            is_sensitive=ua.has_credentials,
            can_open_url=ua.allowed_to_open,
        )

    # 12. Plain text
    preview = stripped.replace("\r", " ").replace("\n", " ")
    if len(preview) > 80:
        preview = preview[:77] + "..."
    return PayloadAnalysis(
        kind="text",
        raw_text=text,
        safe_summary=_("Plain text ({count} characters): {preview}").format(
            count=len(text), preview=preview
        ),
        fields={
            _("Characters"): str(len(text)),
            _("UTF-8 bytes"): str(len(text.encode("utf-8"))),
        },
        masked_raw_text=text,
        security_status="safe",
    )


def format_structured_summary(
    analysis: PayloadAnalysis,
    reveal_secrets: bool = False,
    translate: Optional[TranslatorLike] = None,
) -> str:
    """Format a human-readable, screen-reader-friendly structured summary of a PayloadAnalysis.

    When *translate* (a gettext-compatible callable or dict mapping) is supplied,
    the payload is formatted using that translator (falling back to the globally
    registered core translator when omitted).
    """
    _ = resolve_translator(translate)
    active = analysis
    reanalyzed_ok = False
    if translate is not None and analysis.raw_text:
        reanalyzed = analyze_payload(analysis.raw_text, translate=_)
        if reanalyzed.kind == analysis.kind:
            active = reanalyzed
            reanalyzed_ok = True

    lines: List[str] = [
        _("Type: {kind}").format(kind=payload_kind_label(active.kind, translate=_))
    ]
    for key, val in active.fields.items():
        display_key = _(key) if (translate is not None and not reanalyzed_ok) else key
        if reveal_secrets and key in active.sensitive_fields:
            lines.append(f"{display_key}: {active.sensitive_fields[key]}")
        else:
            lines.append(f"{display_key}: {val}")
    if reveal_secrets:
        for key, val in active.sensitive_fields.items():
            if key not in active.fields:
                display_key = _(key) if (translate is not None and not reanalyzed_ok) else key
                lines.append(f"{display_key}: {val}")
    if active.warnings:
        lines.append("")
        lines.append(_("Warnings:"))
        for w in active.warnings:
            display_w = _(w) if (translate is not None and not reanalyzed_ok) else w
            lines.append(f"- {display_w}")
    return "\n".join(lines)


def compare_payloads(
    left_text: str,
    right_text: str,
    *,
    left_label: str = "QR 1",
    right_label: str = "QR 2",
    translate: Optional[TranslatorLike] = None,
) -> ComparisonResult:
    """Compare two QR payloads structurally and verbatim, masking sensitive values."""
    _ = resolve_translator(translate)
    left_a = analyze_payload(left_text, translate=_)
    right_a = analyze_payload(right_text, translate=_)

    if left_text == right_text:
        return ComparisonResult(
            identical=True,
            left_label=left_label,
            right_label=right_label,
            left_analysis=left_a,
            right_analysis=right_a,
            differences=(),
            summary=_(
                "Identical: {left} and {right} contain the exact same content ({kind})."
            ).format(
                left=left_label,
                right=right_label,
                kind=payload_kind_label(left_a.kind, translate=_),
            ),
        )

    diffs: List[str] = []
    if left_a.kind != right_a.kind:
        diffs.append(
            _("Content type differs: {left} is {left_kind}, {right} is {right_kind}.").format(
                left=left_label,
                left_kind=payload_kind_label(left_a.kind, translate=_),
                right=right_label,
                right_kind=payload_kind_label(right_a.kind, translate=_),
            )
        )

    if left_a.url_analysis and right_a.url_analysis:
        if left_a.url_analysis.scheme != right_a.url_analysis.scheme:
            diffs.append(
                _("Scheme differs: {left} vs {right}.").format(
                    left=left_a.url_analysis.scheme, right=right_a.url_analysis.scheme
                )
            )
        if left_a.url_analysis.real_host != right_a.url_analysis.real_host:
            diffs.append(
                _("Domain differs: {left} vs {right}.").format(
                    left=left_a.url_analysis.real_host, right=right_a.url_analysis.real_host
                )
            )
        if left_a.url_analysis.path != right_a.url_analysis.path:
            diffs.append(
                _("Path differs: {left} vs {right}.").format(
                    left=left_a.url_analysis.path, right=right_a.url_analysis.path
                )
            )
        if left_a.url_analysis.query != right_a.url_analysis.query:
            diffs.append(_("Query parameters differ."))

    if left_a.pix_data and right_a.pix_data:
        lp, rp = left_a.pix_data, right_a.pix_data
        if lp.merchant_name != rp.merchant_name:
            diffs.append(
                _("Pix recipient differs: '{left}' vs '{right}'.").format(
                    left=lp.merchant_name, right=rp.merchant_name
                )
            )
        if lp.pix_key != rp.pix_key:
            diffs.append(
                _("Pix key differs: '{left}' vs '{right}'.").format(
                    left=lp.pix_key, right=rp.pix_key
                )
            )
        if lp.amount != rp.amount:
            diffs.append(
                _("Pix amount differs: '{left}' vs '{right}'.").format(
                    left=lp.amount or _("none"), right=rp.amount or _("none")
                )
            )
        if lp.txid != rp.txid:
            diffs.append(
                _("Pix TxID differs: '{left}' vs '{right}'.").format(
                    left=lp.txid, right=rp.txid
                )
            )
        if lp.crc_valid != rp.crc_valid:
            diffs.append(
                _("Pix CRC16 validity differs: {left} vs {right}.").format(
                    left=_("Valid") if lp.crc_valid else _("Invalid"),
                    right=_("Valid") if rp.crc_valid else _("Invalid"),
                )
            )

    # Compare non-sensitive fields generically
    all_keys = list(dict.fromkeys(list(left_a.fields.keys()) + list(right_a.fields.keys())))
    for k in all_keys:
        if k in left_a.sensitive_fields or k in right_a.sensitive_fields:
            lv_s = left_a.sensitive_fields.get(k, "")
            rv_s = right_a.sensitive_fields.get(k, "")
            if lv_s != rv_s:
                diffs.append(
                    _("Sensitive field '{field}' differs ({left} vs {right}).").format(
                        field=k,
                        left=mask_secret(lv_s, translate=_),
                        right=mask_secret(rv_s, translate=_),
                    )
                )
            continue
        lv = left_a.fields.get(k, _("(absent)"))
        rv = right_a.fields.get(k, _("(absent)"))
        if lv != rv:
            note = _("Field '{field}' differs: '{left}' vs '{right}'.").format(
                field=k, left=lv, right=rv
            )
            if note not in diffs:
                diffs.append(note)

    if len(left_text) != len(right_text):
        diffs.append(
            _("Length differs: {left} vs {right} characters.").format(
                left=len(left_text), right=len(right_text)
            )
        )
    if not diffs:
        diffs.append(_("Raw payload bytes differ (e.g., whitespace or encoding difference)."))

    summary = _(
        "Different: {count} difference(s) found between {left} and {right}."
    ).format(count=len(diffs), left=left_label, right=right_label)
    return ComparisonResult(
        identical=False,
        left_label=left_label,
        right_label=right_label,
        left_analysis=left_a,
        right_analysis=right_a,
        differences=tuple(diffs),
        summary=summary,
    )
