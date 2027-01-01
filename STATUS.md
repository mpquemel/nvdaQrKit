# NVDA QR Kit — Project Status (`1.0.0`)

**Date:** 2027-01-01  
**Add-on Name / ID:** `NVDA QR Kit` / `nvdaQrKit`  
**Package Version:** `1.0.0`  
**Target Compatibility:** NVDA `2026.1`+ (64-bit, Python 3.13+; last tested target `2026.3.3`)  
**License:** GPL-2.0 (`COPYING.txt`) + bundled third-party notices (`THIRD_PARTY_LICENSES.txt`)

---

## 1. What Was Implemented (Complete MVP + v1)

### Identity, Configuration & Packaging
- Full AddonTemplate-compatible layout (`buildVars.py`, `sconstruct`, `SConscript`, `manifest.ini.tpl`, `manifest-translated.ini.tpl`, `style.css`, `site_scons/`, `addon/installTasks.py`, `COPYING.txt`, `THIRD_PARTY_LICENSES.txt`, `CHANGELOG.md`).
- Isolated `vendor_loader.py` loading vendored Windows 64-bit runtime packages without polluting global `sys.path` or `PATH`, managing `os.add_dll_directory()` handles cleanly, checking preloaded `PIL` compatibility defensively, and degrading gracefully to pure-Python `Segno` generation if a native binary fails to load.
- Vendored Windows runtime wheels locked by SHA-256 via `tools/vendor_sync.py` and verified against `addon/globalPlugins/nvdaQrKit/vendor/VENDOR_MANIFEST.json` (119 files):
  - `segno==1.6.6` (`segno-1.6.6-py3-none-any.whl`, BSD-3-Clause)
  - `zxing-cpp==3.2.3` (`zxing_cpp-3.2.3-cp312-abi3-win_amd64.whl` including `msvcp140` runtime DLL, Apache-2.0; ABI-compatible with Python 3.12, 3.13, and 3.14+)
  - `Pillow==13.0.0` (`pillow-13.0.0-cp313-cp313-win_amd64.whl`, MIT-CMU)
- Configuration stored under section `nvdaQrKit` via `config.conf.spec["nvdaQrKit"]` plus NVDA 2026.3+ `config.configSections.registerSection(..., isBaseOnly=True)` fallback, with privacy keys isolated to `config.conf.profiles[0]`. User data stored under `<NVDA configPath>/nvdaQrKit/` (installed and portable NVDA compatible).

### Command Economy & Shortcuts
- **Single default global shortcut:** `NVDA+Control+Shift+Q` (zero collisions; `NVDA+Control+Shift+R` and `+C` intentionally never bound).
- Default mode opens **NVDA QR Kit Hub** (`QrKitHubDialog`) with direct single-letter keys (`G`, `F`, `L`, `W`, `S`, `O`, `B`, `C`, `V`, `H`, `R`, `P`), `Ctrl+V`, `F1`, `Esc`, and drag-and-drop.
- Optional **Layered Q-key command mode** (`useLayeredKeyMode` setting or unbound script) using dynamic `bindGesture`/`removeGestureBinding`, audio cues, 6-second timeout, and `Esc` cancellation.
- All 16 additional individual commands registered unbound (`gesture=None`) in the `NVDA QR Kit` category of NVDA Input Gestures.

### Pure-Python Core (`addon/globalPlugins/nvdaQrKit/core/`)
- `models.py` — immutable dataclasses and typed domain exceptions.
- `generator.py` — standard ISO/IEC 18004 QR matrix generation via Segno (versions 1–40, ECC L/M/Q/H, explicit UTF-8 ECI, pre-generation capacity checks), native pure-Python PNG, accessible styled SVG (`<title>`/`<desc>`), Unicode half-block text, Unicode Braille (`U+2800`–`U+28FF`), and 300 DPI print/distance estimation.
- `contrast.py` — WCAG 2.1 relative luminance, contrast ratio, ratings, low-contrast (< 4.5:1) and inverted polarity warnings.
- `presets.py` — 5 built-in presets (`high_contrast`, `vector_print`, `large_poster`, `safe_logo`, `low_vision`) + custom user presets.
- `renderer.py` — 4× supersampled Pillow rendering (square/rounded/dots/diamond modules; square/rounded/circle eyes), safe central raster logo compositor (blocks SVG/XML, auto-promotes ECC to H, protective padding, warns > 18%, hard cap 22%), objective non-visual image summary, and local round-trip verification via `zxing-cpp`.
- `decoder.py` — abstract `DecoderBackend` + multi-pass `ZxingCppBackend` (EXIF transpose, 40 MP decompression-bomb guard, file-size cap, safe > 4096 px downscale, LocalAverage / autocontrast + GlobalHistogram + denoise / upscale / sharpen recovery passes, deduplication, 3×3 spatial position labels) + recursive batch scanning & TXT/CSV/JSON exporters.
- `payloads.py` — structured parsers and builders for URL, Wi-Fi (escaping + masking), Pix BR Code (recursive EMVCo MPM TLV + CRC16-CCITT offline verification + static builder with CPF/CNPJ/email/E.164/UUID validation and BACEN ASCII normalization), vCard 3.0, MECARD, 2FA `otpauth://` (TOTP/HOTP masked), Geo, Email (`mailto:`/`MATMSG:`), Phone, SMS, Calendar Event (`VEVENT`), and `compare_payloads()`.
- `security.py` — fail-closed URL allowlist (`https`/`http` only), explicit blocklist (`javascript:`, `data:`, `file:`, `vbscript:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, local Windows paths, UNC shares, unknown schemes), obfuscation/bidi (`U+202E`)/credentials (`user@real-host`)/punycode (`xn--`)/mixed-script homograph/shortener detection, magic-byte image detection (no `imghdr`), and allowlisted log sanitization (`sanitize_log_metadata`).
- `storage.py` — atomic JSON persistence (`tmp` + `fsync` + `os.replace`) for Favorites (CRUD + portable JSON backup/import), opt-in History (off by default, no `history.json` created when disabled, sensitive codes excluded by default, immediate wipe), and custom user presets, with corrupt-JSON recovery.

### NVDA Bridge & Accessible wxPython UI
- `nvda_bridge/`: `speech.py` (`safe_log`, tones, gated `open_safe_url` — sole `webbrowser` import, secure desktop guards, localized HTML manual launcher), `text_sources.py` (pre-dialog context snapshot), `clipboard_media.py` (3-retry clipboard lock handling, bitmap + Explorer copied-file reading, timed secret auto-clear, Win32 `PrintWindow` `PW_RENDERFULLCONTENT` window capture for Screen Curtain compatibility, screen & navigator rect capture), `workers.py` (non-blocking `ThreadPoolExecutor` + 400 ms progress cues + `wx.CallAfter` marshaling).
- `ui/`: `hub_dialog.py`, `generate_dialog.py`, `decode_result_dialog.py` (Enter always copies, never opens URL; explicit confirmation dialog for safe URLs; disabled button for blocked URLs; masked secrets), `favorites_dialog.py` (`FavoritesDialog` + `HistoryDialog`), `batch_scan_dialog.py`, `compare_dialog.py`, `settings_panel.py`, `drop_target.py`. All dialogs verified for unique mnemonics and labeled focusable controls.

### Internationalization & Documentation (17 Languages)
- Complete 324-string `.po` -> `.mo` catalogs, translated `locale/<lang>/manifest.ini` (verified with `ConfigObj`), and full didactic user manuals (`doc/<lang>/readme.md` -> accessible HTML5 `readme.html` with light/dark theme + `dir="rtl"` for Arabic) in all 17 languages:
  `ar`, `de`, `en`, `es`, `fr`, `it`, `ja`, `ko`, `nl`, `pl`, `pt_BR`, `pt_PT`, `ru`, `sv`, `tr`, `zh_CN`, `zh_TW`.

---

## 2. Intentionally Out of Scope (v2+ Roadmap per Design)

- **Webcam live reading with acoustic guidance:** Deferred to v2+ to avoid bundling OpenCV or experimental WinRT camera dependencies in 1.0.0.
- **Direct multipage PDF binary parsing:** Deferred to v2+ (heavy PDF renderer binary); currently solved cleanly in 1.0.0 by **Scan previous window (`W`)** on open PDF viewers.
- **Non-QR 2D symbologies (Micro QR, DataMatrix, Aztec, PDF417):** Deferred to v2+ optional setting so 1.0.0 stays focused and avoids false positives.
- **CSV bulk QR generation & direct `.vcf`/`.ics` file export:** Deferred to v2+.

---

## 3. How to Run Tests, Audits, Vendor Sync, and Build

All commands run from `dev/qrKit/`:

```bash
# 1. Run full pytest suite (network sockets strictly blocked globally via block_network fixture)
python3 -m pytest -v

# 2. Run static AST offline, core-purity, Python 3.13+, and gettext f-string audit
python3 tools/audit_offline.py

# 3. Audit all 17 locale .po catalogs, placeholders, .mo compilation, and 17 manuals
python3 tools/check_i18n.py

# 4. Verify vendored Windows cp313/abi3 wheels against VENDOR_MANIFEST.json
python3 tools/vendor_sync.py --verify

# 5. Build clean dist/nvdaQrKit-1.0.0.nvda-addon + verify ZIP hygiene + print SHA-256
python3 tools/build.py
```

*(Note: For WSL headless testing, `segno==1.6.6` and `zxing-cpp==3.2.3` are installed locally in `.venv_deps/` alongside system `Pillow 13.0.0`, `polib 1.2.0`, and `pytest 9.2.0` so system Python stays clean.)*

---

## 4. Verification Results

- **Fix 2027-01-01 (2): core i18n + MessageDialog.** `core/i18n.py` + `translate=` nos formatadores; `__init__` registra o tradutor. Strings do núcleo (rótulos do resumo estruturado, warnings, tipo, posições, WCAG) agora nos 17 idiomas (573 msgids). `MessageDialog(buttons=...)` corrigido (4 chamadas). Pytest 84 passed, audit offline PASSED (29 files), check_i18n PASSED, vendor OK.
- **Fix 2027-01-01 (i18n):** `addonHandler.initTranslation()` added to all seven `ui/*.py` modules; before this, only `__init__.py` called it and the dialogs fell back to NVDA core's `builtins._` (English). Re-test in pt_BR: Hub and dialogs must speak Portuguese. Pytest 80 passed, offline AST audit PASSED, i18n audit PASSED after the change.

- **Pytest suite:** **80 passed, 0 failed** (`6.01s`, with session-wide `socket.socket` block active).
  - Unit tests (`test_generator`, `test_contrast_and_renderer`, `test_payloads`, `test_security`, `test_storage_and_config`, `test_bridge_and_workers`): **68 passed**.
  - Deterministic QR corpus integration test (`test_corpus_roundtrip`, 34 generated images covering versions 1–40, UTF-8, Pix, Wi-Fi, 6 rotations, 2px/3px/3000px sizes, Gaussian blur, JPEG q25/q40, dark-mode inverted, styled/logos, 2/4/6 multi-QR sheets with exact position labels, EXIF Orientation 6, and 5 adversarial/decompression-bomb images): **PASSED** (100% on clean/rotated/size/inverted/styled/multi/EXIF, >= 90% on degraded, 100% safe rejection on adversarial).
  - Batch scan, GlobalPlugin lifecycle, single-shortcut enforcement, layered Q-key mode, and AST offline audit (`test_batch_and_plugin`): **4 passed**.
  - Accessibility dialog checks (`test_dialogs_a11y`, unique mnemonics, labeled controls, safe default button, blocked URL, masked secrets): **4 passed**.
  - i18n + vendor + ZIP package build integration test (`test_i18n_and_build`): **2 passed**.
- **Offline & purity AST audit (`tools/audit_offline.py`):** **PASSED** (28 add-on Python files, zero forbidden network imports, `webbrowser` isolated to `open_safe_url()`, zero `imghdr`/`typing_extensions`, zero NVDA/wx imports in `core/`).
- **I18N audit (`tools/check_i18n.py`):** **PASSED** (all 17 languages × 324 POT strings + 17 manuals; 18 `manifest.ini` files validated with `ConfigObj`).
- **Build artifact:**
  - File: `dist/nvdaQrKit-1.0.0.nvda-addon`
  - Entries: `202` files (`manifest.ini`, `installTasks.py`, `COPYING.txt`, `THIRD_PARTY_LICENSES.txt`, 17 `.mo`, 17 translated `manifest.ini`, 17 `readme.html`, 119 verified `vendor/` files including `zxingcpp.pyd`, `msvcp140`, and Pillow `cp313-win_amd64` `.pyd` binaries; zero `.po`/`.pot`/`.md`/`__pycache__`).
  - Size: `4,628,038` bytes (`4.41 MB`).
  - SHA-256: `97f517cdf416a067a13215ff0508c81fa72a0409b2cc5157e81d60d8a153a393`

---

## 5. Pending Windows / NVDA 2026.3.3 Live Checks & Risks

Because this build was executed and validated headlessly on WSL2 Linux, the following Windows-native checks must be performed by the owner on **NVDA 2026.3.3 (Windows 10/11 64-bit)** before Add-on Store submission:

1. **Clean Portable NVDA 2026.3.3 Smoke Test (Airplane Mode + Firewall Outbound Block):**
   - Install `dist/nvdaQrKit-1.0.0.nvda-addon`, verify zero errors/warnings in `nvda.log`, confirm `vendor_init` logs `segno_available=True pillow_available=True zxing_available=True`.
   - Test PNG/SVG export, clipboard bitmap copy/paste into Word/Paint/WhatsApp Web, Explorer file `Ctrl+C` -> `NVDA+Control+Shift+Q` -> `L`, and drag-and-drop.
2. **Window / Screen Capture under Screen Curtain:**
   - Test `W` (Scan previous window) with Screen Curtain active on Chromium/Edge, Firefox, and PDF viewers (`PrintWindow` with `PW_RENDERFULLCONTENT` works on standard DirectComposition/Win32 windows, though DRM-protected banking/streaming apps may intentionally block OS capture).
3. **Real wxPython Dialog Focus, DPI Scaling & Speech Timing:**
   - Verify keyboard navigation, Tab order, `Esc` return-to-app focus, 125%/150% DPI layout, and language switching in at least `pt_BR`, `en`, `ar` (RTL), and `ja` (CJK).
4. **Future NVDA Python ABI Changes (NVDA 2027.1+):**
   - `zxing-cpp` uses `cp312-abi3` (forward-compatible with Python 3.13 and 3.14+), whereas `Pillow` is pinned to `cp313-win_amd64`. If a future NVDA release upgrades from Python 3.13 to 3.14+, update the Pillow wheel in `tools/vendor_sync.py` and re-sync.
