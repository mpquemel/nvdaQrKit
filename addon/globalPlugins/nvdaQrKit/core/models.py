"""Pure-Python domain models and custom exceptions for NVDA QR Kit.

This module has zero NVDA, wxPython, or network dependencies.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Literal, Optional, Tuple

from .i18n import resolve_translator

EccLevel = Literal["L", "M", "Q", "H"]
ModuleShape = Literal["square", "rounded", "dots", "diamond"]
EyeShape = Literal["square", "rounded", "circle"]
PayloadKind = Literal[
    "url",
    "wifi",
    "pix",
    "vcard",
    "mecard",
    "geo",
    "email",
    "phone",
    "sms",
    "event",
    "otpauth",
    "text",
]
SecurityStatus = Literal["safe", "warning", "sensitive", "blocked"]


class QrKitError(Exception):
    """Base exception for NVDA QR Kit domain errors."""


class EmptyContentError(QrKitError):
    """Raised when QR generation is requested with empty content."""


class CapacityExceededError(QrKitError):
    """Raised when content exceeds the ISO/IEC 18004 capacity for the chosen ECC/version."""

    def __init__(self, byte_length: int, max_bytes: int, ecc: str, version: Optional[int] = None) -> None:
        self.byte_length = byte_length
        self.max_bytes = max_bytes
        self.ecc = ecc
        self.version = version
        _ = resolve_translator()
        if version is not None and byte_length <= max_bytes:
            msg = _(
                "Content ({byte_length} bytes) does not fit in fixed QR version {version} "
                "at error correction level {ecc}. Choose Auto version or a higher version."
            ).format(byte_length=byte_length, version=version, ecc=ecc)
        else:
            excess = max(1, byte_length - max_bytes)
            msg = _(
                "Content is {byte_length} bytes, exceeding the {max_bytes}-byte limit "
                "for error correction level {ecc} by {excess} bytes."
            ).format(byte_length=byte_length, max_bytes=max_bytes, ecc=ecc, excess=excess)
        super().__init__(msg)


class InvalidImageError(QrKitError):
    """Raised when input image data is missing, corrupted, or unsupported."""


class ImageTooLargeError(QrKitError):
    """Raised when input image file exceeds configured maximum megabytes."""


class DecompressionBombDetectedError(QrKitError):
    """Raised when an image exceeds safe pixel count limits."""


class LogoTooLargeError(QrKitError):
    """Raised when a central logo exceeds the hard 22% matrix coverage safety cap."""


class UnsupportedLogoFormatError(QrKitError):
    """Raised when a logo uses a disallowed format such as SVG/XML."""


class DecoderUnavailableError(QrKitError):
    """Raised when the native decoding engine is not available."""


class InvalidPayloadBuildError(QrKitError):
    """Raised when structured payload wizard input fails validation."""


@dataclass(frozen=True)
class QrSpec:
    """Parameters defining the QR matrix encoding."""

    content: str
    ecc: EccLevel = "M"
    scale: int = 10
    quiet_zone: int = 4
    version: Optional[int] = None
    eci: bool = True
    boost_error: bool = False


@dataclass(frozen=True)
class StyleOptions:
    """Visual styling and logo options applied during rendering."""

    dark_color: str = "#000000"
    light_color: str = "#FFFFFF"
    module_shape: ModuleShape = "square"
    eye_shape: EyeShape = "square"
    logo_path: Optional[str] = None
    logo_fraction: float = 0.16
    preset_id: str = "high_contrast"


@dataclass(frozen=True)
class ContrastReport:
    """WCAG contrast and polarity assessment between module and background colors."""

    dark_hex: str
    light_hex: str
    dark_luminance: float
    light_luminance: float
    ratio: float
    passes_aa: bool
    passes_aaa: bool
    is_inverted: bool
    rating: Literal["excellent", "good", "low", "poor"]
    warnings: Tuple[str, ...] = ()


@dataclass(frozen=True)
class QrMatrixInfo:
    """Objective technical metadata describing a generated QR symbol."""

    version: int
    ecc: EccLevel
    mode: str
    module_count: int
    quiet_zone: int
    scale: int
    pixel_width: int
    pixel_height: int
    byte_length: int
    max_bytes: int
    print_cm_300dpi: float
    recommended_distance_cm: float


@dataclass(frozen=True)
class GenerationResult:
    """Complete immutable output of QR generation, rendering, and optional verification."""

    spec: QrSpec
    style: StyleOptions
    matrix_info: QrMatrixInfo
    contrast: ContrastReport
    png_bytes: bytes
    svg_text: str
    unicode_text: str
    braille_text: str
    logo_coverage_pct: float = 0.0
    verified: bool = False
    verification_match: Optional[bool] = None
    verification_message: str = ""
    warnings: Tuple[str, ...] = ()


@dataclass(frozen=True)
class UrlAnalysis:
    """Strict offline security analysis of a URL payload."""

    raw_url: str
    normalized_url: str
    scheme: str
    host: str
    real_host: str
    port: Optional[int]
    path: str
    query: str
    has_credentials: bool
    is_punycode: bool
    has_homograph: bool
    has_bidi_or_invisible: bool
    is_shortener: bool
    is_http_unencrypted: bool
    allowed_to_open: bool
    block_reason: str = ""
    warnings: Tuple[str, ...] = ()


@dataclass(frozen=True)
class PixData:
    """Offline EMVCo MPM / BACEN Pix BR Code inspection result."""

    valid_emv: bool
    crc_valid: bool
    expected_crc: str
    actual_crc: str
    is_dynamic: bool
    merchant_name: str = ""
    merchant_city: str = ""
    amount: str = ""
    currency: str = ""
    pix_key: str = ""
    dynamic_url: str = ""
    txid: str = ""
    description: str = ""
    gui: str = ""
    errors: Tuple[str, ...] = ()


@dataclass(frozen=True)
class PayloadAnalysis:
    """Structured semantic and security inspection of any QR payload."""

    kind: PayloadKind
    raw_text: str
    safe_summary: str
    fields: Dict[str, str] = field(default_factory=dict)
    sensitive_fields: Dict[str, str] = field(default_factory=dict)
    masked_raw_text: str = ""
    security_status: SecurityStatus = "safe"
    warnings: Tuple[str, ...] = ()
    url_analysis: Optional[UrlAnalysis] = None
    pix_data: Optional[PixData] = None
    is_sensitive: bool = False
    can_open_url: bool = False


@dataclass(frozen=True)
class DecodedQr:
    """Single decoded QR code inside an image."""

    index: int
    raw_text: str
    raw_bytes: bytes
    format_name: str
    ec_level: str
    rotation: int
    position_label: str
    bbox: Tuple[int, int, int, int]
    analysis: PayloadAnalysis


@dataclass(frozen=True)
class ScanReport:
    """Immutable result of decoding an image."""

    source_label: str
    image_width: int
    image_height: int
    elapsed_ms: int
    items: Tuple[DecodedQr, ...] = ()
    pass_used: str = ""
    warnings: Tuple[str, ...] = ()
    error: Optional[str] = None


@dataclass(frozen=True)
class BatchItemResult:
    """Result for one file in a batch scan operation."""

    file_path: str
    file_name: str
    report: ScanReport


@dataclass(frozen=True)
class ComparisonResult:
    """Structured comparison between two QR payloads."""

    identical: bool
    left_label: str
    right_label: str
    left_analysis: PayloadAnalysis
    right_analysis: PayloadAnalysis
    differences: Tuple[str, ...] = ()
    summary: str = ""


@dataclass(frozen=True)
class FavoriteEntry:
    """User-saved favorite QR definition."""

    id: str
    name: str
    content: str
    payload_kind: PayloadKind = "text"
    ecc: EccLevel = "M"
    preset_id: str = "high_contrast"
    created_at: str = ""
    updated_at: str = ""
    notes: str = ""


@dataclass(frozen=True)
class HistoryEntry:
    """Opt-in history entry (never written unless explicitly enabled)."""

    id: str
    action: Literal["generated", "decoded"]
    content: str
    payload_kind: PayloadKind
    summary: str
    timestamp: str


@dataclass(frozen=True)
class QrPreset:
    """Named preset of QR generation and styling parameters."""

    id: str
    name: str
    description: str
    ecc: EccLevel = "M"
    scale: int = 10
    quiet_zone: int = 4
    dark_color: str = "#000000"
    light_color: str = "#FFFFFF"
    module_shape: ModuleShape = "square"
    eye_shape: EyeShape = "square"
    prefer_svg: bool = False
    builtin: bool = True
