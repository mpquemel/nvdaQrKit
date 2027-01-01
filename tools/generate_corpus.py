#!/usr/bin/env python3
"""Deterministic QR Code test corpus generator for NVDA QR Kit.

Generates clean, rotated, small/large, blurred, JPEG-compressed, inverted,
styled, logo-embedded, multi-QR sheet, EXIF-rotated, and adversarial/negative
images into tests/corpus/generated/ alongside manifest.json.
"""

from __future__ import annotations

import io
import json
import struct
import sys
import zlib
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = REPO_ROOT / "addon"
VENV_DEPS = REPO_ROOT / ".venv_deps"
for p in (str(ADDON_DIR), str(VENV_DEPS)):
    if p not in sys.path:
        sys.path.insert(0, p)

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

from globalPlugins.nvdaQrKit.core.models import QrSpec, StyleOptions  # noqa: E402
from globalPlugins.nvdaQrKit.core.payloads import build_pix_payload, build_wifi_payload  # noqa: E402
from globalPlugins.nvdaQrKit.core.renderer import generate_and_render  # noqa: E402

OUT_DIR = REPO_ROOT / "tests" / "corpus" / "generated"


def _make_logo_png(path: Path) -> Path:
    im = Image.new("RGBA", (128, 128), (20, 90, 180, 255))
    draw = ImageDraw.Draw(im)
    draw.ellipse((16, 16, 112, 112), fill=(255, 220, 40, 255))
    draw.rectangle((44, 44, 84, 84), fill=(20, 90, 180, 255))
    im.save(path, format="PNG")
    return path


def _make_synthetic_png_bomb(width: int, height: int) -> bytes:
    """Create a tiny valid-header PNG claiming gigantic dimensions (50,000x50,000) to test bomb guard."""
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b"IHDR" + ihdr_data) & 0xFFFFFFFF
    ihdr = struct.pack(">I", len(ihdr_data)) + b"IHDR" + ihdr_data + struct.pack(">I", ihdr_crc)
    idat_data = zlib.compress(b"\x00" * 16)
    idat_crc = zlib.crc32(b"IDAT" + idat_data) & 0xFFFFFFFF
    idat = struct.pack(">I", len(idat_data)) + b"IDAT" + idat_data + struct.pack(">I", idat_crc)
    iend_crc = zlib.crc32(b"IEND") & 0xFFFFFFFF
    iend = struct.pack(">I", 0) + b"IEND" + struct.pack(">I", iend_crc)
    return sig + ihdr + idat + iend


def generate_corpus(out_dir: Path = OUT_DIR) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    cases: List[Dict[str, Any]] = []

    logo_path = _make_logo_png(out_dir / "_sample_logo.png")

    def _save_case(
        name: str,
        category: str,
        data: bytes,
        expected: List[str],
        *,
        expect_error: bool = False,
        expected_positions: List[str] | None = None,
    ) -> None:
        fpath = out_dir / name
        fpath.write_bytes(data)
        cases.append(
            {
                "file": name,
                "category": category,
                "expected": expected,
                "expect_error": expect_error,
                "expected_positions": expected_positions or [],
            }
        )

    # 1. Clean QRs (versions 1, 5, 15, 30, 40 + UTF-8 international scripts + Pix + Wi-Fi)
    clean_specs = [
        ("clean_v1_ascii.png", QrSpec(content="HELLO NVDA", ecc="M", scale=8, version=1)),
        ("clean_v5_url.png", QrSpec(content="https://www.nvaccess.org/addonStore/nvdaQrKit?v=1", ecc="M", scale=8, version=5)),
        ("clean_v15_long.png", QrSpec(content="NVDA-QR-KIT-" * 28, ecc="M", scale=6, version=15)),
        ("clean_v30_dense.png", QrSpec(content="Dense payload test 0123456789 " * 35, ecc="L", scale=5, version=30)),
        ("clean_v40_max.png", QrSpec(content="Version 40 stress payload " * 60, ecc="L", scale=4, version=40)),
        (
            "clean_utf8_i18n.png",
            QrSpec(content="Olá! مرحبا 世界 こんにちは 안녕하세요 Привет", ecc="M", scale=8, eci=True),
        ),
        (
            "clean_pix.png",
            QrSpec(
                content=build_pix_payload(
                    pix_key="contato@exemplo.org",
                    merchant_name="Associacao Acessivel",
                    merchant_city="Sao Paulo",
                    amount="49.90",
                    txid="DOACAO2027",
                ),
                ecc="M",
                scale=8,
            ),
        ),
        (
            "clean_wifi.png",
            QrSpec(
                content=build_wifi_payload(ssid="Lab_NVDA", security="WPA", password="S3nha;Com:Escapes\\!"),
                ecc="M",
                scale=8,
            ),
        ),
    ]
    for fname, spec in clean_specs:
        res = generate_and_render(spec, verify=False)
        _save_case(fname, "clean", res.png_bytes, [spec.content])

    # 2. Rotated QRs (90, 180, 270, 15, 37 deg)
    base_rot_text = "https://example.org/rotated-qr-test"
    base_rot_png = generate_and_render(QrSpec(content=base_rot_text, ecc="M", scale=8), verify=False).png_bytes
    base_rot_im = Image.open(io.BytesIO(base_rot_png)).convert("RGB")
    for angle in (90, 180, 270, 15, 37):
        rot = base_rot_im.rotate(angle, expand=True, fillcolor=(255, 255, 255))
        buf = io.BytesIO()
        rot.save(buf, format="PNG")
        _save_case(f"rotated_{angle}.png", "rotated", buf.getvalue(), [base_rot_text])

    # Textured background rotated 22 deg
    tex = Image.new("RGB", (600, 600), (235, 232, 225))
    tdraw = ImageDraw.Draw(tex)
    for y in range(0, 600, 12):
        tdraw.line((0, y, 600, y), fill=(220, 218, 210), width=1)
    rot22 = base_rot_im.rotate(22, expand=True, fillcolor=(255, 255, 255))
    tex.paste(rot22, ((600 - rot22.width) // 2, (600 - rot22.height) // 2))
    buf = io.BytesIO()
    tex.save(buf, format="PNG")
    _save_case("rotated_textured_22.png", "rotated", buf.getvalue(), [base_rot_text])

    # 3. Small (2px, 3px) and Large (3000x3000 poster)
    for sc in (2, 3):
        txt = f"small-scale-{sc}px"
        res = generate_and_render(QrSpec(content=txt, ecc="M", scale=sc, quiet_zone=4), verify=False)
        _save_case(f"small_{sc}px.png", "size", res.png_bytes, [txt])

    poster_txt = "https://example.org/large-poster-3000px"
    poster_res = generate_and_render(QrSpec(content=poster_txt, ecc="Q", scale=20, quiet_zone=4), verify=False)
    poster_im = Image.open(io.BytesIO(poster_res.png_bytes)).resize((3000, 3000), Image.Resampling.NEAREST)
    buf = io.BytesIO()
    poster_im.save(buf, format="PNG")
    _save_case("large_poster_3000.png", "size", buf.getvalue(), [poster_txt])

    # 4. Degraded (Gaussian blur r=1, r=2; JPEG q=25, q=40)
    deg_txt = "https://example.org/degraded-qr-check"
    deg_png = generate_and_render(QrSpec(content=deg_txt, ecc="Q", scale=10), verify=False).png_bytes
    deg_im = Image.open(io.BytesIO(deg_png)).convert("RGB")
    for radius in (1, 2):
        blurred = deg_im.filter(ImageFilter.GaussianBlur(radius=radius))
        buf = io.BytesIO()
        blurred.save(buf, format="PNG")
        _save_case(f"degraded_blur_r{radius}.png", "degraded", buf.getvalue(), [deg_txt])
    for qual in (25, 40):
        buf = io.BytesIO()
        deg_im.save(buf, format="JPEG", quality=qual)
        _save_case(f"degraded_jpeg_q{qual}.jpg", "degraded", buf.getvalue(), [deg_txt])

    # 5. Inverted (dark mode: white modules on black background)
    inv_txt = "https://example.org/dark-mode-inverted"
    inv_res = generate_and_render(
        QrSpec(content=inv_txt, ecc="M", scale=8),
        StyleOptions(dark_color="#FFFFFF", light_color="#000000"),
        verify=False,
    )
    _save_case("inverted_white_on_black.png", "inverted", inv_res.png_bytes, [inv_txt])

    # 6. Styled & Logo (rounded, dots, navy-on-cream, central logos 10% and 16%)
    styled_cases = [
        (
            "styled_rounded.png",
            "https://example.org/styled-rounded",
            StyleOptions(module_shape="rounded", eye_shape="rounded"),
        ),
        (
            "styled_dots.png",
            "https://example.org/styled-dots",
            StyleOptions(module_shape="dots", eye_shape="circle"),
        ),
        (
            "styled_navy_cream.png",
            "https://example.org/styled-navy-cream",
            StyleOptions(dark_color="#001F54", light_color="#FFFDF0", module_shape="rounded", eye_shape="rounded"),
        ),
        (
            "styled_logo_10pct.png",
            "https://example.org/styled-logo-10",
            StyleOptions(module_shape="rounded", eye_shape="rounded", logo_path=str(logo_path), logo_fraction=0.10),
        ),
        (
            "styled_logo_16pct.png",
            "https://example.org/styled-logo-16",
            StyleOptions(module_shape="square", eye_shape="rounded", logo_path=str(logo_path), logo_fraction=0.16),
        ),
    ]
    for fname, txt, st in styled_cases:
        res = generate_and_render(QrSpec(content=txt, ecc="H", scale=12), st, verify=False)
        _save_case(fname, "styled", res.png_bytes, [txt])

    # 7. Multi-QR sheets (2, 4, and 6 distinct QRs with known spatial positions)
    def _make_sheet(name: str, entries: List[tuple[str, int, int, str]], canvas_size: tuple[int, int]) -> None:
        sheet = Image.new("RGB", canvas_size, (255, 255, 255))
        expected_texts: List[str] = []
        expected_pos: List[str] = []
        for payload, x, y, pos_lbl in entries:
            qr_png = generate_and_render(QrSpec(content=payload, ecc="M", scale=6, quiet_zone=4), verify=False).png_bytes
            qr_im = Image.open(io.BytesIO(qr_png)).convert("RGB")
            sheet.paste(qr_im, (x, y))
            expected_texts.append(payload)
            expected_pos.append(pos_lbl)
        buf = io.BytesIO()
        sheet.save(buf, format="PNG")
        _save_case(name, "multi", buf.getvalue(), expected_texts, expected_positions=expected_pos)

    _make_sheet(
        "multi_2.png",
        [
            ("MULTI-2-TOP-LEFT", 30, 30, "Top-left"),
            ("MULTI-2-BOTTOM-RIGHT", 620, 620, "Bottom-right"),
        ],
        (900, 900),
    )
    _make_sheet(
        "multi_4.png",
        [
            ("MULTI-4-TL", 40, 40, "Top-left"),
            ("MULTI-4-TR", 740, 40, "Top-right"),
            ("MULTI-4-BL", 40, 740, "Bottom-left"),
            ("MULTI-4-BR", 740, 740, "Bottom-right"),
        ],
        (1050, 1050),
    )
    _make_sheet(
        "multi_6.png",
        [
            ("MULTI-6-1", 40, 40, "Top-left"),
            ("MULTI-6-2", 420, 40, "Top-center"),
            ("MULTI-6-3", 800, 40, "Top-right"),
            ("MULTI-6-4", 40, 620, "Bottom-left"),
            ("MULTI-6-5", 420, 620, "Bottom-center"),
            ("MULTI-6-6", 800, 620, "Bottom-right"),
        ],
        (1100, 920),
    )

    # 8. EXIF Orientation 6 JPEG (phone camera vertical photo stored rotated)
    exif_txt = "https://example.org/exif-orientation-6"
    exif_png = generate_and_render(QrSpec(content=exif_txt, ecc="M", scale=8), verify=False).png_bytes
    exif_im = Image.open(io.BytesIO(exif_png)).convert("RGB")
    exif = exif_im.getexif()
    exif[274] = 6  # Orientation = Rotate 90 CW
    buf = io.BytesIO()
    exif_im.save(buf, format="JPEG", quality=92, exif=exif.tobytes())
    _save_case("exif_orientation_6.jpg", "exif", buf.getvalue(), [exif_txt])

    # 9. Adversarial / Negative cases
    blank = Image.new("RGB", (300, 300), (240, 240, 240))
    buf = io.BytesIO()
    blank.save(buf, format="PNG")
    _save_case("neg_no_qr.png", "negative", buf.getvalue(), [])

    tiny = Image.new("RGB", (1, 1), (0, 0, 0))
    buf = io.BytesIO()
    tiny.save(buf, format="PNG")
    _save_case("neg_1x1.png", "negative", buf.getvalue(), [])

    _save_case("neg_fake_text.png", "adversarial", b"This is not a PNG file at all!", [], expect_error=True)
    _save_case("neg_truncated.png", "adversarial", base_rot_png[:64], [], expect_error=True)
    _save_case(
        "neg_decompression_bomb_50k.png",
        "adversarial",
        _make_synthetic_png_bomb(50_000, 50_000),
        [],
        expect_error=True,
    )

    manifest = {"schema_version": 1, "case_count": len(cases), "cases": cases}
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


if __name__ == "__main__":
    m = generate_corpus()
    print(f"Generated deterministic QR corpus: {m['case_count']} cases in {OUT_DIR}")
