"""WCAG 2.1 contrast ratio and polarity validation for QR Code colors."""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

from .i18n import TranslatorLike, resolve_translator
from .models import ContrastReport, QrKitError

NAMED_COLORS: Dict[str, str] = {
    "black": "#000000",
    "white": "#FFFFFF",
    "navy": "#001F54",
    "darkblue": "#00008B",
    "blue": "#0000FF",
    "yellow": "#FFFF00",
    "gold": "#FFD700",
    "cream": "#FFFDF0",
    "ivory": "#FFFFF0",
    "lightgray": "#D3D3D3",
    "gray": "#808080",
    "darkgray": "#333333",
    "red": "#CC0000",
    "green": "#006600",
}

_HEX6_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")
_HEX3_RE = re.compile(r"^#?([0-9a-fA-F]{3})$")


def normalize_hex_color(value: str) -> str:
    """Normalize a hex or basic named color to uppercase #RRGGBB format."""
    _ = resolve_translator()
    cleaned = value.strip()
    if not cleaned:
        raise QrKitError(_("Color value cannot be empty."))
    lower = cleaned.lower()
    if lower in NAMED_COLORS:
        return NAMED_COLORS[lower]
    m6 = _HEX6_RE.match(cleaned)
    if m6:
        return f"#{m6.group(1).upper()}"
    m3 = _HEX3_RE.match(cleaned)
    if m3:
        h = m3.group(1).upper()
        return f"#{h[0]*2}{h[1]*2}{h[2]*2}"
    raise QrKitError(
        _("Invalid color '{value}'. Expected hex format such as #000000.").format(value=value)
    )


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert a normalized #RRGGBB string into an (R, G, B) tuple."""
    norm = normalize_hex_color(hex_color)
    return (int(norm[1:3], 16), int(norm[3:5], 16), int(norm[5:7], 16))


def _srgb_channel_to_linear(channel_255: int) -> float:
    c = channel_255 / 255.0
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: Tuple[int, int, int]) -> float:
    """Compute WCAG 2.1 relative luminance in [0.0, 1.0]."""
    r = _srgb_channel_to_linear(rgb[0])
    g = _srgb_channel_to_linear(rgb[1])
    b = _srgb_channel_to_linear(rgb[2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(dark_hex: str, light_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio in [1.0, 21.0]."""
    l1 = relative_luminance(hex_to_rgb(dark_hex))
    l2 = relative_luminance(hex_to_rgb(light_hex))
    brighter = max(l1, l2)
    darker = min(l1, l2)
    return (brighter + 0.05) / (darker + 0.05)


def contrast_rating_label(
    rating: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> str:
    """Return a localized label for a WCAG contrast rating identifier."""
    _ = resolve_translator(translate)
    labels = {
        "excellent": _("excellent"),
        "good": _("good"),
        "low": _("low"),
        "poor": _("poor"),
    }
    return labels.get(rating, rating)


def evaluate_contrast(
    dark_color: str,
    light_color: str,
    *,
    translate: Optional[TranslatorLike] = None,
) -> ContrastReport:
    """Evaluate QR module/background contrast and polarity."""
    _ = resolve_translator(translate)
    dark_hex = normalize_hex_color(dark_color)
    light_hex = normalize_hex_color(light_color)
    dark_lum = relative_luminance(hex_to_rgb(dark_hex))
    light_lum = relative_luminance(hex_to_rgb(light_hex))

    brighter = max(dark_lum, light_lum)
    darker = min(dark_lum, light_lum)
    ratio = round((brighter + 0.05) / (darker + 0.05), 2)

    is_inverted = dark_lum > light_lum
    passes_aa = ratio >= 4.5
    passes_aaa = ratio >= 7.0

    if ratio >= 7.0:
        rating = "excellent"
    elif ratio >= 4.5:
        rating = "good"
    elif ratio >= 3.0:
        rating = "low"
    else:
        rating = "poor"

    warnings: List[str] = []
    if ratio < 4.5:
        warnings.append(
            _(
                "Low contrast ratio ({ratio:.2f}:1). Recommended minimum is 4.5:1 for reliable scanning."
            ).format(ratio=ratio)
        )
    if is_inverted:
        warnings.append(
            _(
                "Inverted polarity detected (light modules on dark background). "
                "Some older camera scanners require dark modules on a light background."
            )
        )

    return ContrastReport(
        dark_hex=dark_hex,
        light_hex=light_hex,
        dark_luminance=round(dark_lum, 6),
        light_luminance=round(light_lum, 6),
        ratio=ratio,
        passes_aa=passes_aa,
        passes_aaa=passes_aaa,
        is_inverted=is_inverted,
        rating=rating,
        warnings=tuple(warnings),
    )
