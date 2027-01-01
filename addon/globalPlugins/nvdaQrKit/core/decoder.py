"""Offline multi-pass QR Code decoder with decompression-bomb protection and batch scanning."""

from __future__ import annotations

import csv
import io
import json
import math
import threading
import time
import warnings
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Sequence, Tuple

from .i18n import TranslatorLike, resolve_translator
from .models import (
    BatchItemResult,
    DecodedQr,
    DecoderUnavailableError,
    DecompressionBombDetectedError,
    ImageTooLargeError,
    InvalidImageError,
    ScanReport,
)
from .payloads import analyze_payload
from .security import (
    ALLOWED_DECODE_FORMATS,
    MAX_IMAGE_PIXELS_SAFE,
    detect_image_format,
    validate_image_file_size,
)

MAX_WORKING_DIMENSION = 4096

IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff"})


def _import_pil():
    _ = resolve_translator()
    try:
        from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    except ImportError as exc:
        raise DecoderUnavailableError(
            _("Pillow image library is not available; image decoding cannot run.")
        ) from exc
    return Image, ImageEnhance, ImageFilter, ImageOps


def _import_zxingcpp():
    _ = resolve_translator()
    try:
        import zxingcpp
    except ImportError as exc:
        raise DecoderUnavailableError(
            _(
                "zxing-cpp native decoder is not available on this system. "
                "QR generation via Segno remains fully operational."
            )
        ) from exc
    return zxingcpp


def classify_relative_position(
    bbox: Tuple[int, int, int, int],
    img_width: int,
    img_height: int,
    *,
    translate: Optional[TranslatorLike] = None,
) -> str:
    """Return a concise 3x3 spatial position label for screen-reader users."""
    _ = resolve_translator(translate)
    if img_width <= 0 or img_height <= 0:
        return _("Center")
    x1, y1, x2, y2 = bbox
    cx = (x1 + x2) / 2.0 / img_width
    cy = (y1 + y2) / 2.0 / img_height

    if cy < 1.0 / 3.0:
        v = "Top"
    elif cy > 2.0 / 3.0:
        v = "Bottom"
    else:
        v = "Middle"

    if cx < 1.0 / 3.0:
        h = "left"
    elif cx > 2.0 / 3.0:
        h = "right"
    else:
        h = "center"

    labels = {
        ("Top", "left"): _("Top-left"),
        ("Top", "center"): _("Top-center"),
        ("Top", "right"): _("Top-right"),
        ("Middle", "left"): _("Middle-left"),
        ("Middle", "center"): _("Center"),
        ("Middle", "right"): _("Middle-right"),
        ("Bottom", "left"): _("Bottom-left"),
        ("Bottom", "center"): _("Bottom-center"),
        ("Bottom", "right"): _("Bottom-right"),
    }
    return labels[(v, h)]


def load_image_safely(
    source: str | Path | bytes,
    *,
    max_mb: int = 20,
    max_pixels: int = MAX_IMAGE_PIXELS_SAFE,
):
    """Safely open an image from path or bytes with size, magic-byte, bomb, and EXIF guards."""
    _ = resolve_translator()
    Image, _enh, _flt, ImageOps = _import_pil()

    if isinstance(source, (str, Path)):
        p = Path(source)
        validate_image_file_size(p, max_mb=max_mb)
        raw_bytes = p.read_bytes()
    elif isinstance(source, (bytes, bytearray)):
        raw_bytes = bytes(source)
        if not raw_bytes:
            raise InvalidImageError(_("Image data is empty."))
        limit_bytes = max(1, int(max_mb)) * 1024 * 1024
        if len(raw_bytes) > limit_bytes:
            raise ImageTooLargeError(
                _("Image data exceeds the {max_mb} MB safety limit.").format(max_mb=max_mb)
            )
    else:
        raise InvalidImageError(_("Unsupported image input type."))

    fmt = detect_image_format(raw_bytes)
    if fmt == "svg":
        raise InvalidImageError(
            _("SVG vector files cannot be decoded directly as raster images.")
        )
    if fmt not in ALLOWED_DECODE_FORMATS:
        raise InvalidImageError(_("Unsupported or corrupted image file format."))

    old_max = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = max_pixels
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            try:
                im = Image.open(io.BytesIO(raw_bytes))
                width, height = im.size
                if width * height > max_pixels:
                    raise DecompressionBombDetectedError(
                        _(
                            "Image dimensions ({width}x{height}) exceed the safe {max_pixels}-pixel limit."
                        ).format(width=width, height=height, max_pixels=f"{max_pixels:,}")
                    )
                im.load()
            except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
                raise DecompressionBombDetectedError(
                    _("Image rejected by decompression-bomb protection (dimensions too large).")
                ) from exc
            except DecompressionBombDetectedError:
                raise
            except Exception as exc:
                raise InvalidImageError(
                    _("Could not read image data: {error}").format(error=type(exc).__name__)
                ) from exc

        # Apply EXIF orientation transpose (mobile photos taken vertically)
        try:
            im = ImageOps.exif_transpose(im)
        except Exception:
            pass
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        return im
    finally:
        Image.MAX_IMAGE_PIXELS = old_max


class DecoderBackend(ABC):
    """Abstract interface allowing zxing-cpp or future backends (e.g., pyrxing) seamlessly."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Backend identifier."""

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if this backend can run in the current Python runtime."""

    @abstractmethod
    def decode_pil(
        self,
        image,
        *,
        source_label: str = "image",
        cancel_event: Optional[threading.Event] = None,
    ) -> ScanReport:
        """Decode all QR codes present in a loaded PIL Image."""


class ZxingCppBackend(DecoderBackend):
    """Multi-pass offline QR decoder powered by zxing-cpp."""

    @property
    def name(self) -> str:
        return "zxing-cpp"

    def is_available(self) -> bool:
        try:
            _import_zxingcpp()
            _import_pil()
            return True
        except DecoderUnavailableError:
            return False

    def _run_zxing(
        self,
        zxingcpp,
        im,
        *,
        binarizer_name: str = "LocalAverage",
        try_denoise: bool = False,
    ) -> list:
        kwargs = {
            "formats": zxingcpp.BarcodeFormat.QRCode,
            "try_rotate": True,
            "try_downscale": True,
            "try_invert": True,
        }
        if hasattr(zxingcpp, "TextMode") and hasattr(zxingcpp.TextMode, "Plain"):
            kwargs["text_mode"] = zxingcpp.TextMode.Plain
        if hasattr(zxingcpp, "Binarizer") and hasattr(zxingcpp.Binarizer, binarizer_name):
            kwargs["binarizer"] = getattr(zxingcpp.Binarizer, binarizer_name)
        if try_denoise:
            try:
                return list(zxingcpp.read_barcodes(im, try_denoise=True, **kwargs))
            except TypeError:
                pass
        return list(zxingcpp.read_barcodes(im, **kwargs))

    def _extract_bbox(self, barcode, scale_back: float) -> Tuple[int, int, int, int]:
        pos = getattr(barcode, "position", None)
        if pos is None:
            return (0, 0, 0, 0)
        xs = [pos.top_left.x, pos.top_right.x, pos.bottom_right.x, pos.bottom_left.x]
        ys = [pos.top_left.y, pos.top_right.y, pos.bottom_right.y, pos.bottom_left.y]
        return (
            int(round(min(xs) * scale_back)),
            int(round(min(ys) * scale_back)),
            int(round(max(xs) * scale_back)),
            int(round(max(ys) * scale_back)),
        )

    def _deduplicate(self, raw_items: List[Tuple[object, float]]) -> List[Tuple[object, float]]:
        """Deduplicate identical payloads located at essentially the same coordinates."""
        kept: List[Tuple[object, float, Tuple[int, int, int, int], str]] = []
        for bc, scale_back in raw_items:
            if not getattr(bc, "valid", True):
                continue
            text = _extract_barcode_text(bc)
            bbox = self._extract_bbox(bc, scale_back)
            cx = (bbox[0] + bbox[2]) / 2.0
            cy = (bbox[1] + bbox[3]) / 2.0
            diag = max(10.0, math.hypot(bbox[2] - bbox[0], bbox[3] - bbox[1]))
            duplicate = False
            for _, _, k_bbox, k_text in kept:
                if k_text == text:
                    kcx = (k_bbox[0] + k_bbox[2]) / 2.0
                    kcy = (k_bbox[1] + k_bbox[3]) / 2.0
                    if math.hypot(cx - kcx, cy - kcy) < diag * 0.35:
                        duplicate = True
                        break
            if not duplicate:
                kept.append((bc, scale_back, bbox, text))
        return [(bc, sb) for bc, sb, _, _ in kept]

    def decode_pil(
        self,
        image,
        *,
        source_label: str = "image",
        cancel_event: Optional[threading.Event] = None,
    ) -> ScanReport:
        t0 = time.perf_counter()
        Image, ImageEnhance, ImageFilter, ImageOps = _import_pil()
        zxingcpp = _import_zxingcpp()

        orig_w, orig_h = image.size
        if orig_w < 10 or orig_h < 10:
            elapsed = int((time.perf_counter() - t0) * 1000)
            return ScanReport(
                source_label=source_label,
                image_width=orig_w,
                image_height=orig_h,
                elapsed_ms=elapsed,
                items=(),
                pass_used="skipped-too-small",
            )

        work_im = image
        scale_back = 1.0
        max_side = max(orig_w, orig_h)
        if max_side > MAX_WORKING_DIMENSION:
            factor = MAX_WORKING_DIMENSION / float(max_side)
            new_w = max(1, int(round(orig_w * factor)))
            new_h = max(1, int(round(orig_h * factor)))
            work_im = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
            scale_back = orig_w / float(new_w)

        found: List[Tuple[object, float]] = []
        pass_used = "pass1-fast"

        # Pass 1: Fast native scan (LocalAverage, rotate, downscale, invert)
        if cancel_event and cancel_event.is_set():
            return _cancelled_report(source_label, orig_w, orig_h, t0)
        res1 = self._run_zxing(zxingcpp, work_im, binarizer_name="LocalAverage")
        if res1:
            found.extend((bc, scale_back) for bc in res1)

        # Pass 2: Grayscale autocontrast + GlobalHistogram + denoise
        if not found:
            if cancel_event and cancel_event.is_set():
                return _cancelled_report(source_label, orig_w, orig_h, t0)
            pass_used = "pass2-autocontrast"
            gray = ImageOps.autocontrast(work_im.convert("L"), cutoff=1)
            res2 = self._run_zxing(zxingcpp, gray, binarizer_name="LocalAverage", try_denoise=True)
            if not res2:
                res2 = self._run_zxing(
                    zxingcpp, gray, binarizer_name="GlobalHistogram", try_denoise=True
                )
            if res2:
                found.extend((bc, scale_back) for bc in res2)

        # Pass 3: Upscale small images (e.g., 2 px/module QR codes)
        if not found and max(work_im.size) < 420:
            if cancel_event and cancel_event.is_set():
                return _cancelled_report(source_label, orig_w, orig_h, t0)
            pass_used = "pass3-upscale"
            up_factor = 3
            up = work_im.convert("L").resize(
                (work_im.width * up_factor, work_im.height * up_factor),
                Image.Resampling.NEAREST,
            )
            res3 = self._run_zxing(zxingcpp, up, binarizer_name="LocalAverage")
            if res3:
                found.extend((bc, scale_back / up_factor) for bc in res3)

        # Pass 4: Sharpening + high contrast recovery for blurred/compressed photos
        if not found:
            if cancel_event and cancel_event.is_set():
                return _cancelled_report(source_label, orig_w, orig_h, t0)
            pass_used = "pass4-sharpen"
            sharp = ImageOps.autocontrast(work_im.convert("L"), cutoff=2)
            sharp = sharp.filter(ImageFilter.UnsharpMask(radius=2, percent=180, threshold=2))
            sharp = ImageEnhance.Contrast(sharp).enhance(1.5)
            res4 = self._run_zxing(zxingcpp, sharp, binarizer_name="LocalAverage", try_denoise=True)
            if not res4:
                res4 = self._run_zxing(
                    zxingcpp, sharp, binarizer_name="GlobalHistogram", try_denoise=True
                )
            if res4:
                found.extend((bc, scale_back) for bc in res4)

        deduped = self._deduplicate(found)
        # Sort deterministically top-to-bottom, left-to-right
        enriched: List[Tuple[Tuple[int, int, int, int], object]] = [
            (self._extract_bbox(bc, sb), bc) for bc, sb in deduped
        ]
        enriched.sort(key=lambda pair: (pair[0][1] // 40, pair[0][0]))

        decoded_items: List[DecodedQr] = []
        for idx, (bbox, bc) in enumerate(enriched, start=1):
            raw_text = _extract_barcode_text(bc)
            raw_bytes = bytes(getattr(bc, "bytes", b"") or b"")
            ec_level = str(getattr(bc, "ec_level", "") or "")
            # zxing-cpp 3.x uses Barcode.rotation (orientation is deprecated)
            rotation = int(getattr(bc, "rotation", 0) or 0)
            fmt_name = str(getattr(bc, "format", "QRCode"))
            pos_label = classify_relative_position(bbox, orig_w, orig_h)
            analysis = analyze_payload(raw_text)
            decoded_items.append(
                DecodedQr(
                    index=idx,
                    raw_text=raw_text,
                    raw_bytes=raw_bytes,
                    format_name=fmt_name,
                    ec_level=ec_level,
                    rotation=rotation,
                    position_label=pos_label,
                    bbox=bbox,
                    analysis=analysis,
                )
            )

        elapsed = int((time.perf_counter() - t0) * 1000)
        return ScanReport(
            source_label=source_label,
            image_width=orig_w,
            image_height=orig_h,
            elapsed_ms=elapsed,
            items=tuple(decoded_items),
            pass_used=pass_used if decoded_items else "none",
        )


def _extract_barcode_text(bc: object) -> str:
    text = getattr(bc, "text", None)
    if isinstance(text, str) and text:
        return text
    raw_bytes = getattr(bc, "bytes", b"")
    if isinstance(raw_bytes, (bytes, bytearray)) and raw_bytes:
        return bytes(raw_bytes).decode("utf-8", errors="replace")
    return ""


def _cancelled_report(source_label: str, w: int, h: int, t0: float) -> ScanReport:
    _ = resolve_translator()
    return ScanReport(
        source_label=source_label,
        image_width=w,
        image_height=h,
        elapsed_ms=int((time.perf_counter() - t0) * 1000),
        items=(),
        pass_used="cancelled",
        error=_("Operation cancelled."),
    )


DEFAULT_BACKEND: DecoderBackend = ZxingCppBackend()


def decode_image(
    source: str | Path | bytes,
    *,
    source_label: Optional[str] = None,
    max_mb: int = 20,
    backend: Optional[DecoderBackend] = None,
    cancel_event: Optional[threading.Event] = None,
) -> ScanReport:
    """Decode QR codes from a file path or raw raster image bytes."""
    active_backend = backend or DEFAULT_BACKEND
    label = source_label or (Path(source).name if isinstance(source, (str, Path)) else "clipboard")
    im = load_image_safely(source, max_mb=max_mb)
    return active_backend.decode_pil(im, source_label=label, cancel_event=cancel_event)


def decode_pil_image(
    image,
    *,
    source_label: str = "screen",
    backend: Optional[DecoderBackend] = None,
    cancel_event: Optional[threading.Event] = None,
) -> ScanReport:
    """Decode QR codes directly from an in-memory PIL Image (e.g., screen/window capture)."""
    active_backend = backend or DEFAULT_BACKEND
    return active_backend.decode_pil(image, source_label=source_label, cancel_event=cancel_event)


def collect_batch_image_files(paths: Sequence[str | Path], recursive: bool = False) -> List[Path]:
    """Expand a mix of image files and directories into a sorted list of candidate image paths."""
    collected: List[Path] = []
    seen: set[Path] = set()
    for raw in paths:
        p = Path(raw)
        if p.is_file():
            if p.suffix.lower() in IMAGE_EXTENSIONS and p.resolve() not in seen:
                seen.add(p.resolve())
                collected.append(p)
        elif p.is_dir():
            iterator = p.rglob("*") if recursive else p.glob("*")
            for child in sorted(iterator):
                if child.is_file() and child.suffix.lower() in IMAGE_EXTENSIONS:
                    res = child.resolve()
                    if res not in seen:
                        seen.add(res)
                        collected.append(child)
    return collected


def scan_batch(
    paths: Sequence[str | Path],
    *,
    recursive: bool = False,
    max_mb: int = 20,
    backend: Optional[DecoderBackend] = None,
    cancel_event: Optional[threading.Event] = None,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> List[BatchItemResult]:
    """Decode multiple image files or folders sequentially inside a worker thread."""
    files = collect_batch_image_files(paths, recursive=recursive)
    results: List[BatchItemResult] = []
    total = len(files)
    for idx, file_path in enumerate(files, start=1):
        if cancel_event and cancel_event.is_set():
            break
        if progress_callback:
            progress_callback(idx, total, file_path.name)
        try:
            report = decode_image(
                file_path,
                source_label=file_path.name,
                max_mb=max_mb,
                backend=backend,
                cancel_event=cancel_event,
            )
        except Exception as exc:
            report = ScanReport(
                source_label=file_path.name,
                image_width=0,
                image_height=0,
                elapsed_ms=0,
                items=(),
                error=str(exc),
            )
        results.append(
            BatchItemResult(
                file_path=str(file_path),
                file_name=file_path.name,
                report=report,
            )
        )
    return results


def export_batch_txt(results: Iterable[BatchItemResult], mask_sensitive: bool = True) -> str:
    """Export batch scan results as clean plain text."""
    lines: List[str] = ["NVDA QR Kit — Batch Scan Report", "=" * 40]
    for item in results:
        lines.append(f"\nFile: {item.file_name}")
        if item.report.error:
            lines.append(f"  Error: {item.report.error}")
            continue
        if not item.report.items:
            lines.append("  No QR codes found.")
            continue
        for qr in item.report.items:
            payload = qr.analysis.masked_raw_text if mask_sensitive else qr.raw_text
            lines.append(
                f"  QR #{qr.index} [{qr.analysis.kind.upper()} | {qr.position_label} | {qr.analysis.security_status}]"
            )
            lines.append(f"    Summary: {qr.analysis.safe_summary}")
            lines.append(f"    Payload: {payload}")
    return "\n".join(lines) + "\n"


def export_batch_csv(results: Iterable[BatchItemResult], mask_sensitive: bool = True) -> str:
    """Export batch scan results as UTF-8 CSV."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        ["file_name", "qr_index", "type", "position", "security_status", "summary", "payload", "error"]
    )
    for item in results:
        if item.report.error:
            writer.writerow([item.file_name, "", "", "", "", "", "", item.report.error])
            continue
        if not item.report.items:
            writer.writerow([item.file_name, 0, "", "", "", "No QR codes found", "", ""])
            continue
        for qr in item.report.items:
            payload = qr.analysis.masked_raw_text if mask_sensitive else qr.raw_text
            writer.writerow(
                [
                    item.file_name,
                    qr.index,
                    qr.analysis.kind,
                    qr.position_label,
                    qr.analysis.security_status,
                    qr.analysis.safe_summary,
                    payload,
                    "",
                ]
            )
    return buf.getvalue()


def export_batch_json(results: Iterable[BatchItemResult], mask_sensitive: bool = True) -> str:
    """Export batch scan results as structured JSON."""
    payload_list = []
    for item in results:
        entry = {
            "file_name": item.file_name,
            "image_width": item.report.image_width,
            "image_height": item.report.image_height,
            "elapsed_ms": item.report.elapsed_ms,
            "error": item.report.error,
            "items": [
                {
                    "index": qr.index,
                    "type": qr.analysis.kind,
                    "position": qr.position_label,
                    "security_status": qr.analysis.security_status,
                    "summary": qr.analysis.safe_summary,
                    "payload": qr.analysis.masked_raw_text if mask_sensitive else qr.raw_text,
                    "ec_level": qr.ec_level,
                    "rotation": qr.rotation,
                }
                for qr in item.report.items
            ],
        }
        payload_list.append(entry)
    return json.dumps({"schema_version": 1, "results": payload_list}, indent=2, ensure_ascii=False) + "\n"
