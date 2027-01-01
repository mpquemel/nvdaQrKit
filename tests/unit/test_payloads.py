"""Unit tests for core/payloads.py (Wi-Fi, Pix EMV+CRC16, vCard, MECARD, otpauth, Geo, etc.)."""

from __future__ import annotations

import pytest

from globalPlugins.nvdaQrKit.core.models import InvalidPayloadBuildError
from globalPlugins.nvdaQrKit.core.payloads import (
    analyze_payload,
    build_email_payload,
    build_event_payload,
    build_geo_payload,
    build_phone_payload,
    build_pix_payload,
    build_sms_payload,
    build_vcard_payload,
    build_wifi_payload,
    compare_payloads,
    crc16_ccitt,
    format_structured_summary,
    parse_pix_emv,
    validate_pix_key,
)


def test_wifi_build_escape_and_masking() -> None:
    raw = build_wifi_payload(
        ssid='Office;5G:Lab\\Name',
        security="WPA2",
        password='Sec;Ret:Pass\\,"123',
        hidden=True,
    )
    assert raw.startswith("WIFI:T:WPA;")
    pa = analyze_payload(raw)
    assert pa.kind == "wifi"
    assert pa.is_sensitive is True
    assert pa.security_status == "sensitive"
    assert pa.fields["Network (SSID)"] == 'Office;5G:Lab\\Name'
    assert pa.fields["Hidden network"] == "Yes"
    assert pa.sensitive_fields["Password"] == 'Sec;Ret:Pass\\,"123'
    # Secret must NEVER appear in safe_summary or masked_raw_text
    assert "Sec;Ret" not in pa.safe_summary
    assert "Sec;Ret" not in pa.masked_raw_text
    assert "Sec;Ret" not in format_structured_summary(pa, reveal_secrets=False)
    assert 'Sec;Ret:Pass\\,"123' in format_structured_summary(pa, reveal_secrets=True)


def test_pix_build_crc16_and_1bit_corruption_detection() -> None:
    # Standard CRC16-CCITT test vector: "123456789" -> "29B1"
    assert crc16_ccitt(b"123456789") == "29B1"

    pix_str = build_pix_payload(
        pix_key="pagamentos@padaria.com.br",
        merchant_name="Padaria São José",
        merchant_city="São Paulo",
        amount="24.50",
        txid="LOJA01",
        description="Pao frances",
    )
    pix = parse_pix_emv(pix_str)
    assert pix.valid_emv is True
    assert pix.crc_valid is True
    assert pix.is_dynamic is False
    assert pix.merchant_name == "Padaria Sao Jose"  # ASCII normalized per BACEN
    assert pix.merchant_city == "Sao Paulo"
    assert pix.amount == "24.50"
    assert pix.pix_key == "pagamentos@padaria.com.br"
    assert pix.txid == "LOJA01"

    pa = analyze_payload(pix_str)
    assert pa.kind == "pix"
    assert pa.security_status == "safe"
    assert "BRL 24.50" in pa.safe_summary

    # Corrupt 1 hex digit of CRC16 -> MUST report invalid!
    last_char = pix_str[-1]
    bad_char = "0" if last_char != "0" else "1"
    corrupted = pix_str[:-1] + bad_char
    bad_pix = parse_pix_emv(corrupted)
    assert bad_pix.crc_valid is False
    assert bad_pix.valid_emv is False
    bad_pa = analyze_payload(corrupted)
    assert bad_pa.security_status == "warning"

    # Pix without fixed amount
    pix_no_amt = build_pix_payload(
        pix_key="+5521999998888",
        merchant_name="Maria Silva",
        merchant_city="Niteroi",
    )
    pa_no_amt = analyze_payload(pix_no_amt)
    assert pa_no_amt.pix_data is not None and pa_no_amt.pix_data.valid_emv is True
    assert pa_no_amt.pix_data.amount == ""


def test_pix_key_validation_variants() -> None:
    assert validate_pix_key("52998224725") == "52998224725"  # Valid CPF check digits
    assert validate_pix_key("11.222.333/0001-81") == "11222333000181"  # Valid CNPJ check digits
    assert validate_pix_key("user@example.com") == "user@example.com"
    assert validate_pix_key("+5511988887777") == "+5511988887777"
    assert validate_pix_key("123e4567-e89b-12d3-a456-426614174000") == "123e4567-e89b-12d3-a456-426614174000"
    with pytest.raises(InvalidPayloadBuildError):
        validate_pix_key("11111111111")
    with pytest.raises(InvalidPayloadBuildError):
        validate_pix_key("not-a-valid-key")


def test_otpauth_totp_and_hotp_masked() -> None:
    totp = "otpauth://totp/GitHub:alice%40example.com?secret=JBSWY3DPEHPK3PXP&issuer=GitHub&digits=6&period=30"
    pa = analyze_payload(totp)
    assert pa.kind == "otpauth"
    assert pa.is_sensitive is True
    assert pa.security_status == "sensitive"
    assert pa.fields["Type"] == "TOTP"
    assert pa.fields["Issuer"] == "GitHub"
    assert pa.fields["Account"] == "alice@example.com"
    assert pa.sensitive_fields["Secret"] == "JBSWY3DPEHPK3PXP"
    assert "JBSWY3DPEHPK3PXP" not in pa.safe_summary
    assert "JBSWY3DPEHPK3PXP" not in pa.masked_raw_text
    assert "JBSWY3DPEHPK3PXP" not in format_structured_summary(pa, reveal_secrets=False)

    hotp = "otpauth://hotp/Bank:user1?secret=SUPERSECRET99&counter=42"
    pa2 = analyze_payload(hotp)
    assert pa2.fields["Type"] == "HOTP"
    assert pa2.fields["Period/Counter"] == "42"
    assert "SUPERSECRET99" not in pa2.masked_raw_text


def test_vcard_mecard_geo_email_phone_sms_event() -> None:
    vc = build_vcard_payload(
        full_name="Ana Costa",
        phone="+5521999990000",
        email="ana@example.org",
        organization="DPERJ",
        website="https://example.org",
    )
    pa_vc = analyze_payload(vc)
    assert pa_vc.kind == "vcard" and pa_vc.fields["Full name"] == "Ana Costa"

    pa_me = analyze_payload("MECARD:N:Joao;TEL:12345;EMAIL:j@e.org;;")
    assert pa_me.kind == "mecard" and pa_me.fields["Name"] == "Joao"

    geo = build_geo_payload(latitude="-22.9068", longitude="-43.1729", label="Rio")
    pa_geo = analyze_payload(geo)
    assert pa_geo.kind == "geo" and pa_geo.fields["Latitude"] == "-22.906800"

    em = build_email_payload(address="info@example.org", subject="Hello World", body="Line 1")
    pa_em = analyze_payload(em)
    assert pa_em.kind == "email" and pa_em.fields["Address"] == "info@example.org"
    assert pa_em.fields["Subject"] == "Hello World"

    tel = build_phone_payload(number="+55 (21) 99999-1234")
    pa_tel = analyze_payload(tel)
    assert pa_tel.kind == "phone" and pa_tel.fields["Phone number"] == "+5521999991234"

    sms = build_sms_payload(number="+5521988881111", message="Confirmado")
    pa_sms = analyze_payload(sms)
    assert pa_sms.kind == "sms" and pa_sms.fields["Message"] == "Confirmado"

    ev = build_event_payload(
        summary="Reuniao NVDA",
        start_dt="20270115T140000Z",
        end_dt="20270115T150000Z",
        location="Online",
    )
    pa_ev = analyze_payload(ev)
    assert pa_ev.kind == "event" and pa_ev.fields["Title"] == "Reuniao NVDA"


def test_compare_payloads_identical_and_differences() -> None:
    p1 = build_pix_payload(
        pix_key="loja@exemplo.com",
        merchant_name="Loja A",
        merchant_city="Rio",
        amount="10.00",
    )
    p2 = build_pix_payload(
        pix_key="golpe@outro.com",
        merchant_name="Loja B",
        merchant_city="Rio",
        amount="100.00",
    )
    same = compare_payloads(p1, p1, left_label="Official", right_label="Printed")
    assert same.identical is True

    diff = compare_payloads(p1, p2, left_label="Official", right_label="Printed")
    assert diff.identical is False
    joined = " ".join(diff.differences)
    assert "recipient differs" in joined
    assert "Pix key differs" in joined
    assert "amount differs" in joined
