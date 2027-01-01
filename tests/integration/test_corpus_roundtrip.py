"""Integration tests verifying deterministic QR corpus round-trip accuracy and safety."""

from __future__ import annotations

from pathlib import Path

from globalPlugins.nvdaQrKit.core.decoder import decode_image
from globalPlugins.nvdaQrKit.core.models import QrKitError
from tools.generate_corpus import generate_corpus


def test_deterministic_corpus_meets_accuracy_and_safety_targets(tmp_path: Path) -> None:
    manifest = generate_corpus(tmp_path)
    cases = manifest["cases"]
    assert len(cases) >= 25

    degraded_total = 0
    degraded_passed = 0

    for case in cases:
        fpath = tmp_path / case["file"]
        cat = case["category"]
        expected = case["expected"]

        if case["expect_error"]:
            try:
                rep = decode_image(fpath)
            except QrKitError:
                continue  # Expected safe rejection!
            assert not rep.items, f"Adversarial case {case['file']} should not produce QRs"
            continue

        report = decode_image(fpath)
        decoded_texts = [item.raw_text for item in report.items]

        if cat == "negative":
            assert decoded_texts == [], f"Negative case {case['file']} had false positive"
            continue

        if cat == "degraded":
            degraded_total += 1
            if sorted(decoded_texts) == sorted(expected):
                degraded_passed += 1
            continue

        # 100% pass requirement for clean, rotated, size, inverted, styled, multi, exif!
        assert sorted(decoded_texts) == sorted(expected), (
            f"Corpus failure on [{cat}] {case['file']}: got {decoded_texts}, expected {expected}"
        )

        # Verify spatial position labels on multi-QR sheets
        if cat == "multi" and case["expected_positions"]:
            actual_positions = [item.position_label for item in report.items]
            assert sorted(actual_positions) == sorted(case["expected_positions"]), (
                f"Multi-QR positions mismatch on {case['file']}: {actual_positions}"
            )

    assert degraded_total >= 4
    pass_rate = degraded_passed / degraded_total
    assert pass_rate >= 0.90, f"Degraded pass rate {pass_rate:.2%} below 90% threshold"
