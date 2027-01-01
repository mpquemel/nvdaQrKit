#!/usr/bin/env python3
"""Static AST audit proving 100% offline compliance, core purity, Python 3.13+ cleanliness, and safe i18n.

Checks every Python file under addon/ (excluding vendor/):
1. Zero network library imports (socket, http, urllib, requests, ssl, etc.).
2. webbrowser is permitted ONLY inside nvda_bridge/speech.py:open_safe_url().
3. Zero removed/forbidden stdlib imports (imghdr, typing_extensions).
4. Zero NVDA/wxPython imports inside core/.
5. Zero f-strings inside gettext _(), ngettext(), pgettext(), npgettext() calls.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path
from typing import List

REPO_ROOT = Path(__file__).resolve().parent.parent
ADDON_DIR = REPO_ROOT / "addon"
VENDOR_DIR = ADDON_DIR / "globalPlugins" / "nvdaQrKit" / "vendor"
CORE_DIR = ADDON_DIR / "globalPlugins" / "nvdaQrKit" / "core"

FORBIDDEN_NETWORK_MODULES = frozenset(
    {
        "socket",
        "http",
        "urllib",
        "urllib3",
        "requests",
        "httpx",
        "aiohttp",
        "ssl",
        "ftplib",
        "smtplib",
        "poplib",
        "imaplib",
        "xmlrpc",
        "paramiko",
        "websockets",
    }
)

FORBIDDEN_COMPAT_MODULES = frozenset({"imghdr", "typing_extensions", "cgi", "cgitb", "aifc"})

FORBIDDEN_CORE_MODULES = frozenset(
    {
        "wx",
        "gui",
        "ui",
        "api",
        "config",
        "globalVars",
        "tones",
        "scriptHandler",
        "globalPluginHandler",
        "addonHandler",
        "logHandler",
        "NVDAState",
        "textInfos",
        "braille",
        "languageHandler",
        "utils",
    }
)


def _iter_addon_py_files() -> List[Path]:
    files: List[Path] = []
    for path in sorted(ADDON_DIR.rglob("*.py")):
        try:
            path.relative_to(VENDOR_DIR)
            continue
        except ValueError:
            pass
        files.append(path)
    return files


def audit_all() -> List[str]:
    """Run all AST audits and return a list of violation descriptions (empty = PASS)."""
    violations: List[str] = []

    for py_path in _iter_addon_py_files():
        rel = py_path.relative_to(REPO_ROOT).as_posix()
        is_core = False
        try:
            py_path.relative_to(CORE_DIR)
            is_core = True
        except ValueError:
            pass

        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=rel)

        # Build parent map so we can verify webbrowser import is inside open_safe_url only
        parent_map = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}

        def _enclosing_func_name(node: ast.AST) -> str:
            cur = parent_map.get(node)
            while cur is not None:
                if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    return cur.name
                cur = parent_map.get(cur)
            return ""

        for node in ast.walk(tree):
            imported_roots: List[str] = []
            if isinstance(node, ast.Import):
                imported_roots = [alias.name.split(".", 1)[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots = [node.module.split(".", 1)[0]]

            for root in imported_roots:
                if root in FORBIDDEN_NETWORK_MODULES:
                    violations.append(f"{rel}:{node.lineno}: forbidden network import '{root}'")
                if root in FORBIDDEN_COMPAT_MODULES:
                    violations.append(f"{rel}:{node.lineno}: forbidden Python 3.13+/NVDA import '{root}'")
                if is_core and root in FORBIDDEN_CORE_MODULES:
                    violations.append(f"{rel}:{node.lineno}: core/ must not import NVDA/wx module '{root}'")
                if root == "webbrowser":
                    allowed = (
                        rel.endswith("nvda_bridge/speech.py")
                        and _enclosing_func_name(node) == "open_safe_url"
                    )
                    if not allowed:
                        violations.append(
                            f"{rel}:{node.lineno}: webbrowser import allowed ONLY inside "
                            "nvda_bridge/speech.py:open_safe_url()"
                        )

            # Check for forbidden f-strings inside gettext calls
            if isinstance(node, ast.Call):
                fn_name = None
                if isinstance(node.func, ast.Name):
                    fn_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    fn_name = node.func.attr
                if fn_name in ("_", "ngettext", "pgettext", "npgettext"):
                    for arg in node.args:
                        if isinstance(arg, ast.JoinedStr):
                            violations.append(
                                f"{rel}:{node.lineno}: forbidden f-string inside {fn_name}()"
                            )

    return violations


def main() -> int:
    violations = audit_all()
    if violations:
        print("OFFLINE/QUALITY AST AUDIT FAILED:")
        for v in violations:
            print("  -", v)
        return 1
    checked = len(_iter_addon_py_files())
    print(f"Offline & purity AST audit PASSED ({checked} add-on Python files verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
