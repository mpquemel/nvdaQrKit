"""Gettext compilation SCons tool helper compatible with AddonTemplate."""

from __future__ import annotations

from pathlib import Path

import polib


def compile_po_to_mo(po_path: Path, mo_path: Path) -> None:
    """Compile a gettext .po catalog into a binary .mo catalog."""
    po = polib.pofile(str(po_path))
    mo_path.parent.mkdir(parents=True, exist_ok=True)
    po.save_as_mofile(str(mo_path))


def generate(env) -> None:  # pragma: no cover - SCons integration hook
    env["COMPILE_PO_TO_MO"] = compile_po_to_mo


def exists(env) -> bool:  # pragma: no cover - SCons integration hook
    return True
