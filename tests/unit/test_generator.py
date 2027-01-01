"""Unit tests for core/generator.py (Segno matrix, capacity, UTF-8, PNG, SVG, text, Braille)."""

from __future__ import annotations

import xml.etree.ElementTree as ET

import pytest

from globalPlugins.nvdaQrKit.core.decoder import decode_image
from globalPlugins.nvdaQrKit.core.generator import (
    MAX_BYTES_BY_ECC,
    estimate_byte_capacity,
    export_segno_png,
    export_svg,
    export_unicode_braille,
    export_unicode_text,
    make_qr_matrix,
)
from globalPlugins.nvdaQrKit.core.models import (
    CapacityExceededError,
    EmptyContentError,
    QrKitError,
    QrSpec,
)


def test_empty_content_raises_friendly_error() -> None:
    with pytest.raises(EmptyContentError):
        make_qr_matrix(QrSpec(content=""))


@pytest.mark.parametrize("ecc", ["L", "M", "Q", "H"])
def test_all_ecc_levels_and_capacity_overflow(ecc: str) -> None:
    qr, info = make_qr_matrix(QrSpec(content="NVDA QR Kit test", ecc=ecc))  # type: ignore[arg-type]
    assert info.ecc == ecc
    assert 1 <= info.version <= 40
    assert info.module_count == 17 + 4 * info.version

    max_b = MAX_BYTES_BY_ECC[ecc]  # type: ignore[index]
    overflow_text = "é" * (max_b + 5)  # multi-byte UTF-8 guaranteed above byte limit
    with pytest.raises(CapacityExceededError) as exc_info:
        make_qr_matrix(QrSpec(content=overflow_text, ecc=ecc))  # type: ignore[arg-type]
    assert exc_info.value.max_bytes == max_b
    assert exc_info.value.byte_length > max_b


def test_fixed_versions_1_to_40() -> None:
    for version in (1, 5, 10, 20, 40):
        _, info = make_qr_matrix(QrSpec(content="HELLO NVDA", ecc="M", version=version))
        assert info.version == version
        assert info.module_count == 17 + 4 * version

    # Oversized payload for fixed version 1 raises CapacityExceededError with helpful message
    with pytest.raises(CapacityExceededError, match="version 1"):
        make_qr_matrix(QrSpec(content="Too long for version 1 ECC M!", ecc="M", version=1))


def test_international_utf8_scripts_roundtrip() -> None:
    # Covers Latin accents, Arabic, Cyrillic, Japanese, Korean, Simplified & Traditional Chinese, Turkish, Polish
    text = (
        "Português çãõ | العربية مرحبا | Русский привет | 日本語テスト | "
        "한국어 | 简体中文 | 繁體中文 | Türkçe şğü | Polski łź"
    )
    qr, info = make_qr_matrix(QrSpec(content=text, ecc="M", scale=8, eci=True))
    png = export_segno_png(qr, scale=8, quiet_zone=4)
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    report = decode_image(png)
    assert len(report.items) == 1
    assert report.items[0].raw_text == text
    assert info.print_cm_300dpi > 0
    assert info.recommended_distance_cm > info.print_cm_300dpi


@pytest.mark.parametrize("module_shape", ["square", "rounded", "dots", "diamond"])
@pytest.mark.parametrize("eye_shape", ["square", "rounded", "circle"])
def test_svg_well_formed_xml_with_accessibility_tags(module_shape: str, eye_shape: str) -> None:
    qr, _ = make_qr_matrix(QrSpec(content="https://example.org", ecc="Q"))
    svg = export_svg(
        qr.matrix,
        scale=10,
        quiet_zone=4,
        module_shape=module_shape,  # type: ignore[arg-type]
        eye_shape=eye_shape,  # type: ignore[arg-type]
        title="Sample QR",
        description="Accessible vector QR",
    )
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg")
    assert root.attrib.get("role") == "img"
    titles = [el.text for el in root if el.tag.endswith("title")]
    descs = [el.text for el in root if el.tag.endswith("desc")]
    assert titles == ["Sample QR"]
    assert descs == ["Accessible vector QR"]


def test_unicode_text_and_braille_exports() -> None:
    qr, _ = make_qr_matrix(QrSpec(content="Braille QR", ecc="M"))
    txt = export_unicode_text(qr.matrix, quiet_zone=1)
    assert any(ch in txt for ch in ("█", "▀", "▄"))
    braille = export_unicode_braille(qr.matrix, quiet_zone=1)
    non_nl = [ch for ch in braille if ch != "\n"]
    assert non_nl
    assert all(0x2800 <= ord(ch) <= 0x28FF for ch in non_nl)


def test_estimate_byte_capacity_and_invalid_params() -> None:
    used, limit = estimate_byte_capacity("ação", "M")
    assert used == 6
    assert limit == 2331
    with pytest.raises(QrKitError):
        make_qr_matrix(QrSpec(content="abc", scale=0))
    with pytest.raises(QrKitError):
        make_qr_matrix(QrSpec(content="abc", version=41))
