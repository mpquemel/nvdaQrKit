#!/usr/bin/env python3
"""Reproducible vendor wheel downloader and verifier for NVDA QR Kit.

Downloads pinned Windows cp313/abi3/pure-Python wheels from PyPI, verifies exact
SHA-256 digests, extracts runtime packages into
addon/globalPlugins/nvdaQrKit/vendor/, trims non-runtime bloat (type stubs,
tests) while preserving license files, and writes VENDOR_MANIFEST.json.

This tool is ONLY run at build/packaging time on the developer machine; the
add-on runtime itself is 100% offline.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
VENDOR_DIR = REPO_ROOT / "addon" / "globalPlugins" / "nvdaQrKit" / "vendor"
MANIFEST_PATH = VENDOR_DIR / "VENDOR_MANIFEST.json"


@dataclass(frozen=True)
class PinnedWheel:
    package: str
    version: str
    license_name: str
    wheel_filename: str
    sha256: str
    platform: str
    python_version: str
    top_level_packages: tuple[str, ...]
    # Optional extra package/module filters to trim unnecessary optional plugins
    prune_patterns: tuple[str, ...] = ()


# Pinned wheels compatible with NVDA 2026.1+ (Python 3.13, win_amd64).
# zxing-cpp uses cp312-abi3-win_amd64 which is ABI-compatible with Python 3.12, 3.13, and 3.14+.
PINNED_WHEELS: tuple[PinnedWheel, ...] = (
    PinnedWheel(
        package="segno",
        version="1.6.6",
        license_name="BSD-3-Clause",
        wheel_filename="segno-1.6.6-py3-none-any.whl",
        sha256="28c7d081ed0cf935e0411293a465efd4d500704072cdb039778a2ab8736190c7",
        platform="win_amd64",
        python_version="3.13",
        top_level_packages=("segno",),
    ),
    PinnedWheel(
        package="zxing-cpp",
        version="3.2.3",
        license_name="Apache-2.0",
        wheel_filename="zxing_cpp-3.2.3-cp312-abi3-win_amd64.whl",
        sha256="7b80a825bd22358c9d087626cbe31c107163a23be4324192525704983cd7bab9",
        platform="win_amd64",
        python_version="3.13",
        top_level_packages=("zxingcpp", "zxing_cpp.libs"),
    ),
    PinnedWheel(
        package="Pillow",
        version="13.0.0",
        license_name="MIT-CMU",
        wheel_filename="pillow-13.0.0-cp313-cp313-win_amd64.whl",
        sha256="9dda0788a9932776a75d8bcc020076edc308ce2508b51f6739a45e3158b3fc42",
        platform="win_amd64",
        python_version="3.13",
        top_level_packages=("PIL",),
        prune_patterns=(
            "PIL/_avif*",
            "PIL/AvifImagePlugin.py",
            "PIL/_imagingtk*",
            "PIL/ImageTk.py",
            "PIL/ImageQt.py",
        ),
    ),
)

SKIP_SUFFIXES = {".pyi", ".pyc", ".pyo"}
SKIP_DIR_NAMES = {"__pycache__", "tests", "test"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _should_skip_member(name: str, wheel: PinnedWheel) -> bool:
    parts = Path(name).parts
    if any(p in SKIP_DIR_NAMES for p in parts):
        return True
    if any(p.endswith(".data") for p in parts):
        return True
    if name.endswith("/"):
        return True
    # Keep license files from *.dist-info, skip bulky RECORD/WHEEL/etc.
    if any(p.endswith(".dist-info") for p in parts):
        lower = name.lower()
        return not (
            "license" in lower
            or "copying" in lower
            or "notice" in lower
            or lower.endswith("/metadata")
        )
    if Path(name).suffix.lower() in SKIP_SUFFIXES:
        return True
    for pat in wheel.prune_patterns:
        if Path(name).match(pat):
            return True
    return False


def download_wheel(wheel: PinnedWheel, dest_dir: Path) -> Path:
    cmd = [
        sys.executable,
        "-m",
        "pip",
        "download",
        "--no-deps",
        "--only-binary=:all:",
        "--platform",
        wheel.platform,
        "--python-version",
        wheel.python_version,
        "--dest",
        str(dest_dir),
        f"{wheel.package}=={wheel.version}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(
            f"pip download failed for {wheel.package}=={wheel.version}:\n{res.stderr}"
        )
    matches = list(dest_dir.glob(f"{wheel.wheel_filename}"))
    if not matches:
        matches = list(dest_dir.glob("*.whl"))
    if not matches:
        raise FileNotFoundError(f"No wheel downloaded for {wheel.package}=={wheel.version}")
    whl = matches[0]
    if whl.name != wheel.wheel_filename:
        print(f"[warn] Expected wheel {wheel.wheel_filename}, got {whl.name}")
    return whl


def sync_vendor(verify_only: bool = False) -> int:
    if verify_only:
        return verify_vendor()

    if VENDOR_DIR.exists():
        shutil.rmtree(VENDOR_DIR)
    VENDOR_DIR.mkdir(parents=True, exist_ok=True)

    manifest_packages: List[Dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="qrkit_wheels_") as tmp_str:
        tmp_dir = Path(tmp_str)
        for wheel in PINNED_WHEELS:
            pkg_tmp = tmp_dir / wheel.package
            pkg_tmp.mkdir(parents=True, exist_ok=True)
            whl_path = download_wheel(wheel, pkg_tmp)
            whl_sha256 = sha256_file(whl_path)
            if wheel.sha256 and whl_sha256 != wheel.sha256:
                raise ValueError(
                    f"SHA-256 mismatch for {whl_path.name}: expected {wheel.sha256}, got {whl_sha256}"
                )

            extracted_files: Dict[str, str] = {}
            with zipfile.ZipFile(whl_path, "r") as zf:
                for member in sorted(zf.namelist()):
                    if _should_skip_member(member, wheel):
                        continue
                    target = VENDOR_DIR / member
                    # Prevent Zip Slip
                    resolved = target.resolve()
                    if not str(resolved).startswith(str(VENDOR_DIR.resolve())):
                        raise ValueError(f"Unsafe wheel path: {member}")
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(member, "r") as src, target.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
                    extracted_files[member] = sha256_file(target)

            total_bytes = sum((VENDOR_DIR / rel).stat().st_size for rel in extracted_files)
            print(
                f"Synced {wheel.package} {wheel.version} ({whl_path.name}): "
                f"{len(extracted_files)} files, {total_bytes / 1024:.1f} KB, sha256={whl_sha256[:16]}..."
            )
            manifest_packages.append(
                {
                    "package": wheel.package,
                    "version": wheel.version,
                    "license": wheel.license_name,
                    "wheel_filename": whl_path.name,
                    "wheel_sha256": whl_sha256,
                    "target_platform": wheel.platform,
                    "target_python": wheel.python_version,
                    "file_count": len(extracted_files),
                    "total_bytes": total_bytes,
                    "files": extracted_files,
                }
            )

    manifest = {
        "schema_version": 1,
        "addon_name": "nvdaQrKit",
        "target_nvda": "2026.1+",
        "target_abi": "cp313-win_amd64",
        "packages": manifest_packages,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {MANIFEST_PATH.relative_to(REPO_ROOT)}")
    return 0


def verify_vendor() -> int:
    if not MANIFEST_PATH.is_file():
        print("ERROR: VENDOR_MANIFEST.json missing. Run tools/vendor_sync.py first.")
        return 1
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    total_checked = 0
    for pkg in data.get("packages", []):
        for rel, expected_sha in pkg.get("files", {}).items():
            full = VENDOR_DIR / rel
            if not full.is_file():
                print(f"ERROR: missing vendored file: {rel}")
                return 1
            actual = sha256_file(full)
            if actual != expected_sha:
                print(f"ERROR: SHA-256 mismatch for {rel}: expected {expected_sha}, got {actual}")
                return 1
            total_checked += 1
    print(f"Verified {total_checked} vendored files against VENDOR_MANIFEST.json: OK")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync and verify vendored Windows dependencies.")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify existing vendor/ files against VENDOR_MANIFEST.json without downloading.",
    )
    args = parser.parse_args()
    return sync_vendor(verify_only=args.verify)


if __name__ == "__main__":
    raise SystemExit(main())
