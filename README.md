# NVDA QR Kit — Accessible Offline QR Code Toolkit for NVDA

**Version 1.0.0** · Author: **Melhym Quemel** — [mpquemel@gmail.com](mailto:mpquemel@gmail.com)

A complete, accessible, **100% offline** QR Code toolkit for the
[NVDA screen reader](https://www.nvaccess.org/): generate, customize, read and verify
QR Codes with full non-visual feedback and zero internet traffic.

## Key Features

- **100% offline**: every generation, rendering, contrast check, Pix EMV/CRC16 validation and decoding step runs locally. No telemetry, no network calls.
- **Generate** PNG, SVG, Unicode text and Unicode Braille QR codes from typed text, selection, clipboard, navigator object, or structured wizards (URL, Wi-Fi, static Pix BR Code, vCard 3.0, Geo, email, phone, SMS, calendar event).
- **Customize**: error correction L/M/Q/H, scale, quiet zone, colors with WCAG contrast audit, module shapes, eye styles, central logo with automatic ECC-H promotion and a 22% safety cap, appearance presets, plus a local round-trip verification of every generated image.
- **Read**: single or multiple QR codes from files, clipboard images or copied files, drag-and-drop, the previous window, the screen, the navigator object, or batch folders (TXT/CSV/JSON export) — with rotation, inversion and EXIF orientation support.
- **Structured results**: payload classification (URL, Wi-Fi, Pix, vCard, Geo, email, phone, SMS, 2FA, calendar event, plain text), strict fail-closed URL safety filtering (punycode, homographs, credentials, shorteners), offline Pix EMV/CRC16 validation, masked Wi-Fi/2FA secrets, QR comparison tool.
- **Privacy first**: history disabled by default, secrets masked in speech and screen, optional timed clipboard clearing, sanitized logging (no payload ever reaches `nvda.log`).
- **Single default shortcut**: `NVDA+Control+Shift+Q` opens the Hub with direct single-letter commands; every other action is available unbound in the `NVDA QR Kit` category of Input Gestures.
- **17 languages**: full interface (`locale/<lang>/LC_MESSAGES/nvda.mo` + `manifest.ini`) and user manual (`addon/doc/<lang>/readme.html`) in `ar, de, en, es, fr, it, ja, ko, nl, pl, pt_BR, pt_PT, ru, sv, tr, zh_CN, zh_TW`.

## Installation

1. Download `nvdaQrKit-1.0.0.nvda-addon` from the [Releases](../../releases) page (or install from the NVDA Add-on Store).
2. Open the `.nvda-addon` file with NVDA running and confirm the prompt.
3. Restart NVDA when requested.
4. Press `NVDA+Control+Shift+Q` to open the Hub, or use **NVDA menu → Tools → NVDA QR Kit...**.

## Requirements

- NVDA 2026.1 or later (tested through 2026.3.3, 64-bit)
- Windows 10 or later

## Documentation

Full user manuals are in `addon/doc/<lang>/readme.md` (and built HTML in
`addon/doc/<lang>/readme.html`), starting with English at
[addon/doc/en/readme.md](addon/doc/en/readme.md).

## Building & Testing

```bash
# Run automated unit tests
python3 -m pytest

# Build .nvda-addon package (compiles .po -> .mo, renders docs, creates dist/nvdaQrKit-1.0.0.nvda-addon)
python3 tools/build.py
```

## License

GPL v2 — same license as NVDA. See [LICENSE](LICENSE).
Vendored libraries retain their original licenses (see `THIRD_PARTY_LICENSES.txt`):
Segno 1.6.6 (BSD-3-Clause), zxing-cpp 3.2.3 (Apache-2.0), Pillow 13.0.0 (MIT-CMU).
