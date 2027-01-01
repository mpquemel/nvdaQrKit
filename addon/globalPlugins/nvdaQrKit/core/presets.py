"""Built-in and custom visual/technical presets for NVDA QR Kit."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .models import QrPreset, StyleOptions

BUILTIN_PRESETS: Tuple[QrPreset, ...] = (
    QrPreset(
        id="high_contrast",
        name="High Contrast Standard",
        description="Black modules on white background (21:1 contrast), ECC M, scale 10, quiet zone 4.",
        ecc="M",
        scale=10,
        quiet_zone=4,
        dark_color="#000000",
        light_color="#FFFFFF",
        module_shape="square",
        eye_shape="square",
        prefer_svg=False,
        builtin=True,
    ),
    QrPreset(
        id="vector_print",
        name="Vector Print (SVG)",
        description="Crisp black-on-white vector layout with ECC Q for print documents and flyers.",
        ecc="Q",
        scale=12,
        quiet_zone=4,
        dark_color="#000000",
        light_color="#FFFFFF",
        module_shape="square",
        eye_shape="square",
        prefer_svg=True,
        builtin=True,
    ),
    QrPreset(
        id="large_poster",
        name="Large Poster",
        description="High-resolution scale 24 with ECC Q and wide quiet zone (6 modules) for wall posters.",
        ecc="Q",
        scale=24,
        quiet_zone=6,
        dark_color="#000000",
        light_color="#FFFFFF",
        module_shape="square",
        eye_shape="square",
        prefer_svg=True,
        builtin=True,
    ),
    QrPreset(
        id="safe_logo",
        name="Safe Central Logo (ECC H)",
        description="Maximum 30% error correction (ECC H) with rounded eyes and dark navy on white for central logos.",
        ecc="H",
        scale=14,
        quiet_zone=4,
        dark_color="#001F54",
        light_color="#FFFFFF",
        module_shape="rounded",
        eye_shape="rounded",
        prefer_svg=False,
        builtin=True,
    ),
    QrPreset(
        id="low_vision",
        name="Low Vision (Yellow on Black)",
        description="High-visibility bright yellow modules on black background (19.6:1 contrast, inverted polarity).",
        ecc="Q",
        scale=16,
        quiet_zone=5,
        dark_color="#FFFF00",
        light_color="#000000",
        module_shape="square",
        eye_shape="square",
        prefer_svg=False,
        builtin=True,
    ),
)

BUILTIN_PRESET_MAP: Dict[str, QrPreset] = {p.id: p for p in BUILTIN_PRESETS}


def get_preset(preset_id: str, custom_presets: Optional[List[QrPreset]] = None) -> QrPreset:
    """Lookup a preset by ID across built-in and optional custom presets."""
    if preset_id in BUILTIN_PRESET_MAP:
        return BUILTIN_PRESET_MAP[preset_id]
    if custom_presets:
        for p in custom_presets:
            if p.id == preset_id:
                return p
    return BUILTIN_PRESETS[0]


def list_all_presets(custom_presets: Optional[List[QrPreset]] = None) -> List[QrPreset]:
    """Return built-in presets followed by user-defined custom presets."""
    result = list(BUILTIN_PRESETS)
    if custom_presets:
        result.extend(custom_presets)
    return result


def style_from_preset(preset: QrPreset, logo_path: Optional[str] = None, logo_fraction: float = 0.16) -> StyleOptions:
    """Build a StyleOptions instance from a QrPreset."""
    return StyleOptions(
        dark_color=preset.dark_color,
        light_color=preset.light_color,
        module_shape=preset.module_shape,
        eye_shape=preset.eye_shape,
        logo_path=logo_path,
        logo_fraction=logo_fraction,
        preset_id=preset.id,
    )
