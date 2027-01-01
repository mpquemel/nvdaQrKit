"""Unit tests for pure core/i18n.py translator injection, global hook, and real pt_BR catalog."""

from __future__ import annotations

import gettext
import tempfile
from pathlib import Path

import polib
import pytest

from globalPlugins.nvdaQrKit.core.decoder import classify_relative_position, decode_image
from globalPlugins.nvdaQrKit.core.i18n import get_translator, set_translator, use_translator
from globalPlugins.nvdaQrKit.core.models import QrSpec
from globalPlugins.nvdaQrKit.core.payloads import (
    analyze_payload,
    build_pix_payload,
    compare_payloads,
    format_structured_summary,
)
from globalPlugins.nvdaQrKit.core.renderer import format_generation_summary, generate_and_render
from globalPlugins.nvdaQrKit.core.security import analyze_url

REPO_ROOT = Path(__file__).resolve().parents[2]


def _load_locale_translator(lang: str):
    po_path = REPO_ROOT / "addon" / "locale" / lang / "LC_MESSAGES" / "nvda.po"
    po = polib.pofile(str(po_path))
    with tempfile.NamedTemporaryFile(suffix=".mo") as tf:
        po.save_as_mofile(tf.name)
        with open(tf.name, "rb") as fh:
            trans = gettext.GNUTranslations(fh)
    return trans.gettext


def test_default_identity_fallback_keeps_english() -> None:
    set_translator(None)
    pa = analyze_payload("http://bit.ly/demo")
    summary = format_structured_summary(pa)
    assert "Type: URL" in summary
    assert "Scheme: HTTP" in summary
    assert "Domain: bit.ly" in summary
    assert "Warnings:" in summary
    assert "Unencrypted HTTP connection (not HTTPS)." in summary
    assert "Known URL shortener" in summary


def test_injected_mapping_and_callable_translators_on_summary_and_compare() -> None:
    # Dict mapping translator on already-analyzed English PayloadAnalysis
    pa_wifi = analyze_payload("WIFI:T:WPA;S:Yes;P:MyPass123;H:true;;")
    custom_map = {
        "Type: {kind}": "TIPO: {kind}",
        "Wi-Fi": "WI-FI",
        "Network (SSID)": "REDE",
        "Security": "SEGURANCA",
        "Hidden network": "OCULTA",
        "Yes": "SIM",
        "Password": "SENHA",
        "Hidden for security (use Show or Copy secret)": "OCULTA_SEG",
        "Warnings:": "AVISOS:",
        "Contains Wi-Fi credentials. Password is hidden by default.": "AVISO_WIFI",
    }
    translated = format_structured_summary(pa_wifi, reveal_secrets=False, translate=custom_map)
    assert "TIPO: WI-FI" in translated
    # User's SSID literally named "Yes" must NOT be translated into "SIM"!
    assert "REDE: Yes" in translated
    assert "OCULTA: SIM" in translated
    assert "SENHA: OCULTA_SEG" in translated
    assert "MyPass123" not in translated
    assert "AVISOS:\n- AVISO_WIFI" in translated

    revealed = format_structured_summary(pa_wifi, reveal_secrets=True, translate=custom_map)
    assert "SENHA: MyPass123" in revealed

    # Callable translator on compare_payloads
    cmp_res = compare_payloads(
        "https://a.example/one",
        "http://b.example/two",
        left_label="QR 1",
        right_label="QR 2",
        translate=lambda s: {
            "Scheme differs: {left} vs {right}.": "ESQUEMA: {left} != {right}",
            "Domain differs: {left} vs {right}.": "DOMINIO: {left} != {right}",
            "Different: {count} difference(s) found between {left} and {right}.": "DIF({count}): {left}/{right}",
        }.get(s, s),
    )
    assert cmp_res.identical is False
    assert cmp_res.summary.startswith("DIF(")
    assert any("ESQUEMA: https != http" in d for d in cmp_res.differences)
    assert any("DOMINIO: a.example != b.example" in d for d in cmp_res.differences)

    # Global translator remains untouched (still English identity)
    assert get_translator()("Scheme") == "Scheme"


def test_real_pt_br_catalog_translates_payloads_security_and_summaries() -> None:
    pt_br = _load_locale_translator("pt_BR")

    # 1. URL with warnings (HTTP + shortener) via injected translate
    pa_http = analyze_payload("http://bit.ly/teste")
    text_http = format_structured_summary(pa_http, translate=pt_br)
    assert "Tipo: URL" in text_http
    assert "Esquema: HTTP" in text_http
    assert "Domínio: bit.ly" in text_http
    assert "Caminho: /teste" in text_http
    assert "Avisos de segurança:" in text_http
    assert "Avisos:" in text_http
    assert "Conexão HTTP não criptografada (não é HTTPS)." in text_http
    assert "Encurtador de URL conhecido" in text_http
    for leaked in ("Scheme:", "Domain:", "Path:", "Security warnings:", "Warnings:"):
        assert leaked not in text_http

    # 2. Blocked local path via analyze_url + analyze_payload
    ua_local = analyze_url(r"C:\Windows\System32\calc.exe", translate=pt_br)
    assert ua_local.allowed_to_open is False
    assert "bloqueada por segurança" in ua_local.block_reason
    assert any("Caminho do sistema de arquivos local bloqueado." in w for w in ua_local.warnings)

    # 3. 2FA OTPAuth via use_translator global hook
    with use_translator(pt_br):
        pa_2fa = analyze_payload(
            "otpauth://totp/GitHub:dev?secret=JBSWY3DPEHPK3PXP&digits=6&period=30"
        )
        assert "Código de autenticação 2FA (TOTP)" in pa_2fa.safe_summary
        assert "Segredo oculto." in pa_2fa.safe_summary
        assert "JBSWY3DPEHPK3PXP" not in pa_2fa.safe_summary
        sum_2fa = format_structured_summary(pa_2fa, reveal_secrets=False)
        assert "Tipo: 2FA (OTPAuth)" in sum_2fa
        assert "Emissor: GitHub" in sum_2fa
        assert "Conta: dev" in sum_2fa
        assert "Oculto por segurança" in sum_2fa
        assert "JBSWY3DPEHPK3PXP" not in sum_2fa
        assert "JBSWY3DPEHPK3PXP" in format_structured_summary(pa_2fa, reveal_secrets=True)

        # 4. Pix BR Code (valid)
        pix_str = build_pix_payload(
            pix_key="pagamentos@padaria.com.br",
            merchant_name="Padaria Central",
            merchant_city="Rio",
            amount="19.90",
        )
        pa_pix = analyze_payload(pix_str)
        assert "Pix válido (Estático)" in pa_pix.safe_summary
        sum_pix = format_structured_summary(pa_pix)
        assert "Estrutura EMV válida, CRC16 verificado" in sum_pix
        assert "Tipo de Pix: Estático" in sum_pix
        assert "Recebedor: Padaria Central" in sum_pix
        assert "Valor: BRL 19.90" in sum_pix

        # 5. Plain text + full decode_image round-trip + position_label + generation summary
        gen = generate_and_render(QrSpec(content="Olá mundo acessível"), verify=True)
        gen_sum = format_generation_summary(gen)
        assert "Verificação: Verificado localmente" in gen_sum
        assert "Dimensões:" in gen_sum
        assert "Cores e contraste:" in gen_sum

        rep = decode_image(gen.png_bytes, source_label="teste.png")
        assert len(rep.items) == 1
        assert "Texto simples (" in rep.items[0].analysis.safe_summary
        assert rep.items[0].position_label == "Centro"
        assert classify_relative_position((0, 0, 20, 20), 200, 200) == "Superior esquerdo"

        # 6. Compare payloads in pt_BR
        cmp_same = compare_payloads("abc", "abc", left_label="QR 1", right_label="QR 2")
        assert cmp_same.summary.startswith("Idênticos:")

    # Exiting use_translator restores English identity cleanly
    assert analyze_payload("hello").safe_summary.startswith("Plain text (5 characters):")


def test_invalid_translator_type_raises_type_error() -> None:
    with pytest.raises(TypeError):
        set_translator(12345)  # type: ignore[arg-type]
