"""Integration tests validating all 17 locales, 17 manuals, vendor hashes, and .nvda-addon ZIP build."""

from __future__ import annotations

import zipfile
from pathlib import Path

from tools import build as qrkit_build
from tools.check_i18n import REQUIRED_LANGUAGES, check_i18n


def test_all_17_locales_and_manuals_pass_i18n_audit() -> None:
    bv = qrkit_build.load_build_vars()
    qrkit_build.extract_pot(bv)
    errors = check_i18n()
    assert errors == [], f"i18n audit failed: {errors}"


def test_vendor_manifest_and_clean_addon_package_build(tmp_path: Path) -> None:
    bv = qrkit_build.load_build_vars()
    assert qrkit_build.verify_vendor_manifest() >= 100

    qrkit_build.generate_manifest(bv)
    locales = qrkit_build.compile_locales(bv)
    docs = qrkit_build.compile_docs()
    assert set(locales) == set(REQUIRED_LANGUAGES)
    assert set(docs) == set(REQUIRED_LANGUAGES)

    out_pkg = tmp_path / "nvdaQrKit-1.0.0.nvda-addon"
    pkg_path, sha256, count = qrkit_build.package_addon(bv, output_path=out_pkg)
    assert pkg_path.is_file()
    assert len(sha256) == 64
    assert count > 150

    with zipfile.ZipFile(pkg_path, "r") as zf:
        names = set(zf.namelist())
        assert "manifest.ini" in names
        assert "COPYING.txt" in names
        assert "THIRD_PARTY_LICENSES.txt" in names
        assert "installTasks.py" in names

        # Check all 17 compiled locales, translated manifests, and rendered HTML manuals
        for lang in REQUIRED_LANGUAGES:
            assert f"locale/{lang}/LC_MESSAGES/nvda.mo" in names
            assert f"locale/{lang}/manifest.ini" in names
            assert f"doc/{lang}/readme.html" in names
            # Verify Arabic manual has dir="rtl"
            if lang == "ar":
                ar_html = zf.read("doc/ar/readme.html").decode("utf-8")
                assert 'dir="rtl"' in ar_html

        # Ensure zero source .po, .pot, .md, or __pycache__ leaked into the package
        assert not any(n.endswith(".po") for n in names)
        assert not any(n.endswith(".pot") for n in names)
        assert not any(n.endswith(".md") for n in names)
        assert not any("__pycache__" in n for n in names)

        # Ensure Windows cp313/abi3 vendor binaries are present
        assert "globalPlugins/nvdaQrKit/vendor/VENDOR_MANIFEST.json" in names
        assert "globalPlugins/nvdaQrKit/vendor/zxingcpp/zxingcpp.pyd" in names
        assert any(
            n.startswith("globalPlugins/nvdaQrKit/vendor/PIL/_imaging") and n.endswith(".pyd")
            for n in names
        )
        assert any(
            n.startswith("globalPlugins/nvdaQrKit/vendor/segno/") and n.endswith(".py")
            for n in names
        )

        # Verify root manifest metadata values
        manifest_txt = zf.read("manifest.ini").decode("utf-8")
        assert "name = nvdaQrKit" in manifest_txt
        assert 'summary = "NVDA QR Kit"' in manifest_txt
        assert "version = 1.0.0" in manifest_txt
        assert "minimumNVDAVersion = 2026.1" in manifest_txt
        assert "lastTestedNVDAVersion = 2026.3.3" in manifest_txt
