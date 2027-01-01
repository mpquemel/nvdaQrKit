"""Pure-Python QR Code matrix generation and PNG/SVG/Text/Braille export via Segno."""

from __future__ import annotations

import html
import io
from typing import Dict, List, Optional, Sequence, Tuple

from .contrast import normalize_hex_color
from .i18n import resolve_translator
from .models import (
    CapacityExceededError,
    EccLevel,
    EmptyContentError,
    EyeShape,
    ModuleShape,
    QrKitError,
    QrMatrixInfo,
    QrSpec,
)

# ISO/IEC 18004 maximum byte-mode payload capacities for QR Version 40
MAX_BYTES_BY_ECC: Dict[EccLevel, int] = {
    "L": 2953,
    "M": 2331,
    "Q": 1663,
    "H": 1273,
}


def _import_segno():
    _ = resolve_translator()
    try:
        import segno
    except ImportError as exc:
        raise QrKitError(
            _("The Segno QR generation library is not available in vendor/.")
        ) from exc
    return segno


def estimate_byte_capacity(content: str, ecc: EccLevel = "M") -> Tuple[int, int]:
    """Return (utf8_byte_length, max_bytes_for_ecc) for quick live UI status announcements."""
    byte_len = len((content or "").encode("utf-8"))
    max_len = MAX_BYTES_BY_ECC.get(ecc, MAX_BYTES_BY_ECC["M"])
    return byte_len, max_len


def is_finder_pattern_module(row: int, col: int, size: int) -> bool:
    """Return True if (row, col) belongs to one of the three 7x7 QR finder eyes."""
    if row < 7 and col < 7:
        return True
    if row < 7 and col >= size - 7:
        return True
    if row >= size - 7 and col < 7:
        return True
    return False


def make_qr_matrix(spec: QrSpec):
    """Build a standard ISO/IEC 18004 QR Code (versions 1..40, never Micro QR) using Segno."""
    _ = resolve_translator()
    if not spec.content:
        raise EmptyContentError(_("Cannot generate a QR Code from empty text."))

    ecc = spec.ecc.upper()
    if ecc not in MAX_BYTES_BY_ECC:
        raise QrKitError(_("Invalid error correction level: {ecc}").format(ecc=spec.ecc))
    if spec.scale < 1 or spec.scale > 64:
        raise QrKitError(_("Scale must be between 1 and 64 pixels per module."))
    if spec.quiet_zone < 0 or spec.quiet_zone > 32:
        raise QrKitError(_("Quiet zone must be between 0 and 32 modules."))
    if spec.version is not None and not (1 <= spec.version <= 40):
        raise QrKitError(_("Fixed QR version must be between 1 and 40."))

    byte_len = len(spec.content.encode("utf-8"))
    max_bytes = MAX_BYTES_BY_ECC[ecc]  # type: ignore[index]

    # When content needs non-ASCII bytes and ECI is enabled, Segno uses UTF-8 cleanly
    has_non_ascii = not spec.content.isascii()
    if byte_len > max_bytes and (has_non_ascii or not spec.content.isdigit()):
        raise CapacityExceededError(byte_len, max_bytes, ecc, spec.version)

    segno = _import_segno()
    try:
        qr = segno.make_qr(
            spec.content,
            error=ecc.lower(),
            version=spec.version,
            eci=spec.eci if has_non_ascii else False,
            boost_error=spec.boost_error,
        )
    except segno.DataOverflowError as exc:
        raise CapacityExceededError(byte_len, max_bytes, ecc, spec.version) from exc
    except Exception as exc:
        raise QrKitError(_("Failed to encode QR matrix: {error}").format(error=exc)) from exc

    module_count = len(qr.matrix)
    total_modules = module_count + 2 * spec.quiet_zone
    pixel_size = total_modules * spec.scale
    # At 300 DPI, 1 inch = 2.54 cm = 300 px -> cm = pixels * 2.54 / 300
    print_cm = round(pixel_size * 2.54 / 300.0, 2)
    # Practical scanning distance heuristic: ~10x symbol width
    rec_dist_cm = round(print_cm * 10.0, 1)

    actual_ecc: EccLevel = str(qr.error or ecc).upper()  # type: ignore[assignment]
    info = QrMatrixInfo(
        version=int(qr.version),
        ecc=actual_ecc,
        mode=str(qr.mode or "byte"),
        module_count=module_count,
        quiet_zone=spec.quiet_zone,
        scale=spec.scale,
        pixel_width=pixel_size,
        pixel_height=pixel_size,
        byte_length=byte_len,
        max_bytes=MAX_BYTES_BY_ECC.get(actual_ecc, max_bytes),
        print_cm_300dpi=print_cm,
        recommended_distance_cm=rec_dist_cm,
    )
    return qr, info


def export_segno_png(
    qr,
    *,
    scale: int = 10,
    quiet_zone: int = 4,
    dark_color: str = "#000000",
    light_color: str = "#FFFFFF",
) -> bytes:
    """Export standard square PNG directly from Segno (100% pure-Python, zero Pillow needed)."""
    dark_hex = normalize_hex_color(dark_color)
    light_hex = normalize_hex_color(light_color)
    buf = io.BytesIO()
    qr.save(buf, kind="png", scale=scale, border=quiet_zone, dark=dark_hex, light=light_hex)
    return buf.getvalue()


def export_svg(
    matrix: Sequence[Sequence[int]],
    *,
    scale: int = 10,
    quiet_zone: int = 4,
    dark_color: str = "#000000",
    light_color: str = "#FFFFFF",
    module_shape: ModuleShape = "square",
    eye_shape: EyeShape = "square",
    title: str = "QR Code",
    description: str = "Generated locally by NVDA QR Kit",
) -> str:
    """Generate clean, accessible, standalone vector SVG with optional module/eye styling."""
    dark_hex = normalize_hex_color(dark_color)
    light_hex = normalize_hex_color(light_color)
    size = len(matrix)
    total = size + 2 * quiet_zone
    px_total = total * scale

    parts: List[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{px_total}" height="{px_total}" '
            f'viewBox="0 0 {total} {total}" role="img" aria-label="{html.escape(title)}">'
        ),
        f"<title>{html.escape(title)}</title>",
        f"<desc>{html.escape(description)}</desc>",
        f'<rect width="{total}" height="{total}" fill="{light_hex}"/>',
    ]

    # Draw the 3 finder eyes explicitly according to eye_shape
    eye_origins = ((0, 0), (0, size - 7), (size - 7, 0))
    for er, ec in eye_origins:
        x = ec + quiet_zone
        y = er + quiet_zone
        if eye_shape == "circle":
            cx = x + 3.5
            cy = y + 3.5
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{dark_hex}"/>')
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{light_hex}"/>')
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="1.5" fill="{dark_hex}"/>')
        elif eye_shape == "rounded":
            parts.append(f'<rect x="{x}" y="{y}" width="7" height="7" rx="1.6" ry="1.6" fill="{dark_hex}"/>')
            parts.append(f'<rect x="{x + 1}" y="{y + 1}" width="5" height="5" rx="1.0" ry="1.0" fill="{light_hex}"/>')
            parts.append(f'<rect x="{x + 2}" y="{y + 2}" width="3" height="3" rx="0.7" ry="0.7" fill="{dark_hex}"/>')
        else:
            parts.append(f'<rect x="{x}" y="{y}" width="7" height="7" fill="{dark_hex}"/>')
            parts.append(f'<rect x="{x + 1}" y="{y + 1}" width="5" height="5" fill="{light_hex}"/>')
            parts.append(f'<rect x="{x + 2}" y="{y + 2}" width="3" height="3" fill="{dark_hex}"/>')

    # Draw non-eye data modules
    if module_shape == "square":
        path_cmds: List[str] = []
        for r in range(size):
            row = matrix[r]
            for c in range(size):
                if row[c] and not is_finder_pattern_module(r, c, size):
                    path_cmds.append(f"M{c + quiet_zone} {r + quiet_zone}h1v1h-1z")
        if path_cmds:
            parts.append(f'<path d="{"".join(path_cmds)}" fill="{dark_hex}"/>')
    elif module_shape == "dots":
        for r in range(size):
            row = matrix[r]
            for c in range(size):
                if row[c] and not is_finder_pattern_module(r, c, size):
                    parts.append(
                        f'<circle cx="{c + quiet_zone + 0.5}" cy="{r + quiet_zone + 0.5}" '
                        f'r="0.44" fill="{dark_hex}"/>'
                    )
    elif module_shape == "diamond":
        path_cmds = []
        for r in range(size):
            row = matrix[r]
            for c in range(size):
                if row[c] and not is_finder_pattern_module(r, c, size):
                    x = c + quiet_zone
                    y = r + quiet_zone
                    path_cmds.append(
                        f"M{x + 0.5} {y + 0.05}L{x + 0.95} {y + 0.5}"
                        f"L{x + 0.5} {y + 0.95}L{x + 0.05} {y + 0.5}z"
                    )
        if path_cmds:
            parts.append(f'<path d="{"".join(path_cmds)}" fill="{dark_hex}"/>')
    else:  # rounded
        for r in range(size):
            row = matrix[r]
            for c in range(size):
                if row[c] and not is_finder_pattern_module(r, c, size):
                    parts.append(
                        f'<rect x="{c + quiet_zone + 0.05}" y="{r + quiet_zone + 0.05}" '
                        f'width="0.9" height="0.9" rx="0.28" ry="0.28" fill="{dark_hex}"/>'
                    )

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _padded_matrix(matrix: Sequence[Sequence[int]], quiet_zone: int) -> List[List[int]]:
    size = len(matrix)
    qz = max(0, min(quiet_zone, 4))
    total = size + 2 * qz
    out: List[List[int]] = [[0] * total for _ in range(total)]
    for r in range(size):
        for c in range(size):
            out[r + qz][c + qz] = 1 if matrix[r][c] else 0
    return out


def export_unicode_text(matrix: Sequence[Sequence[int]], quiet_zone: int = 2) -> str:
    """Render QR matrix using Unicode half-block characters for compact terminal display."""
    grid = _padded_matrix(matrix, quiet_zone)
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    lines: List[str] = []
    for r in range(0, rows, 2):
        top_row = grid[r]
        bot_row = grid[r + 1] if r + 1 < rows else [0] * cols
        chars: List[str] = []
        for c in range(cols):
            t = top_row[c]
            b = bot_row[c]
            if t and b:
                chars.append("█")
            elif t and not b:
                chars.append("▀")
            elif not t and b:
                chars.append("▄")
            else:
                chars.append(" ")
        lines.append("".join(chars))
    return "\n".join(lines) + "\n"


def export_unicode_braille(matrix: Sequence[Sequence[int]], quiet_zone: int = 1) -> str:
    """Render QR matrix using Unicode Braille patterns (U+2800-U+28FF, 2x4 dots/cell).

    Intended for tactile/educational exploration or embossing. Note that a standard
    40-cell refreshable Braille display shows one line at a time and does not
    replace a PNG/SVG image for smartphone cameras.
    """
    grid = _padded_matrix(matrix, quiet_zone)
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    # Braille dot bit masks for (dy, dx):
    # (0,0)->0x01, (1,0)->0x02, (2,0)->0x04, (3,0)->0x40
    # (0,1)->0x08, (1,1)->0x10, (2,1)->0x20, (3,1)->0x80
    bit_map = (
        (0, 0, 0x01),
        (1, 0, 0x02),
        (2, 0, 0x04),
        (0, 1, 0x08),
        (1, 1, 0x10),
        (2, 1, 0x20),
        (3, 0, 0x40),
        (3, 1, 0x80),
    )
    lines: List[str] = []
    for r in range(0, rows, 4):
        chars: List[str] = []
        for c in range(0, cols, 2):
            mask = 0
            for dy, dx, bit in bit_map:
                rr = r + dy
                cc = c + dx
                if rr < rows and cc < cols and grid[rr][cc]:
                    mask |= bit
            chars.append(chr(0x2800 + mask))
        lines.append("".join(chars))
    return "\n".join(lines) + "\n"
