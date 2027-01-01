# Changelog — NVDA QR Kit

All notable changes to **NVDA QR Kit** (`nvdaQrKit`) are documented in this file.

## [1.0.0] — 2027-01-01

Initial stable release targeting **NVDA 2026.1+** (64-bit, Python 3.13+; tested on **NVDA 2026.3.3**).

### Fixed (pre-submission)

- **Modo estruturado (E-mail/Pix/etc.) gerava texto comum.** Ao escolher um tipo estruturado e preencher seus campos, o botão Gerar só consultava o assistente se o campo Conteúdo estivesse vazio. Com texto antigo no campo (ou digitado à mão), o QR saía do texto antigo — lido depois como texto comum, não como e-mail/Pix. Agora, em modo estruturado, os campos do assistente têm prioridade (rebuild do payload sempre que há campo preenchido) e a troca de tipo limpa o campo Conteúdo. Coberto por `tests/accessibility/test_generate_wizard.py`.
- **Fix do botão "Abrir no navegador" e de todos os diálogos de confirmação.** As quatro chamadas `gui.message.MessageDialog(...)` passavam a lista de botões como argumento posicional; a API do NVDA (2026.3.3+) só a aceita como keyword `buttons=`. Resultado: `TypeError: MessageDialog.__init__() takes from 3 to 5 positional arguments but 6 were given` a cada clique — o botão não fazia nada. Corrigido em `ui/decode_result_dialog.py`, `ui/favorites_dialog.py` (2x) e `ui/settings_panel.py`.
- **Strings do núcleo (`core/`) agora traduzidas.** Estavam hardcoded em inglês porque `core/` é puro (sem `addonHandler`, sem `_`). Novo `core/i18n.py`: registro de tradutor (`set_translator`) + parâmetro explícito `translate=` em `format_structured_summary`, `compare_payloads`, `analyze_payload`, `analyze_url`, `parse_pix_emv`, `payload_kind_label` e `format_generation_summary`. O `__init__.py` registra `_` logo após `initTranslation()`; os diálogos passam `translate=_`. Cobre os rótulos da janela de informações (Tipo/Esquema/Domínio/Caminho/Status), valores (not specified)/(none)/Hidden for security, warnings de segurança, tipo de payload, posições espaciais (Superior esquerdo, Centro), classificação WCAG e a opção 'abrir sem senha' do Wi-Fi. 17 idiomas, 573 strings no POT (eram 324). Pureza do `core/` preservada (auditoria AST PASSED).
- **Localization of all dialog and settings strings.** Every UI module (`ui/hub_dialog.py`, `ui/generate_dialog.py`, `ui/decode_result_dialog.py`, `ui/favorites_dialog.py`, `ui/compare_dialog.py`, `ui/batch_scan_dialog.py`, `ui/settings_panel.py`) now calls `addonHandler.initTranslation()` at import time. Previously only the package `__init__.py` called it, so the dialogs' `_()` calls resolved to NVDA core's `builtins._` (English) instead of the add-on's own catalog — the Hub and every dialog spoke English even when NVDA was in Brazilian Portuguese. Now all 17 locales apply to the whole interface.

### Added

- **100% Offline Architecture:**
  - Bundled verified Windows `cp313-win_amd64` / `cp312-abi3-win_amd64` / pure-Python wheels (`Segno 1.6.6`, `zxing-cpp 3.2.3`, `Pillow 13.0.0`) with SHA-256 verification in `vendor/VENDOR_MANIFEST.json`, isolated `vendor_loader.py` (zero global `PATH`/`sys.path` pollution), and graceful fallback to pure-Python Segno generation if native extensions fail to load.
  - Verified zero network access via session-wide `block_network` pytest fixture and static AST offline audit (`tools/audit_offline.py`).
- **Command Economy & Ergonomic Shortcuts:**
  - Single default global shortcut: `NVDA+Control+Shift+Q` opens the **NVDA QR Kit Hub** with direct single-letter keys (`G`, `F`, `L`, `W`, `S`, `O`, `B`, `C`, `V`, `H`, `R`, `P`), `Ctrl+V`, `F1`, `Esc`, and drag-and-drop.
  - Optional **Layered Q-key command mode** (`useLayeredKeyMode`) for headless two-step commands with audio cues and Escape/timeout cancellation.
  - All individual actions exposed unbound under category `NVDA QR Kit` in NVDA Input Gestures; hazardous neighbors `NVDA+Control+Shift+R` and `+C` intentionally never bound.
- **QR Code Generation, Wizards & Visual Customization:**
  - Four text sources (manual entry, active selection, clipboard, navigator object) plus guided structured wizards: Free Text, URL, Wi-Fi (automatic escaping), static Pix BR Code (EMVCo MPM + CPF/CNPJ/email/E.164/UUID validation + ASCII normalization + CRC16-CCITT), vCard 3.0, Geo, Email (`mailto:`), Phone (`tel:`), SMS (`smsto:`), and Calendar Event (`VEVENT`).
  - Full parameters: ECC `L`/`M`/`Q`/`H`, scale 2–40, quiet zone 0–16 (ISO < 4 warning), fixed version 1–40 or Auto, explicit UTF-8 ECI.
  - Visual customization: 4 module shapes (`square`, `rounded`, `dots`, `diamond`), 3 corner eye styles (`square`, `rounded`, `circle`), 5 built-in presets plus user custom presets, WCAG 2.1 contrast calculation & inverted polarity detection, central raster logo with automatic ECC `H` promotion, protective padding, 18% warning, 22% hard cap, and SVG logo rejection.
  - Outputs: Copy PNG bitmap to clipboard, Save PNG, Save accessible vector SVG (`<title>`/`<desc>`), Export Unicode half-block text and Unicode Braille (`U+2800`–`U+28FF`), plus objective non-visual image summary and automatic local round-trip verification via `zxing-cpp`.
- **Multi-Source Offline QR Decoding:**
  - Decode from image files (`PNG`, `JPEG`, `WebP`, `BMP`, `GIF`, `TIFF`), clipboard bitmaps or copied Explorer image files, drag-and-drop, active/previous window (`PrintWindow` with `PW_RENDERFULLCONTENT` for Screen Curtain compatibility), full screen, and current navigator object.
  - Multi-pass `ZxingCppBackend` with EXIF orientation transpose, decompression-bomb protection (40 MP limit), file-size cap, deduplication, and 3×3 spatial position labels for multi-QR images.
  - Batch scanning of multiple files or folders (recursive option) with background progress announcements, cancellation, and TXT/CSV/JSON report exports.
  - **Compare Two QRs** tool supporting files, clipboard, saved favorites, and raw text with structured diffing.
- **Security & Privacy:**
  - Fail-closed URL allowlist (`https`/`http` only); permanent blocking of `javascript:`, `data:`, `file:`, `vbscript:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, local Windows paths, UNC paths, and unknown schemes.
  - Obfuscation, bidirectional override (`U+202E`), embedded credentials (`user@real-host`), punycode (`xn--`), mixed-script homograph, and URL shortener warnings.
  - Default `Enter` in decode results always copies content; opening a safe URL requires explicit button + confirmation dialog showing scheme and real domain.
  - Offline Pix BR Code EMV TLV + CRC16-CCITT structural validator.
  - Masked Wi-Fi passwords and `otpauth://` 2FA secrets in speech, UI, and batch reports, with configurable timed clipboard auto-clear (default 30s).
  - Strictly opt-in History (disabled by default, stored in NVDA base profile `profiles[0]`, excludes sensitive items by default, immediate wipe option) and explicitly managed Favorites with portable JSON export/import.
  - Strictly sanitized logging (`safe_log`) and NVDA secure desktop guards.
- **Internationalization & Documentation:**
  - Complete UI translations (`nvda.po` / `nvda.mo`), translated `manifest.ini`, and comprehensive didactic user manuals (`readme.md` -> accessible HTML5 `readme.html`) in 17 languages: `ar`, `de`, `en`, `es`, `fr`, `it`, `ja`, `ko`, `nl`, `pl`, `pt_BR`, `pt_PT`, `ru`, `sv`, `tr`, `zh_CN`, `zh_TW`.
