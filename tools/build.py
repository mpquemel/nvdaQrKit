#!/usr/bin/env python3
"""Standalone AddonTemplate-compatible build tool for NVDA QR Kit.

Performs:
1. Root addon/manifest.ini generation from manifest.ini.tpl + buildVars.py
2. Gettext .pot extraction (into build/nvda.pot, never packaged into the .nvda-addon)
3. .po -> .mo compilation via polib + GNUTranslations verification
4. Translated addon/locale/<lang>/manifest.ini generation from manifest-translated.ini.tpl
5. Accessible HTML5 rendering (with style.css & RTL support) for all 17 addon/doc/<lang>/readme.md
6. Vendor integrity check against vendor/VENDOR_MANIFEST.json
7. Clean .nvda-addon ZIP packaging into dist/nvdaQrKit-1.0.0.nvda-addon + strict zip audit + SHA-256
"""

from __future__ import annotations

import argparse
import ast
import gettext
import glob
import hashlib
import html
import json
import os
import re
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    import polib
except ImportError as exc:
    raise SystemExit("polib is required to compile .po files: pip install polib") from exc


REPO_ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = REPO_ROOT / "addon"
DIST_DIR = REPO_ROOT / "dist"
BUILD_DIR = REPO_ROOT / "build"
STYLE_CSS_PATH = REPO_ROOT / "style.css"
VENDOR_DIR = ADDON_DIR / "globalPlugins" / "nvdaQrKit" / "vendor"

RTL_LANGUAGES = {"ar", "fa", "he", "ur"}

EXCLUDED_DIRS = {"__pycache__", ".pytest_cache", ".git"}
# NOTE: .pyd and .dll inside vendor/ MUST be kept for Windows NVDA runtime!
# Source translation/doc files (.po, .pot, .md) and bytecode (.pyc/.pyo) are strictly excluded.
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".po", ".pot", ".md", ".tmp"}
EXCLUDED_FILES = {".DS_Store", "Thumbs.db"}


def load_build_vars():
    """Import buildVars.py from the repository root."""
    root_str = str(REPO_ROOT)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)
    import buildVars  # type: ignore

    return buildVars


def generate_manifest(build_vars) -> Path:
    """Render addon/manifest.ini from manifest.ini.tpl and buildVars.addon_info."""
    tpl_path = REPO_ROOT / "manifest.ini.tpl"
    tpl_text = tpl_path.read_text(encoding="utf-8")
    info = dict(build_vars.addon_info)
    if info.get("addon_updateChannel") is None:
        info["addon_updateChannel"] = "None"
    rendered = tpl_text.format(**info)
    out_path = ADDON_DIR / "manifest.ini"
    out_path.write_text(rendered, encoding="utf-8", newline="\n")
    return out_path


def _extract_str_constant(node: ast.AST) -> Optional[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def extract_pot(build_vars) -> Path:
    """Extract translatable messages from i18nSources into build/nvda.pot."""
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    pot_path = BUILD_DIR / "nvda.pot"

    pot = polib.POFile()
    info = build_vars.addon_info
    pot.metadata = {
        "Project-Id-Version": f"{info['addon_name']} {info['addon_version']}",
        "Report-Msgid-Bugs-To": info["addon_author"],
        "MIME-Version": "1.0",
        "Content-Type": "text/plain; charset=UTF-8",
        "Content-Transfer-Encoding": "8bit",
        "Language": "",
    }

    seen: Dict[Tuple[Optional[str], str, Optional[str]], polib.POEntry] = {}

    source_files: List[Path] = []
    for pattern in build_vars.i18nSources:
        for match in sorted(glob.glob(str(REPO_ROOT / pattern))):
            p = Path(match)
            if p.is_file() and p not in source_files:
                source_files.append(p)

    for src in source_files:
        rel = src.relative_to(REPO_ROOT).as_posix()
        source_text = src.read_text(encoding="utf-8")
        tree = ast.parse(source_text, filename=rel)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func_name = None
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr

            if func_name == "_" and len(node.args) >= 1:
                if isinstance(node.args[0], ast.JoinedStr):
                    raise ValueError(f"Forbidden f-string inside _() at {rel}:{node.lineno}")
                msgid = _extract_str_constant(node.args[0])
                if msgid:
                    key = (None, msgid, None)
                    entry = seen.get(key)
                    if entry is None:
                        entry = polib.POEntry(msgid=msgid, msgstr="")
                        seen[key] = entry
                        pot.append(entry)
                    entry.occurrences.append((rel, str(node.lineno)))
            elif func_name == "ngettext" and len(node.args) >= 2:
                singular = _extract_str_constant(node.args[0])
                plural = _extract_str_constant(node.args[1])
                if singular and plural:
                    key = (None, singular, plural)
                    entry = seen.get(key)
                    if entry is None:
                        entry = polib.POEntry(
                            msgid=singular,
                            msgid_plural=plural,
                            msgstr_plural={0: "", 1: ""},
                        )
                        seen[key] = entry
                        pot.append(entry)
                    entry.occurrences.append((rel, str(node.lineno)))

    pot.save(str(pot_path))
    return pot_path


def _escape_ini_triple(text: str) -> str:
    return text.replace('"""', '\\"\\"\\"')


def compile_locales(build_vars=None) -> List[str]:
    """Compile all addon/locale/<lang>/LC_MESSAGES/nvda.po into nvda.mo + translated manifest.ini."""
    locale_root = ADDON_DIR / "locale"
    compiled: List[str] = []
    if not locale_root.is_dir():
        return compiled

    tpl_trans_path = REPO_ROOT / "manifest-translated.ini.tpl"
    tpl_trans = tpl_trans_path.read_text(encoding="utf-8") if tpl_trans_path.is_file() else ""
    info = dict(build_vars.addon_info) if build_vars is not None else {}

    for lang_dir in sorted(locale_root.iterdir()):
        if not lang_dir.is_dir():
            continue
        po_path = lang_dir / "LC_MESSAGES" / "nvda.po"
        if not po_path.is_file():
            continue
        mo_path = lang_dir / "LC_MESSAGES" / "nvda.mo"
        po = polib.pofile(str(po_path))
        po.save_as_mofile(str(mo_path))

        with open(mo_path, "rb") as fh:
            trans = gettext.GNUTranslations(fh)

        if tpl_trans and info:
            summary_t = trans.gettext(info["addon_summary"]).replace('"', '\\"')
            desc_t = _escape_ini_triple(trans.gettext(info["addon_description"]))
            chg_t = _escape_ini_triple(trans.gettext(info["addon_changelog"]))
            manifest_out = lang_dir / "manifest.ini"
            manifest_out.write_text(
                tpl_trans.format(
                    addon_summary=summary_t,
                    addon_description=desc_t,
                    addon_changelog=chg_t,
                ),
                encoding="utf-8",
                newline="\n",
            )

        compiled.append(lang_dir.name)
    return compiled


def _slugify(text: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower(), flags=re.UNICODE)
    slug = re.sub(r"[\s_-]+", "-", slug).strip("-")
    return slug or "section"


def _render_inline(text: str) -> str:
    """Render inline markdown: code spans, links, bold, italic."""
    code_tokens: List[str] = []

    def _stash_code(match: re.Match) -> str:
        idx = len(code_tokens)
        code_tokens.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", _stash_code, text)
    escaped = html.escape(text)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    for idx, token in enumerate(code_tokens):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", token)
    return escaped


def markdown_to_html(md_text: str, lang: str) -> str:
    """Convert Markdown manual to accessible, valid semantic HTML5 with embedded style.css."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    body_parts: List[str] = []
    toc_items: List[Tuple[str, str]] = []
    title = "NVDA QR Kit"
    used_slugs: Dict[str, int] = {}

    def unique_slug(raw: str) -> str:
        base = _slugify(raw)
        count = used_slugs.get(base, 0)
        used_slugs[base] = count + 1
        return base if count == 0 else f"{base}-{count}"

    i = 0
    n = len(lines)
    in_code = False
    code_lines: List[str] = []
    para_buf: List[str] = []

    def flush_paragraph(buf: List[str]) -> None:
        if not buf:
            return
        joined = " ".join(s.strip() for s in buf if s.strip())
        if joined:
            body_parts.append(f"<p>{_render_inline(joined)}</p>")
        buf.clear()

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_paragraph(para_buf)
            if in_code:
                body_parts.append(
                    "<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>"
                )
                code_lines.clear()
                in_code = False
            else:
                in_code = True
            i += 1
            continue

        if in_code:
            code_lines.append(line)
            i += 1
            continue

        if not stripped:
            flush_paragraph(para_buf)
            i += 1
            continue

        if re.match(r"^-{3,}$", stripped) or re.match(r"^\*{3,}$", stripped):
            flush_paragraph(para_buf)
            body_parts.append("<hr>")
            i += 1
            continue

        heading_match = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading_match:
            flush_paragraph(para_buf)
            level = len(heading_match.group(1))
            heading_text = heading_match.group(2).strip()
            slug = unique_slug(heading_text)
            if level == 1 and title == "NVDA QR Kit":
                title = heading_text
                body_parts.append(f'<h1 id="{slug}">{_render_inline(heading_text)}</h1>')
            else:
                if level == 2:
                    toc_items.append((slug, heading_text))
                body_parts.append(
                    f'<h{level} id="{slug}">{_render_inline(heading_text)}</h{level}>'
                )
            i += 1
            continue

        # Markdown pipe table
        if (
            "|" in stripped
            and i + 1 < n
            and re.match(r"^\|?[\s:-]+\|[\s|:-]*$", lines[i + 1].strip())
        ):
            flush_paragraph(para_buf)
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: List[List[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            table_html = ["<table>", "<thead><tr>"]
            for h in headers:
                table_html.append(f'<th scope="col">{_render_inline(h)}</th>')
            table_html.append("</tr></thead><tbody>")
            for row in rows:
                table_html.append("<tr>")
                for col_idx in range(len(headers)):
                    cell = row[col_idx] if col_idx < len(row) else ""
                    table_html.append(f"<td>{_render_inline(cell)}</td>")
                table_html.append("</tr>")
            table_html.append("</tbody></table>")
            body_parts.append("".join(table_html))
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            flush_paragraph(para_buf)
            items: List[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                item_text = re.sub(r"^[-*]\s+", "", lines[i].strip())
                items.append(f"<li>{_render_inline(item_text)}</li>")
                i += 1
            body_parts.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            flush_paragraph(para_buf)
            first_num = int(re.match(r"^(\d+)\.", stripped).group(1))
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                item_text = re.sub(r"^\d+\.\s+", "", lines[i].strip())
                items.append(f"<li>{_render_inline(item_text)}</li>")
                i += 1
            start_attr = f' start="{first_num}"' if first_num != 1 else ""
            body_parts.append(f"<ol{start_attr}>" + "".join(items) + "</ol>")
            continue

        para_buf.append(stripped)
        i += 1

    flush_paragraph(para_buf)
    if in_code and code_lines:
        body_parts.append("<pre><code>" + html.escape("\n".join(code_lines)) + "</code></pre>")

    css = STYLE_CSS_PATH.read_text(encoding="utf-8") if STYLE_CSS_PATH.is_file() else ""
    html_lang = lang.replace("_", "-")
    direction = ' dir="rtl"' if lang.split("_")[0] in RTL_LANGUAGES else ""
    nav_html = ""
    if toc_items:
        links = "".join(
            f'<li><a href="#{slug}">{html.escape(label)}</a></li>'
            for slug, label in toc_items
        )
        nav_html = f'<nav aria-label="Contents"><ul>{links}</ul></nav>'

    return f"""<!DOCTYPE html>
<html lang="{html.escape(html_lang)}"{direction}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
{css}
</style>
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
{nav_html}
<main id="main">
{"".join(body_parts)}
</main>
</body>
</html>
"""


def compile_docs() -> List[str]:
    """Render every addon/doc/<lang>/readme.md into addon/doc/<lang>/readme.html."""
    doc_root = ADDON_DIR / "doc"
    rendered: List[str] = []
    if not doc_root.is_dir():
        return rendered

    for lang_dir in sorted(doc_root.iterdir()):
        if not lang_dir.is_dir():
            continue
        md_path = lang_dir / "readme.md"
        if not md_path.is_file():
            continue
        html_path = lang_dir / "readme.html"
        html_doc = markdown_to_html(md_path.read_text(encoding="utf-8"), lang_dir.name)
        html_path.write_text(html_doc, encoding="utf-8", newline="\n")
        rendered.append(lang_dir.name)
    return rendered


def verify_vendor_manifest() -> int:
    """Verify vendored Windows dependencies match VENDOR_MANIFEST.json SHA-256 hashes."""
    manifest_path = VENDOR_DIR / "VENDOR_MANIFEST.json"
    if not manifest_path.is_file():
        raise FileNotFoundError("vendor/VENDOR_MANIFEST.json is missing. Run tools/vendor_sync.py.")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    checked = 0
    for pkg in data.get("packages", []):
        for rel, expected_sha in pkg.get("files", {}).items():
            full = VENDOR_DIR / rel
            if not full.is_file():
                raise FileNotFoundError(f"Missing vendored file: {rel}")
            actual = hashlib.sha256(full.read_bytes()).hexdigest()
            if actual != expected_sha:
                raise ValueError(f"Vendored file SHA-256 mismatch: {rel}")
            checked += 1
    return checked


def _should_exclude(path: Path) -> bool:
    for part in path.parts:
        if part in EXCLUDED_DIRS:
            return True
    if path.name in EXCLUDED_FILES:
        return True
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    return False


def _zi_timestamp() -> Tuple[int, int, int, int, int, int]:
    """Deterministic ZIP timestamp (1980-01-01 00:00:00) so identical inputs give identical SHA-256."""
    return (1980, 1, 1, 0, 0, 0)


def _zip_write_deterministic(zf: zipfile.ZipFile, full_path: Path, arcname: str) -> None:
    """Write a file into the ZIP with fixed timestamp/permissions and stable order."""
    data = full_path.read_bytes()
    info = zipfile.ZipInfo(arcname, date_time=_zi_timestamp())
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zf.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def package_addon(build_vars, output_path: Optional[Path] = None) -> Tuple[Path, str, int]:
    """Package addon/ + COPYING.txt + THIRD_PARTY_LICENSES.txt into a clean .nvda-addon ZIP."""
    info = build_vars.addon_info
    if output_path is None:
        DIST_DIR.mkdir(parents=True, exist_ok=True)
        output_path = DIST_DIR / f"{info['addon_name']}-{info['addon_version']}.nvda-addon"
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, dirs, files in os.walk(ADDON_DIR):
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
            for fname in sorted(files):
                full_path = Path(root) / fname
                rel_path = full_path.relative_to(ADDON_DIR)
                if _should_exclude(rel_path):
                    continue
                _zip_write_deterministic(zf, full_path, rel_path.as_posix())
                count += 1

        for extra_name in ("COPYING.txt", "THIRD_PARTY_LICENSES.txt"):
            extra_path = REPO_ROOT / extra_name
            if extra_path.is_file():
                _zip_write_deterministic(zf, extra_path, extra_name)
                count += 1

    # Post-build strict ZIP hygiene audit
    with zipfile.ZipFile(output_path, "r") as zf:
        names = zf.namelist()
        bad = [
            n
            for n in names
            if "__pycache__" in n
            or n.endswith(".po")
            or n.endswith(".pot")
            or n.endswith(".md")
            or n.endswith(".pyc")
        ]
        if bad:
            raise RuntimeError(f"Package hygiene check failed; forbidden files found: {bad[:10]}")
        if "manifest.ini" not in names:
            raise RuntimeError("manifest.ini missing from package.")
        if not any(n.endswith("zxingcpp.pyd") for n in names):
            raise RuntimeError("Windows zxingcpp.pyd missing from vendor/ in package.")
        if not any("_imaging" in n and n.endswith(".pyd") for n in names):
            raise RuntimeError("Windows Pillow _imaging .pyd missing from vendor/ in package.")

    sha256 = hashlib.sha256(output_path.read_bytes()).hexdigest()
    return output_path, sha256, count


def main() -> int:
    parser = argparse.ArgumentParser(description="Build NVDA QR Kit add-on package.")
    parser.add_argument("--pot-only", action="store_true", help="Only extract build/nvda.pot.")
    parser.add_argument("--output", type=Path, default=None, help="Optional custom output path.")
    args = parser.parse_args()

    build_vars = load_build_vars()
    manifest_path = generate_manifest(build_vars)
    print(f"Manifest generated: {manifest_path.relative_to(REPO_ROOT)}")

    pot_path = extract_pot(build_vars)
    pot_entries = len(polib.pofile(str(pot_path)))
    print(f"POT extracted: {pot_path.relative_to(REPO_ROOT)} ({pot_entries} messages)")
    if args.pot_only:
        return 0

    vendor_count = verify_vendor_manifest()
    print(f"Vendor verified: {vendor_count} files match VENDOR_MANIFEST.json")

    locales = compile_locales(build_vars)
    print(f"Compiled locales ({len(locales)}): {', '.join(locales)}")

    docs = compile_docs()
    print(f"Rendered docs ({len(docs)}): {', '.join(docs)}")

    pkg_path, sha256, file_count = package_addon(build_vars, output_path=args.output)
    size_bytes = pkg_path.stat().st_size
    print(
        f"Package built: {pkg_path.relative_to(REPO_ROOT)} "
        f"({file_count} files, {size_bytes:,} bytes / {size_bytes / (1024 * 1024):.2f} MB)"
    )
    print(f"SHA256: {sha256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
