# NVDA QR Kit — User Manual

**Author:** Melhym Quemel  
**Version:** 1.0.0  
**Compatibility:** NVDA 2026.1 or later (64-bit, Python 3.13+; tested up to NVDA 2026.3.3)  
**License:** GNU General Public License v2.0 (GPL-2.0)

---

## 1. Overview and 100% Offline Guarantee

**NVDA QR Kit** is a complete, accessible, **100% offline** QR Code toolkit for NVDA. It empowers blind and low-vision users to both **read** QR codes safely from files, screenshots, clipboard, or live windows and **create** high-quality, visually polished, self-verified QR codes in PNG, SVG, Unicode text, or Unicode Braille — with full non-visual feedback and zero internet traffic.

### What NVDA QR Kit Guarantees

- **100% offline operation:** Every generation, visual rendering, contrast calculation, EMV/CRC16 Pix verification, and QR decoding step runs locally on your computer. The add-on never transmits any text, image, password, link, or usage statistics over the network.
- **Zero automatic execution:** Reading a QR code **never** automatically opens a browser, local file, dialer, email app, or system command. Pressing `Enter` in the results dialog always copies the text — never opens a link.
- **Privacy by default:** History is **disabled by default** (no `history.json` file exists on disk unless you opt in). Wi-Fi passwords and 2FA secrets (`otpauth://`) are hidden on screen, masked in speech, excluded from history by default, and protected by optional timed clipboard clearing.
- **Sanitized logging:** No QR text, URLs, passwords, Pix keys, clipboard contents, or personal file paths are ever written to `nvda.log`.

### Honest Limitations (What NVDA QR Kit Does Not Promise)

- **Not an antivirus or online anti-phishing filter:** Confirming that a QR link uses `https://` proves the protocol is encrypted and not an active script scheme, but it cannot guarantee that the destination website is trustworthy. Always inspect the announced destination domain before choosing to open a link.
- **Offline Pix validation checks structure, not bank databases:** Verifying the EMVCo TLV structure and recalculating the CRC16-CCITT checksum proves the Pix BR Code was not corrupted or truncated, but does not query the Central Bank (DICT) or verify the recipient's identity online.
- **Cannot isolate malware already running on Windows:** Timed clipboard auto-clear narrows the window during which copied secrets remain on the clipboard, but cannot stop malicious software already monitoring your Windows clipboard or disk.

---

## 2. Installation and Requirements

- **NVDA:** Version **2026.1** or newer (64-bit Windows 10 or Windows 11). Tested on **NVDA 2026.3.3**.
- **Dependencies:** All required libraries (`Segno`, `zxing-cpp`, and `Pillow`) are bundled locally inside the add-on package. No internet connection, external Python installation, or Visual C++ 2013 redistributable is required.
- **Installation:** Install from the official NVDA Add-on Store, or open the `.nvda-addon` file directly with NVDA running and confirm the prompt.

---

## 3. Keyboard Shortcuts and Command Economy

NVDA QR Kit follows a strict **single-shortcut policy** to avoid colliding with NVDA core commands or other add-ons. In particular, NVDA QR Kit intentionally **never** binds `NVDA+Control+Shift+R` or `NVDA+Control+Shift+C`, because mistyping Shift near `NVDA+Control+R` (revert configuration) or `NVDA+Control+C` (save configuration) is hazardous.

### Default Global Shortcut

| Shortcut | Action |
| --- | --- |
| `NVDA+Control+Shift+Q` | Opens the **NVDA QR Kit Hub** (or activates Layered Q-key command mode if enabled in Settings). |

### Hub Direct Single-Letter Shortcuts

When you press `NVDA+Control+Shift+Q`, NVDA QR Kit captures your current context (active window, selected text, navigator object, and clipboard image status) and opens the Hub immediately. Inside the Hub, you can navigate with `Tab` or press any action letter directly — giving you instant two-step sequences like `NVDA+Control+Shift+Q` followed by `G` or `L`:

| Key in Hub | Action |
| --- | --- |
| `G` | Open **Generate QR** dialog (prefilled from selection, clipboard, or navigator object). |
| `F` | **Read QR from file** (PNG, JPEG, WebP, BMP, GIF, TIFF). |
| `L` | **Read QR from clipboard** (works with copied screenshots/images AND image files copied with `Ctrl+C` in File Explorer). |
| `W` | **Scan previous window** (scans the window that had focus right before opening the Hub; Screen Curtain compatible). |
| `S` | **Scan entire screen** for QR codes. |
| `O` | **Scan current navigator object** bounding box for QR codes. |
| `B` | Open **Batch Scan** dialog (multiple files or folder with optional subfolders). |
| `C` | Open **Compare Two QRs** dialog. |
| `V` | Open **Favorites** manager. |
| `H` | Open **History** dialog (visible when History is enabled in Settings). |
| `R` | **Repeat last decoded result** aloud. |
| `P` | Open **NVDA QR Kit Preferences** in NVDA Settings. |
| `Ctrl+V` | Immediately read a QR code from the clipboard. |
| `F1` | Open this user manual in your active NVDA language. |
| `Esc` | Close the Hub and return focus to your previous application. |

### Optional Layered Q-Key Mode (No Hub Window)

If you prefer a JAWS-style headless command layer without opening the Hub dialog, enable **Use layered Q-key command mode on NVDA+Control+Shift+Q** in **NVDA Preferences -> Settings -> NVDA QR Kit**. Pressing `NVDA+Control+Shift+Q` then plays a brief high tone and waits up to 6 seconds for a single letter (`Q` Hub, `G` generate, `L` clipboard, `F` file, `W` window, `S` screen, `O` object, `B` batch, `C` compare, `V` favorites, `H` history, `R` repeat, `P` preferences, or `Esc` to cancel).

### Customizing Direct Shortcuts

Every individual NVDA QR Kit command (including instant **Quick Generate from Selection / Clipboard / Navigator Object** and **Copy Last Result**) is registered without a default gesture under the **NVDA QR Kit** category in **NVDA Menu -> Preferences -> Input Gestures**, so you can assign personal one-stroke shortcuts to your favorite workflows at any time.

### Common Dialog Shortcuts

| Shortcut | Behavior |
| --- | --- |
| `Enter` | Triggers the **safe default button** (in Generate: **Generate QR**; in Decode Results: **Copy content** — never opens a link!). |
| `Esc` | Closes the dialog or cancels a running batch scan. |
| `Ctrl+V` | (In Hub and Decode Results) Immediately reads a QR image or file from the clipboard. |
| `Ctrl+Shift+C` | (In Generate dialog) Copies the generated QR PNG image to the clipboard. |
| `Ctrl+S` | (In Generate dialog) Opens "Save PNG file...". |
| `Ctrl+C` | (In lists: Decode Results, Favorites, History) Copies the selected item's content. |
| `Delete` | (In Favorites and History) Deletes the selected item after confirmation. |
| `F1` | Opens this manual. |

---

## 4. Step-by-Step Practical Guides

### Example 1: Paying and Receiving with Pix (BR Code — 100% Offline Verification)

#### Reading a Pix QR Code on a Website, PDF, or Clipboard

1. If a Pix QR code is displayed in your browser or PDF viewer, press `NVDA+Control+Shift+Q` followed by `W` (**Scan previous window**). Alternatively, copy the image (`Right-click -> Copy image`) or copy an image file in File Explorer (`Ctrl+C`) and press `NVDA+Control+Shift+Q`, then `L`.
2. NVDA announces a concise, safe summary, for example:  
   `"1 QR code read: Valid Pix (Static), recipient Padaria Central, amount BRL 24.50. Opening details."`
3. In the **Decoded QR Result** dialog, arrow through **Structured summary** to inspect:
   - **Validation:** `Valid EMV structure, CRC16 verified` (or an explicit warning if the CRC16 checksum is invalid or corrupted!).
   - **Pix type:** Static or Dynamic.
   - **Recipient, City, Amount, Pix key / Dynamic URL, and TxID.**
4. Press `Enter` (**Copy content**) or `Alt+P` (**Copy Pix Copy and Paste**) to copy the verified EMV string to your clipboard and paste it into your banking app.

#### Creating Your Own Static Pix QR Code

1. Press `NVDA+Control+Shift+Q`, then `G` to open **Generate QR Code**.
2. In **Content type**, select **Pix static (BR Code)**.
3. Fill in the guided fields:
   - **Pix key:** CPF (11 digits, check digits verified), CNPJ (14 digits), email address, E.164 phone (`+5521999998888`), or random UUID key.
   - **Recipient name** (automatically normalized to BACEN ASCII up to 25 characters) and **City** (up to 15 characters).
   - **Amount in BRL** (leave blank for open amount) and optional **TxID** (defaults to `***`).
4. Press **Build content from wizard fields** (or go straight to **Generate QR** with `Enter`). NVDA QR Kit computes the exact EMVCo TLV string and CRC16-CCITT checksum, generates the QR image, decodes it back locally with `zxing-cpp` to certify 100% accuracy, and announces the dimensions and WCAG contrast ratio.
5. Press `Ctrl+Shift+C` to copy the QR image, `Ctrl+S` to save PNG, `Alt+S` to save print-ready SVG, or `Alt+V` to save it in **Favorites** for quick reuse.

---

### Example 2: Sharing and Reading Wi-Fi Networks Safely

#### Reading a Wi-Fi QR Code Without Exposing the Password Aloud

1. Scan a Wi-Fi QR image from file (`F`), clipboard (`L`), or drag-and-drop it onto the Hub.
2. NVDA speaks: `"1 QR code read: Wi-Fi network Office_5G, security WPA. Password hidden."` Notice that the password is **never spoken automatically**, protecting your privacy in shared spaces or voice calls.
3. In **Decoded QR Result**, the raw content also masks the password (`P:********`).
4. Press `Alt+K` (**Copy key/secret**) to copy only the Wi-Fi password. NVDA announces:  
   `"Secret copied to clipboard. It will be cleared automatically in 30 seconds."`
5. Paste the password into Windows Wi-Fi settings. After 30 seconds (configurable in Settings), NVDA QR Kit checks whether your clipboard still holds that password and automatically clears it.
6. If you need to read the password character by character with speech or Braille, check **Show hidden secret on screen** (`Alt+H`).

#### Creating a Wi-Fi QR Code for Guests

1. Open **Generate QR Code** (`NVDA+Control+Shift+Q`, then `G`).
2. Select **Wi-Fi network** in **Content type**.
3. Enter the **SSID**, choose **WPA/WPA2/WPA3**, **WEP**, or **Open**, enter the password (masked field), and optionally check **Hidden network**. Special characters (`;`, `:`, `,`, `\`, `"`) are escaped automatically.
4. Press `Enter` to generate and verify, then save as PNG or SVG to print or share.

---

### Example 3: Scanning a Boleto, 2FA, or WhatsApp Web QR Directly on Screen

NVDA QR Kit can capture the active window using Windows `PrintWindow` (`PW_RENDERFULLCONTENT`), which reads window contents **even when NVDA's Screen Curtain is turned on**:

1. Focus the browser tab, bank portal, WhatsApp Web, Discord, or PDF displaying the QR code.
2. Press `NVDA+Control+Shift+Q`, then press:
   - `W` to scan the **previous active window** (recommended for browsers and PDFs, works with Screen Curtain);
   - `S` to scan the **entire screen**; or
   - `O` to scan only the **current NVDA navigator object** (ideal when your navigator cursor is positioned on a specific image).
3. If multiple QR codes appear on the same screen or document, the results dialog opens a list showing each QR's **Type**, **Summary**, **Position** (such as `Top-left`, `Center`, `Bottom-right`), and **Security** status. Use Up/Down arrows in the list to inspect each QR without losing focus.

---

### Example 4: Transferring Text or Links Between Computer and Smartphone

1. Select any text or URL in Notepad, Word, or your browser (or copy it to the clipboard).
2. Press `NVDA+Control+Shift+Q`, then `G`. The **Content** field is automatically prefilled from your selection (priority: Selection -> Clipboard -> Navigator Object).
3. Press `Enter` to generate and verify. Low-vision users or sighted colleagues can scan the visual preview directly, or press `Ctrl+Shift+C` to copy the PNG bitmap and paste it into WhatsApp, Word, or email.
4. For even faster one-stroke workflows, assign a personal gesture in **NVDA Input Gestures -> NVDA QR Kit** to **Quickly generate QR from selected text and copy image to clipboard**.

---

### Example 5: Spotting Suspicious Links and Malicious QR Codes

Malicious QR codes ("quishing") frequently attempt to run scripts, launch local Windows handlers, disguise domains, or hide behind shorteners. NVDA QR Kit enforces a **fail-closed** security policy:

- **Blocked permanently (cannot be opened):** `javascript:`, `data:`, `file:`, `vbscript:`, `blob:`, `about:`, `ms-msdt:`, `search-ms:`, `shell:`, `cmd:`, `ftp:`, local Windows paths (`C:\...`), UNC network shares (`\\server\share`), and any unknown custom URI scheme — even if obfuscated with mixed case, tabs, or spaces. The **Open in browser** button turns disabled with **"Opening blocked for security"**.
- **Spoofing warnings highlighted clearly:**
  - **Embedded credentials (`https://mybank.com@scam.xyz`):** Alerts you and displays the true destination domain (`scam.xyz`).
  - **Punycode / Homograph IDNs (`xn--...` or mixed Latin + Cyrillic letters):** Displays the literal punycode host and warns against look-alike domains.
  - **Invisible or bidirectional override characters (`U+202E`):** Explicitly warns that hidden text-reversing control characters were found.
  - **URL shorteners (`bit.ly`, `tinyurl.com`, `t.co`, `qrco.de`, etc.):** Warns that the true final destination cannot be checked offline.
  - **Unencrypted `http://`:** Warns that the connection is not HTTPS.
- **Explicit two-step opening:** Pressing `Enter` always copies text. To open an allowed `https://` or `http://` link, press `Alt+O` (**Open in browser...**), carefully review the confirmation dialog announcing the exact **Scheme**, **Destination domain**, and any warnings, and confirm **Yes**.

---

### Example 6: Custom Visual Styling, Presets, and Central Logos (Verified Without Sight)

Blind users can confidently create visually attractive, branded QR codes without guessing whether a camera will be able to scan them:

1. In **Generate QR Code**, pick an **Appearance preset**:
   - **High Contrast Standard:** Black on white (21:1 WCAG contrast), ECC M, scale 10.
   - **Vector Print (SVG):** ECC Q, crisp vector styling for printed documents.
   - **Large Poster:** Scale 24, quiet zone 6, high resolution for wall signs.
   - **Safe Central Logo (ECC H):** Dark navy on white, rounded modules and eyes, ECC H (30% error recovery).
   - **Low Vision (Yellow on Black):** High-visibility inverted polarity (19.6:1 contrast).
2. Press **Advanced appearance and error options...** (`Alt+A`) to customize:
   - **Error correction (`L`, `M`, `Q`, `H`)**, **Scale (2–40 px/module)**, **Quiet zone (0–16 modules; warns below ISO minimum 4)**, **Fixed version (Auto or 1–40)**, and **Explicit UTF-8 ECI**.
   - **Colors (hex):** Live WCAG contrast ratio readout warns if contrast falls below `4.5:1` or if polarity is inverted.
   - **Module shape** (`Square`, `Rounded`, `Dots`, `Diamonds`) and **Corner eye style** (`Square`, `Rounded`, `Circular`).
   - **Central logo:** Accepts only raster images (`PNG`, `JPEG`, `BMP`, `WebP` — SVG logos are strictly rejected for security). Adding a logo automatically raises error correction to **H (30%)**, adds a protective background margin, warns above **18%** coverage, and enforces a hard **22%** safety cap.
3. Click **Generate QR**. NVDA QR Kit runs a real local decode check on the rendered PNG using `zxing-cpp` and writes an objective report in **Generated image summary**: verification pass/fail, exact pixel dimensions, QR version, suggested print size in centimeters at 300 DPI, recommended scanning distance, contrast ratio, and exact logo coverage percentage.
4. Click **Save custom preset...** (`Alt+U`) to store your own color/style combination for future use.

---

### Example 7: Batch Scanning Folders and Exporting Reports

1. Press `NVDA+Control+Shift+Q`, then `B` to open **Batch Scan** (or drag and drop multiple image files onto the Hub).
2. Use **Add files...** (`Alt+F`) or **Select folder...** (`Alt+O`), and optionally check **Include subfolders** (`Alt+B`).
3. Press **Start batch scan** (`Enter`). Processing runs in a background thread so NVDA never freezes, announcing progress periodically. Press `Esc` or **Cancel scan** (`Alt+A`) to stop early.
4. Browse the results list (`Alt+R`). Press **Inspect selected** (`Alt+I`) to open any file's full **Decoded QR Result** dialog.
5. Export the full batch report as **TXT** (`Alt+T`), **CSV** (`Alt+C`), or **JSON** (`Alt+J`). Sensitive passwords and 2FA secrets remain masked in exported reports.

---

### Example 8: Comparing Two QR Codes

Want to verify whether a printed sticker, invoice, or QR sent by someone else matches your official Pix code or website?

1. Press `NVDA+Control+Shift+Q`, then `C` to open **Compare Two QRs**.
2. For **QR 1** and **QR 2**, choose any combination of **Image file**, **Clipboard image**, **Saved favorite**, or **Raw text**.
3. Press `Enter` (**Compare QRs**). NVDA immediately announces whether they are **Identical** or lists every exact difference — such as changed URL domain, altered Pix recipient, different Pix key, changed amount, or invalid CRC16!

---

### Example 9: Structured Wizards and Unicode Text / Braille Export

In **Generate QR Code -> Content type**, you also have guided wizards for:
- **Contact (vCard 3.0):** Name, phone, email, organization, website, note.
- **Location (Geo):** Latitude, longitude, and optional place label (`geo:`).
- **Email (`mailto:`):** Recipient, subject, and body.
- **Phone (`tel:`)** and **SMS (`smsto:`)**.
- **Calendar Event (`BEGIN:VEVENT`):** Title, start/end timestamps (`YYYYMMDD` or `YYYYMMDDTHHMMSS`), location, description.

After generating any QR code, **Export text / Braille...** (`Alt+B`) lets you copy or save:
- **Unicode half-block text** (`█`, `▀`, `▄`) for terminals and plain-text notes.
- **Unicode Braille (`U+2800`–`U+28FF`)** for tactile/educational exploration or embossing. *Honest note: a standard 40-cell refreshable Braille display shows only one line at a time and cannot display an entire 2D QR matrix simultaneously, nor does Braille text replace a PNG/SVG image for smartphone cameras.*

---

### Example 10: Favorites and Opt-In History

- **Favorites (`NVDA+Control+Shift+Q`, then `V`):** Explicitly save frequently used QR codes (your Pix, Wi-Fi guest network, business vCard, website). Regenerate with one press of `Enter`, copy (`Ctrl+C`), rename (`Alt+R`), delete (`Delete`), or back up and transfer across computers with **Export JSON...** (`Alt+X`) and **Import JSON...** (`Alt+I`).
- **History (`NVDA+Control+Shift+Q`, then `H`):** Off by default. Enable it only if desired in **NVDA Settings -> NVDA QR Kit**. Sensitive Wi-Fi and 2FA codes are excluded by default, retention is capped (default 30 items), and you can wipe all history immediately via **Clear all history** or when turning the setting off.

---

## 5. Settings Reference

Open **NVDA Menu -> Preferences -> Settings -> NVDA QR Kit** (or press `NVDA+Control+Shift+Q`, then `P`):

- **Default error correction level:** `L` (7%), `M` (15%, recommended), `Q` (25%), or `H` (30%).
- **Default module scale:** 2 to 40 pixels per module (default `10`).
- **Default quiet zone:** 0 to 16 modules (default `4`, ISO minimum).
- **Default appearance preset:** Built-in or custom saved preset.
- **Automatically verify generated QR codes locally:** Enabled by default; round-trip decodes every generated PNG with `zxing-cpp`.
- **Play subtle progress tones:** Enabled by default; plays discreet tones during longer scans and layered key mode.
- **Maximum image file size to decode (MB):** 1 to 50 MB (default `20` MB; decompression-bomb guard also rejects images above 40 megapixels).
- **Auto-clear copied secrets from clipboard after (seconds):** 0 to 300 seconds (default `30`; set `0` to disable).
- **Use layered Q-key command mode on NVDA+Control+Shift+Q:** Disabled by default (Hub opens directly).
- **Enable local QR history:** Disabled by default (stored in the NVDA base profile so profile switches never toggle privacy accidentally).
- **Maximum history items to keep:** 5 to 200 items (default `30`).
- **Exclude sensitive codes from history:** Enabled by default.
- **Clear saved history now:** Immediately deletes `history.json` from disk.

All user data (`favorites.json`, `presets.json`, and opt-in `history.json`) is stored inside `<NVDA configPath>\nvdaQrKit\`, ensuring full compatibility with both installed and portable NVDA copies.

---

## 6. Troubleshooting

- **"No QR code found in the image":** Verify that the QR code is not cut off at the edges and includes a clear border (quiet zone). For small images on web pages, try zooming the page (`Ctrl++`) and scanning the window again (`W`).
- **Window scan returns nothing on a protected DRM app:** Some protected video/banking apps block OS window capture. Take a screenshot to the clipboard or save the QR image and read it via `L` (clipboard) or `F` (file).
- **Generated QR failed local readability verification:** Lower the central logo percentage (stay at or below 16–18%), choose a higher-contrast color pair (target >= 4.5:1), or switch back to square modules.
- **NVDA Secure Desktop (UAC / Lock Screen):** File dialogs, disk writes, screen capture, and external browser launches are intentionally disabled on the Windows secure desktop for security.

---

## 7. License and Third-Party Credits

NVDA QR Kit is free software licensed under the **GNU General Public License v2.0** (`COPYING.txt`).

Bundled offline runtime libraries (full license notices in `THIRD_PARTY_LICENSES.txt`):
- **Segno 1.6.6** — BSD-3-Clause (pure-Python ISO/IEC 18004 QR encoder).
- **zxing-cpp 3.2.3** — Apache-2.0 (offline multi-QR C++ decoder).
- **Pillow 13.0.0** — MIT-CMU (offline raster image loading, EXIF correction, and custom QR rendering).
