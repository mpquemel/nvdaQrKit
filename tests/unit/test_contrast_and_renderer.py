"""Unit tests for core/contrast.py, core/presets.py, and core/renderer.py."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from globalPlugins.nvdaQrKit.core.contrast import contrast_ratio, evaluate_contrast, normalize_hex_color
from globalPlugins.nvdaQrKit.core.models import (
    LogoTooLargeError,
    QrKitError,
    QrSpec,
    StyleOptions,
    UnsupportedLogoFormatError,
)
from globalPlugins.nvdaQrKit.core.presets import BUILTIN_PRESETS, get_preset, style_from_preset
from globalPlugins.nvdaQrKit.core.renderer import format_generation_summary, generate_and_render


def _create_raster_logo(path: Path) -> Path:
    im = Image.new("RGBA", (96, 96), (10, 80, 170, 255))
    d = ImageDraw.Draw(im)
    d.ellipse((14, 14, 82, 82), fill=(255, 255, 255, 255))
    im.save(path, format="PNG")
    return path


def test_wcag_contrast_ratios_and_inversion() -> None:
    assert normalize_hex_color("#000") == "#000000"
    assert normalize_hex_color("white") == "#FFFFFF"
    assert contrast_ratio("#000000", "#FFFFFF") == pytest.approx(21.0, abs=0.01)

    rep_ok = evaluate_contrast("#000000", "#FFFFFF")
    assert rep_ok.passes_aa and rep_ok.passes_aaa and not rep_ok.is_inverted
    assert rep_ok.rating == "excellent"

    rep_low = evaluate_contrast("#BBBBBB", "#FFFFFF")
    assert not rep_low.passes_aa
    assert rep_low.ratio < 3.0
    assert any("Low contrast" in w for w in rep_low.warnings)

    rep_inv = evaluate_contrast("#FFFF00", "#000000")
    assert rep_inv.is_inverted
    assert rep_inv.passes_aaa
    assert any("Inverted polarity" in w for w in rep_inv.warnings)

    with pytest.raises(QrKitError):
        normalize_hex_color("not-a-color")


@pytest.mark.parametrize("module_shape", ["square", "rounded", "dots", "diamond"])
@pytest.mark.parametrize("eye_shape", ["square", "rounded", "circle"])
def test_styled_render_passes_local_roundtrip_verification(module_shape: str, eye_shape: str) -> None:
    payload = f"https://example.org/style/{module_shape}/{eye_shape}"
    res = generate_and_render(
        QrSpec(content=payload, ecc="M", scale=10),
        StyleOptions(module_shape=module_shape, eye_shape=eye_shape),  # type: ignore[arg-type]
        verify=True,
    )
    assert res.verified is True
    assert res.verification_match is True
    summary = format_generation_summary(res)
    assert "Verified locally" in summary
    assert "21.00:1" in summary


def test_central_logo_promotes_ecc_to_h_and_verifies(tmp_path: Path) -> None:
    logo = _create_raster_logo(tmp_path / "logo.png")
    res = generate_and_render(
        QrSpec(content="https://example.org/with-safe-logo", ecc="L", scale=12),
        StyleOptions(
            dark_color="#001F54",
            light_color="#FFFFFF",
            module_shape="rounded",
            eye_shape="rounded",
            logo_path=str(logo),
            logo_fraction=0.14,
        ),
        verify=True,
    )
    assert res.matrix_info.ecc == "H"
    assert any("raised to H" in w for w in res.warnings)
    assert 0 < res.logo_coverage_pct <= 22.0
    assert res.verification_match is True
    summary = format_generation_summary(res)
    assert "Central logo" in summary


def test_central_logo_over_22_percent_blocked(tmp_path: Path) -> None:
    logo = _create_raster_logo(tmp_path / "logo.png")
    with pytest.raises(LogoTooLargeError):
        generate_and_render(
            QrSpec(content="https://example.org/too-big-logo", ecc="H", scale=12),
            StyleOptions(logo_path=str(logo), logo_fraction=0.28),
            verify=True,
        )


def test_svg_logo_strictly_rejected(tmp_path: Path) -> None:
    svg_logo = tmp_path / "evil.svg"
    svg_logo.write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', encoding="utf-8")
    with pytest.raises(UnsupportedLogoFormatError):
        generate_and_render(
            QrSpec(content="https://example.org", ecc="H", scale=10),
            StyleOptions(logo_path=str(svg_logo), logo_fraction=0.14),
            verify=True,
        )


def test_low_contrast_triggers_failed_verification_warning() -> None:
    # Identical white-on-white fails local verification cleanly without crashing
    res = generate_and_render(
        QrSpec(content="invisible test", ecc="M", scale=8),
        StyleOptions(dark_color="#FFFFFF", light_color="#FFFFFF"),
        verify=True,
    )
    assert res.verified is True
    assert res.verification_match is False
    assert any("Verification FAILED" in w for w in res.warnings)
    assert any("Low contrast" in w for w in res.warnings)


def test_all_builtin_presets_generate_and_verify() -> None:
    for preset in BUILTIN_PRESETS:
        fetched = get_preset(preset.id)
        assert fetched.id == preset.id
        res = generate_and_render(
            QrSpec(content=f"Preset {preset.id}", ecc=preset.ecc, scale=preset.scale, quiet_zone=preset.quiet_zone),
            style_from_preset(preset),
            verify=True,
        )
        assert res.verification_match is True
