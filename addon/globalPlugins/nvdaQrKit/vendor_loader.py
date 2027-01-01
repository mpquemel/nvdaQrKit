# -*- coding: UTF-8 -*-
"""Isolated vendor dependency loader for NVDA QR Kit.

Loads segno, zxingcpp, and Pillow from vendor/ without polluting global
sys.path or os.environ["PATH"]. Handles graceful degradation if native
extensions cannot load on an unsupported runtime.
"""

from __future__ import annotations

import contextlib
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator, List, Optional

VENDOR_DIR = Path(__file__).resolve().parent / "vendor"
_DLL_HANDLES: List[Any] = []


@dataclass(frozen=True)
class VendorStatus:
    """Runtime status of vendored libraries."""

    segno_available: bool = False
    pillow_available: bool = False
    zxing_available: bool = False
    segno_version: str = ""
    pillow_version: str = ""
    errors: tuple[str, ...] = ()


_STATUS: Optional[VendorStatus] = None


@contextlib.contextmanager
def _isolated_vendor_path() -> Iterator[None]:
    vendor_str = str(VENDOR_DIR)
    inserted = False
    if VENDOR_DIR.is_dir() and vendor_str not in sys.path:
        sys.path.insert(0, vendor_str)
        inserted = True
    try:
        yield
    finally:
        if inserted:
            try:
                sys.path.remove(vendor_str)
            except ValueError:
                pass


def _register_dll_directories() -> None:
    if not hasattr(os, "add_dll_directory"):
        return
    for candidate in (VENDOR_DIR / "zxing_cpp.libs", VENDOR_DIR / "pillow.libs"):
        if candidate.is_dir():
            try:
                handle = os.add_dll_directory(str(candidate))
                _DLL_HANDLES.append(handle)
            except OSError:
                pass


def _validate_existing_pil(pil_mod: Any) -> bool:
    """Validate that an already-loaded PIL module supports required Pillow >= 10 APIs."""
    try:
        ver_str = str(getattr(pil_mod, "__version__", "0"))
        major = int(ver_str.split(".", 1)[0])
        if major < 10:
            return False
        from PIL import Image, ImageDraw, ImageOps  # noqa: F401

        return hasattr(Image, "MAX_IMAGE_PIXELS") and hasattr(ImageOps, "exif_transpose")
    except Exception:
        return False


def init_vendor() -> VendorStatus:
    """Initialize vendored dependencies once and return diagnostic VendorStatus."""
    global _STATUS
    if _STATUS is not None:
        return _STATUS

    errors: List[str] = []
    segno_ok = False
    pillow_ok = False
    zxing_ok = False
    segno_ver = ""
    pillow_ver = ""

    _register_dll_directories()

    with _isolated_vendor_path():
        # 1. Segno (100% pure-Python — core generation)
        try:
            import segno

            segno_ok = True
            segno_ver = str(getattr(segno, "__version__", "unknown"))
        except Exception as exc:
            errors.append(f"segno:{type(exc).__name__}")

        # 2. Pillow (defensive compatibility check if already loaded by another add-on)
        try:
            if "PIL" in sys.modules:
                existing_pil = sys.modules["PIL"]
                if _validate_existing_pil(existing_pil):
                    pillow_ok = True
                    pillow_ver = str(getattr(existing_pil, "__version__", "unknown"))
                else:
                    errors.append("PIL:incompatible_preloaded")
            else:
                import PIL
                from PIL import Image, ImageDraw, ImageOps  # noqa: F401

                pillow_ok = True
                pillow_ver = str(getattr(PIL, "__version__", "unknown"))
        except Exception as exc:
            errors.append(f"PIL:{type(exc).__name__}")

        # 3. zxing-cpp (native C++ QR decoder)
        try:
            import zxingcpp  # noqa: F401

            zxing_ok = True
        except Exception as exc:
            errors.append(f"zxingcpp:{type(exc).__name__}")

    _STATUS = VendorStatus(
        segno_available=segno_ok,
        pillow_available=pillow_ok,
        zxing_available=zxing_ok,
        segno_version=segno_ver,
        pillow_version=pillow_ver,
        errors=tuple(errors),
    )
    return _STATUS


def get_vendor_status() -> VendorStatus:
    """Return cached VendorStatus, initializing if needed."""
    return _STATUS if _STATUS is not None else init_vendor()


def cleanup_vendor() -> None:
    """Close any registered Windows DLL directory handles on plugin terminate()."""
    while _DLL_HANDLES:
        handle = _DLL_HANDLES.pop()
        try:
            handle.close()
        except Exception:
            pass
