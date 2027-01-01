"""Styled QR Code Pillow renderer, safe central logo compositor, and local self-verifier."""

from __future__ import annotations

import io
import math
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from .contrast import contrast_rating_label, evaluate_contrast, hex_to_rgb, normalize_hex_color
from .decoder import DecoderBackend, DEFAULT_BACKEND, decode_image
from .generator import (
    export_segno_png,
    export_svg,
    export_unicode_braille,
    export_unicode_text,
    is_finder_pattern_module,
    make_qr_matrix,
)
from .i18n import TranslatorLike, resolve_translator
from .models import (
    DecoderUnavailableError,
    GenerationResult,
    LogoTooLargeError,
    QrKitError,
    QrSpec,
    StyleOptions,
)
from .security import MAX_IMAGE_PIXELS_SAFE, validate_logo_bytes

LOGO_WARN_COVERAGE_PCT = 18.0
LOGO_HARD_CAP_COVERAGE_PCT = 22.0
SUPERSAMPLE_FACTOR = 4


def _import_pil():
    _ = resolve_translator()
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:
        raise QrKitError(_("Pillow is not available for styled QR rendering.")) from exc
    return Image, ImageDraw


def _needs_pillow(style: StyleOptions) -> bool:
    return (
        style.module_shape != "square"
        or style.eye_shape != "square"
        or bool(style.logo_path)
    )


def _render_styled_png(
    matrix: Sequence[Sequence[int]],
    *,
    scale: int,
    quiet_zone: int,
    style: StyleOptions,
) -> Tuple[bytes, float]:
    """Render styled QR modules, eyes, and optional safe central logo to PNG bytes."""
    Image, ImageDraw = _import_pil()

    dark_rgb = hex_to_rgb(style.dark_color)
    light_rgb = hex_to_rgb(style.light_color)
    size = len(matrix)
    total = size + 2 * quiet_zone
    out_px = total * scale

    # Use 4x supersampling when drawing curves/shapes for crisp anti-aliased edges
    ss = SUPERSAMPLE_FACTOR if (style.module_shape != "square" or style.eye_shape != "square") else 1
    unit = scale * ss
    canvas_px = total * unit

    img = Image.new("RGBA", (canvas_px, canvas_px), light_rgb + (255,))
    draw = ImageDraw.Draw(img)
    dark_rgba = dark_rgb + (255,)
    light_rgba = light_rgb + (255,)

    # Draw finder patterns (eyes)
    eye_origins = ((0, 0), (0, size - 7), (size - 7, 0))
    for er, ec in eye_origins:
        x0 = (ec + quiet_zone) * unit
        y0 = (er + quiet_zone) * unit
        outer = (x0, y0, x0 + 7 * unit - 1, y0 + 7 * unit - 1)
        mid = (x0 + unit, y0 + unit, x0 + 6 * unit - 1, y0 + 6 * unit - 1)
        inner = (x0 + 2 * unit, y0 + 2 * unit, x0 + 5 * unit - 1, y0 + 5 * unit - 1)

        if style.eye_shape == "circle":
            draw.ellipse(outer, fill=dark_rgba)
            draw.ellipse(mid, fill=light_rgba)
            draw.ellipse(inner, fill=dark_rgba)
        elif style.eye_shape == "rounded":
            draw.rounded_rectangle(outer, radius=int(unit * 1.5), fill=dark_rgba)
            draw.rounded_rectangle(mid, radius=int(unit * 1.0), fill=light_rgba)
            draw.rounded_rectangle(inner, radius=int(unit * 0.7), fill=dark_rgba)
        else:
            draw.rectangle(outer, fill=dark_rgba)
            draw.rectangle(mid, fill=light_rgba)
            draw.rectangle(inner, fill=dark_rgba)

    # Draw data modules
    pad = max(1, int(round(unit * 0.06))) if style.module_shape != "square" else 0
    for r in range(size):
        row = matrix[r]
        for c in range(size):
            if not row[c] or is_finder_pattern_module(r, c, size):
                continue
            x0 = (c + quiet_zone) * unit
            y0 = (r + quiet_zone) * unit
            x1 = x0 + unit - 1
            y1 = y0 + unit - 1

            if style.module_shape == "square":
                draw.rectangle((x0, y0, x1, y1), fill=dark_rgba)
            elif style.module_shape == "rounded":
                draw.rounded_rectangle(
                    (x0 + pad, y0 + pad, x1 - pad, y1 - pad),
                    radius=max(1, int(unit * 0.3)),
                    fill=dark_rgba,
                )
            elif style.module_shape == "dots":
                draw.ellipse((x0 + pad, y0 + pad, x1 - pad, y1 - pad), fill=dark_rgba)
            elif style.module_shape == "diamond":
                mx = (x0 + x1) / 2.0
                my = (y0 + y1) / 2.0
                draw.polygon(
                    [(mx, y0 + pad), (x1 - pad, my), (mx, y1 - pad), (x0 + pad, my)],
                    fill=dark_rgba,
                )

    if ss > 1:
        img = img.resize((out_px, out_px), Image.Resampling.LANCZOS)

    logo_coverage_pct = 0.0
    if style.logo_path:
        logo_coverage_pct = _apply_central_logo(
            img,
            logo_path=style.logo_path,
            matrix_modules=size,
            quiet_zone=quiet_zone,
            scale=scale,
            logo_fraction=style.logo_fraction,
            bg_rgba=light_rgba,
        )

    out_rgb = img.convert("RGB")
    buf = io.BytesIO()
    out_rgb.save(buf, format="PNG", optimize=True)
    return buf.getvalue(), logo_coverage_pct


def _apply_central_logo(
    qr_img,
    *,
    logo_path: str,
    matrix_modules: int,
    quiet_zone: int,
    scale: int,
    logo_fraction: float,
    bg_rgba: Tuple[int, int, int, int],
) -> float:
    """Validate and composite a central raster logo with protective quiet padding.

    Coverage is measured as the exact padded box area divided by the data matrix area:
    > 22% raises LogoTooLargeError.
    """
    _ = resolve_translator()
    Image, ImageDraw = _import_pil()

    p = Path(logo_path)
    if not p.is_file():
        raise QrKitError(_("Selected logo file does not exist."))
    raw = p.read_bytes()
    validate_logo_bytes(raw)

    # Guard against oversized logo fraction before doing work
    if logo_fraction <= 0.0:
        raise QrKitError(_("Logo coverage fraction must be greater than zero."))

    # Fraction here denotes target area coverage (e.g. 0.16 = 16% of matrix area)
    if logo_fraction * 100.0 > LOGO_HARD_CAP_COVERAGE_PCT + 1e-6:
        raise LogoTooLargeError(
            _(
                "Requested logo coverage ({requested_pct:.1f}%) exceeds the "
                "{cap_pct:.0f}% hard safety limit for ECC H."
            ).format(
                requested_pct=logo_fraction * 100.0,
                cap_pct=LOGO_HARD_CAP_COVERAGE_PCT,
            )
        )

    old_max = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS_SAFE
    try:
        logo = Image.open(io.BytesIO(raw)).convert("RGBA")
    finally:
        Image.MAX_IMAGE_PIXELS = old_max

    matrix_px = matrix_modules * scale
    target_area = matrix_px * matrix_px * logo_fraction
    # Keep protective margin (1 module on each side, at least 4 px) inside the area budget
    pad_px = max(4, scale)
    aspect = logo.width / float(max(1, logo.height))

    # Solve (w + 2*pad) * (h + 2*pad) <= target_area with w/h = aspect
    # First approximate box side, then scale down cleanly if padding pushes area above target
    inner_h = math.sqrt(target_area / max(0.2, aspect))
    inner_w = inner_h * aspect
    box_w = inner_w + 2 * pad_px
    box_h = inner_h + 2 * pad_px
    if box_w * box_h > target_area:
        shrink = math.sqrt(target_area / (box_w * box_h))
        inner_w = max(8.0, inner_w * shrink - 2 * pad_px * (1 - shrink))
        inner_h = max(8.0, inner_h * shrink - 2 * pad_px * (1 - shrink))

    final_w = max(8, int(round(inner_w)))
    final_h = max(8, int(round(inner_h)))
    final_box_w = final_w + 2 * pad_px
    final_box_h = final_h + 2 * pad_px

    coverage_pct = round((final_box_w * final_box_h) / float(matrix_px * matrix_px) * 100.0, 2)
    if coverage_pct > LOGO_HARD_CAP_COVERAGE_PCT:
        raise LogoTooLargeError(
            _(
                "Logo plus protective margin covers {coverage_pct:.1f}% of the QR matrix, "
                "exceeding the {cap_pct:.0f}% hard safety limit."
            ).format(
                coverage_pct=coverage_pct,
                cap_pct=LOGO_HARD_CAP_COVERAGE_PCT,
            )
        )

    logo_resized = logo.resize((final_w, final_h), Image.Resampling.LANCZOS)

    center_x = (quiet_zone + matrix_modules / 2.0) * scale
    center_y = (quiet_zone + matrix_modules / 2.0) * scale
    bx0 = int(round(center_x - final_box_w / 2.0))
    by0 = int(round(center_y - final_box_h / 2.0))
    bx1 = bx0 + final_box_w
    by1 = by0 + final_box_h

    draw = ImageDraw.Draw(qr_img)
    radius = max(4, pad_px)
    draw.rounded_rectangle((bx0, by0, bx1, by1), radius=radius, fill=bg_rgba)

    lx = bx0 + pad_px
    ly = by0 + pad_px
    qr_img.alpha_composite(logo_resized, dest=(lx, ly))
    return coverage_pct


def generate_and_render(
    spec: QrSpec,
    style: Optional[StyleOptions] = None,
    *,
    verify: bool = True,
    decoder_backend: Optional[DecoderBackend] = None,
    translate: Optional[TranslatorLike] = None,
) -> GenerationResult:
    """Full pipeline: encode matrix -> evaluate contrast -> render PNG/SVG/TXT/Braille -> self-verify."""
    _ = resolve_translator(translate)
    active_style = style or StyleOptions()
    warnings_list: List[str] = []

    # Normalize colors and evaluate WCAG contrast
    dark_hex = normalize_hex_color(active_style.dark_color)
    light_hex = normalize_hex_color(active_style.light_color)
    active_style = StyleOptions(
        dark_color=dark_hex,
        light_color=light_hex,
        module_shape=active_style.module_shape,
        eye_shape=active_style.eye_shape,
        logo_path=active_style.logo_path,
        logo_fraction=active_style.logo_fraction,
        preset_id=active_style.preset_id,
    )
    contrast = evaluate_contrast(dark_hex, light_hex, translate=_)
    warnings_list.extend(contrast.warnings)

    effective_spec = spec
    if spec.quiet_zone < 4:
        warnings_list.append(
            _("Quiet zone is {modules} modules (ISO/IEC 18004 recommends at least 4).").format(
                modules=spec.quiet_zone
            )
        )

    # Automatic ECC H promotion whenever a central logo is applied
    if active_style.logo_path and effective_spec.ecc != "H":
        effective_spec = QrSpec(
            content=spec.content,
            ecc="H",
            scale=spec.scale,
            quiet_zone=spec.quiet_zone,
            version=spec.version,
            eci=spec.eci,
            boost_error=spec.boost_error,
        )
        warnings_list.append(
            _(
                "Error correction level was automatically raised to H (30%) "
                "to protect central logo readability."
            )
        )

    qr, matrix_info = make_qr_matrix(effective_spec)

    logo_coverage_pct = 0.0
    if _needs_pillow(active_style):
        png_bytes, logo_coverage_pct = _render_styled_png(
            qr.matrix,
            scale=effective_spec.scale,
            quiet_zone=effective_spec.quiet_zone,
            style=active_style,
        )
        if logo_coverage_pct > LOGO_WARN_COVERAGE_PCT:
            warnings_list.append(
                _(
                    "Central logo covers {coverage_pct:.1f}% of the matrix "
                    "(above 18% warning threshold)."
                ).format(coverage_pct=logo_coverage_pct)
            )
    else:
        # Pure-Python fast path via Segno (works even without Pillow!)
        png_bytes = export_segno_png(
            qr,
            scale=effective_spec.scale,
            quiet_zone=effective_spec.quiet_zone,
            dark_color=dark_hex,
            light_color=light_hex,
        )

    svg_text = export_svg(
        qr.matrix,
        scale=effective_spec.scale,
        quiet_zone=effective_spec.quiet_zone,
        dark_color=dark_hex,
        light_color=light_hex,
        module_shape=active_style.module_shape,
        eye_shape=active_style.eye_shape,
    )
    unicode_text = export_unicode_text(qr.matrix, quiet_zone=min(2, effective_spec.quiet_zone))
    braille_text = export_unicode_braille(qr.matrix, quiet_zone=min(1, effective_spec.quiet_zone))

    # Self-verification (mandatory when logo or custom style is used if verify=True)
    verified = False
    verification_match: Optional[bool] = None
    verification_message = _("Local verification was skipped.")

    should_verify = verify or bool(active_style.logo_path)
    if should_verify:
        backend = decoder_backend or DEFAULT_BACKEND
        try:
            report = decode_image(png_bytes, source_label="generated-qr", backend=backend)
            verified = True
            if report.items and any(item.raw_text == effective_spec.content for item in report.items):
                verification_match = True
                verification_message = _(
                    "Verified locally: decoded successfully and matches the original content 100%."
                )
            else:
                verification_match = False
                verification_message = _(
                    "Verification FAILED: local decoder could not read back the exact original content. "
                    "Reduce logo size, increase contrast, or switch to square modules before sharing."
                )
                warnings_list.append(verification_message)
        except DecoderUnavailableError:
            verified = False
            verification_match = None
            verification_message = _(
                "Local verification unavailable (native decoder not loaded); "
                "QR image was still generated."
            )

    return GenerationResult(
        spec=effective_spec,
        style=active_style,
        matrix_info=matrix_info,
        contrast=contrast,
        png_bytes=png_bytes,
        svg_text=svg_text,
        unicode_text=unicode_text,
        braille_text=braille_text,
        logo_coverage_pct=logo_coverage_pct,
        verified=verified,
        verification_match=verification_match,
        verification_message=verification_message,
        warnings=tuple(warnings_list),
    )


def format_generation_summary(
    result: GenerationResult,
    *,
    translate: Optional[TranslatorLike] = None,
) -> str:
    """Build an accessible, non-visual, objective report of the generated QR image."""
    _ = resolve_translator(translate)
    m = result.matrix_info
    c = result.contrast
    s = result.style
    ecc_pct = {"L": "7%", "M": "15%", "Q": "25%", "H": "30%"}.get(m.ecc, "")

    module_shape_labels = {
        "square": _("square"),
        "rounded": _("rounded"),
        "dots": _("dots"),
        "diamond": _("diamond"),
    }
    eye_shape_labels = {
        "square": _("square"),
        "rounded": _("rounded"),
        "circle": _("circle"),
    }

    rating_lbl = contrast_rating_label(c.rating, translate=_)
    if c.is_inverted:
        contrast_line = _(
            "Colors and contrast: modules {dark} on background {light}. "
            "WCAG contrast ratio {ratio:.2f}:1 ({rating}) — inverted polarity."
        ).format(dark=c.dark_hex, light=c.light_hex, ratio=c.ratio, rating=rating_lbl)
    else:
        contrast_line = _(
            "Colors and contrast: modules {dark} on background {light}. "
            "WCAG contrast ratio {ratio:.2f}:1 ({rating})."
        ).format(dark=c.dark_hex, light=c.light_hex, ratio=c.ratio, rating=rating_lbl)

    lines = [
        _("Verification: {message}").format(message=_(result.verification_message)),
        _(
            "Dimensions: {width} by {height} pixels "
            "(version {version}, matrix {modules} by {modules} modules, "
            "scale {scale}, quiet zone {quiet_zone} modules)."
        ).format(
            width=m.pixel_width,
            height=m.pixel_height,
            version=m.version,
            modules=m.module_count,
            scale=m.scale,
            quiet_zone=m.quiet_zone,
        ),
        _(
            "Print estimate: {cm:.2f} by {cm:.2f} cm at 300 DPI "
            "(recommended scan distance up to {dist:.0f} cm)."
        ).format(cm=m.print_cm_300dpi, dist=m.recommended_distance_cm),
        _(
            "Error correction and encoding: level {ecc} ({ecc_pct}), mode {mode}, "
            "{used} of {max_bytes} bytes used."
        ).format(
            ecc=m.ecc,
            ecc_pct=ecc_pct,
            mode=m.mode,
            used=m.byte_length,
            max_bytes=m.max_bytes,
        ),
        contrast_line,
        _("Visual style: module shape {module_shape}, eye shape {eye_shape}.").format(
            module_shape=module_shape_labels.get(s.module_shape, s.module_shape),
            eye_shape=eye_shape_labels.get(s.eye_shape, s.eye_shape),
        ),
    ]
    if result.logo_coverage_pct > 0:
        lines.append(
            _(
                "Central logo: covers {coverage_pct:.1f}% of the matrix "
                "(safe limit is 22% with ECC H)."
            ).format(coverage_pct=result.logo_coverage_pct)
        )
    if result.warnings:
        lines.append("")
        lines.append(_("Warnings:"))
        for w in result.warnings:
            lines.append(f"- {_(w)}")
    return "\n".join(lines)
