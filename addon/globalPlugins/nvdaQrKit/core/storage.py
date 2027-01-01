"""Atomic JSON storage for favorites, opt-in history, and custom user presets."""

from __future__ import annotations

import json
import os
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .i18n import resolve_translator
from .models import FavoriteEntry, HistoryEntry, PayloadKind, QrKitError, QrPreset
from .payloads import analyze_payload

SCHEMA_VERSION = 1


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    """Write JSON atomically via temp file + flush + fsync + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _safe_read_json(path: Path) -> Optional[Dict[str, Any]]:
    if not path.is_file():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return None
    if not isinstance(raw, dict):
        return None
    return raw


class QrKitStorage:
    """Manages favorites.json, opt-in history.json, and presets.json inside <configPath>/nvdaQrKit."""

    def __init__(self, data_dir: str | Path, *, allow_write: bool = True) -> None:
        self.data_dir = Path(data_dir)
        self.allow_write = allow_write
        self.favorites_path = self.data_dir / "favorites.json"
        self.history_path = self.data_dir / "history.json"
        self.presets_path = self.data_dir / "presets.json"

    # ------------------------------------------------------------------
    # Favorites
    # ------------------------------------------------------------------

    def load_favorites(self) -> List[FavoriteEntry]:
        data = _safe_read_json(self.favorites_path)
        if not data:
            return []
        entries: List[FavoriteEntry] = []
        for item in data.get("items", []):
            if not isinstance(item, dict) or not item.get("content"):
                continue
            entries.append(
                FavoriteEntry(
                    id=str(item.get("id") or uuid.uuid4().hex[:12]),
                    name=str(item.get("name") or "Untitled"),
                    content=str(item["content"]),
                    payload_kind=str(item.get("payload_kind") or "text"),  # type: ignore[arg-type]
                    ecc=str(item.get("ecc") or "M"),  # type: ignore[arg-type]
                    preset_id=str(item.get("preset_id") or "high_contrast"),
                    created_at=str(item.get("created_at") or ""),
                    updated_at=str(item.get("updated_at") or ""),
                    notes=str(item.get("notes") or ""),
                )
            )
        return entries

    def save_favorites(self, entries: List[FavoriteEntry]) -> None:
        if not self.allow_write:
            return
        payload = {
            "schema_version": SCHEMA_VERSION,
            "items": [
                {
                    "id": e.id,
                    "name": e.name,
                    "content": e.content,
                    "payload_kind": e.payload_kind,
                    "ecc": e.ecc,
                    "preset_id": e.preset_id,
                    "created_at": e.created_at,
                    "updated_at": e.updated_at,
                    "notes": e.notes,
                }
                for e in entries
            ],
        }
        atomic_write_json(self.favorites_path, payload)

    def add_favorite(
        self,
        *,
        name: str,
        content: str,
        ecc: str = "M",
        preset_id: str = "high_contrast",
        notes: str = "",
    ) -> FavoriteEntry:
        _ = resolve_translator()
        clean_name = name.strip()
        if not clean_name:
            raise QrKitError(_("Favorite name cannot be empty."))
        if not content:
            raise QrKitError(_("Favorite content cannot be empty."))
        analysis = analyze_payload(content)
        now = _utc_now_iso()
        entry = FavoriteEntry(
            id=uuid.uuid4().hex[:12],
            name=clean_name,
            content=content,
            payload_kind=analysis.kind,
            ecc=ecc.upper(),  # type: ignore[arg-type]
            preset_id=preset_id,
            created_at=now,
            updated_at=now,
            notes=notes.strip(),
        )
        items = self.load_favorites()
        items.append(entry)
        self.save_favorites(items)
        return entry

    def rename_favorite(self, entry_id: str, new_name: str) -> bool:
        _ = resolve_translator()
        clean_name = new_name.strip()
        if not clean_name:
            raise QrKitError(_("Favorite name cannot be empty."))
        items = self.load_favorites()
        changed = False
        updated: List[FavoriteEntry] = []
        now = _utc_now_iso()
        for e in items:
            if e.id == entry_id:
                updated.append(
                    FavoriteEntry(
                        id=e.id,
                        name=clean_name,
                        content=e.content,
                        payload_kind=e.payload_kind,
                        ecc=e.ecc,
                        preset_id=e.preset_id,
                        created_at=e.created_at,
                        updated_at=now,
                        notes=e.notes,
                    )
                )
                changed = True
            else:
                updated.append(e)
        if changed:
            self.save_favorites(updated)
        return changed

    def delete_favorite(self, entry_id: str) -> bool:
        items = self.load_favorites()
        kept = [e for e in items if e.id != entry_id]
        if len(kept) == len(items):
            return False
        self.save_favorites(kept)
        return True

    def export_favorites(self, dest_path: str | Path) -> int:
        entries = self.load_favorites()
        payload = {
            "schema_version": SCHEMA_VERSION,
            "addon": "nvdaQrKit",
            "exported_at": _utc_now_iso(),
            "items": [
                {
                    "id": e.id,
                    "name": e.name,
                    "content": e.content,
                    "payload_kind": e.payload_kind,
                    "ecc": e.ecc,
                    "preset_id": e.preset_id,
                    "created_at": e.created_at,
                    "updated_at": e.updated_at,
                    "notes": e.notes,
                }
                for e in entries
            ],
        }
        atomic_write_json(Path(dest_path), payload)
        return len(entries)

    def import_favorites(self, src_path: str | Path, *, merge: bool = True) -> int:
        _ = resolve_translator()
        data = _safe_read_json(Path(src_path))
        if not data or not isinstance(data.get("items"), list):
            raise QrKitError(_("Selected file is not a valid NVDA QR Kit favorites backup."))
        existing = self.load_favorites() if merge else []
        existing_ids = {e.id for e in existing}
        added = 0
        now = _utc_now_iso()
        for item in data["items"]:
            if not isinstance(item, dict) or not item.get("content"):
                continue
            eid = str(item.get("id") or uuid.uuid4().hex[:12])
            if eid in existing_ids:
                eid = uuid.uuid4().hex[:12]
            existing_ids.add(eid)
            content = str(item["content"])
            kind: PayloadKind = str(item.get("payload_kind") or analyze_payload(content).kind)  # type: ignore[assignment]
            existing.append(
                FavoriteEntry(
                    id=eid,
                    name=str(item.get("name") or "Imported QR").strip() or "Imported QR",
                    content=content,
                    payload_kind=kind,
                    ecc=str(item.get("ecc") or "M").upper(),  # type: ignore[arg-type]
                    preset_id=str(item.get("preset_id") or "high_contrast"),
                    created_at=str(item.get("created_at") or now),
                    updated_at=now,
                    notes=str(item.get("notes") or ""),
                )
            )
            added += 1
        self.save_favorites(existing)
        return added

    # ------------------------------------------------------------------
    # Opt-in History (NEVER writes file when enable_history=False)
    # ------------------------------------------------------------------

    def load_history(self) -> List[HistoryEntry]:
        data = _safe_read_json(self.history_path)
        if not data:
            return []
        entries: List[HistoryEntry] = []
        for item in data.get("items", []):
            if not isinstance(item, dict) or not item.get("content"):
                continue
            action = item.get("action")
            if action not in ("generated", "decoded"):
                action = "decoded"
            entries.append(
                HistoryEntry(
                    id=str(item.get("id") or uuid.uuid4().hex[:12]),
                    action=action,
                    content=str(item["content"]),
                    payload_kind=str(item.get("payload_kind") or "text"),  # type: ignore[arg-type]
                    summary=str(item.get("summary") or ""),
                    timestamp=str(item.get("timestamp") or ""),
                )
            )
        return entries

    def record_history(
        self,
        *,
        action: str,
        content: str,
        enable_history: bool,
        exclude_sensitive: bool = True,
        max_items: int = 30,
    ) -> Optional[HistoryEntry]:
        """Record an item ONLY when enable_history=True and privacy filters pass."""
        if not enable_history or not self.allow_write or not content:
            return None
        analysis = analyze_payload(content)
        if exclude_sensitive and analysis.is_sensitive:
            return None
        entry = HistoryEntry(
            id=uuid.uuid4().hex[:12],
            action="generated" if action == "generated" else "decoded",
            content=content,
            payload_kind=analysis.kind,
            summary=analysis.safe_summary,
            timestamp=_utc_now_iso(),
        )
        items = self.load_history()
        items.insert(0, entry)
        capped = items[: max(1, int(max_items))]
        payload = {
            "schema_version": SCHEMA_VERSION,
            "items": [
                {
                    "id": e.id,
                    "action": e.action,
                    "content": e.content,
                    "payload_kind": e.payload_kind,
                    "summary": e.summary,
                    "timestamp": e.timestamp,
                }
                for e in capped
            ],
        }
        atomic_write_json(self.history_path, payload)
        return entry

    def delete_history_entry(self, entry_id: str) -> bool:
        items = self.load_history()
        kept = [e for e in items if e.id != entry_id]
        if len(kept) == len(items):
            return False
        if not kept:
            self.clear_history()
            return True
        if self.allow_write:
            atomic_write_json(
                self.history_path,
                {
                    "schema_version": SCHEMA_VERSION,
                    "items": [
                        {
                            "id": e.id,
                            "action": e.action,
                            "content": e.content,
                            "payload_kind": e.payload_kind,
                            "summary": e.summary,
                            "timestamp": e.timestamp,
                        }
                        for e in kept
                    ],
                },
            )
        return True

    def clear_history(self) -> bool:
        """Delete history.json completely from disk."""
        if not self.allow_write:
            return False
        if self.history_path.exists():
            try:
                self.history_path.unlink()
                return True
            except OSError:
                return False
        return False

    # ------------------------------------------------------------------
    # Custom User Presets
    # ------------------------------------------------------------------

    def load_custom_presets(self) -> List[QrPreset]:
        data = _safe_read_json(self.presets_path)
        if not data:
            return []
        presets: List[QrPreset] = []
        for item in data.get("items", []):
            if not isinstance(item, dict) or not item.get("name"):
                continue
            presets.append(
                QrPreset(
                    id=str(item.get("id") or f"custom_{uuid.uuid4().hex[:8]}"),
                    name=str(item["name"]),
                    description=str(item.get("description") or "User preset"),
                    ecc=str(item.get("ecc") or "M").upper(),  # type: ignore[arg-type]
                    scale=int(item.get("scale", 10)),
                    quiet_zone=int(item.get("quiet_zone", 4)),
                    dark_color=str(item.get("dark_color") or "#000000"),
                    light_color=str(item.get("light_color") or "#FFFFFF"),
                    module_shape=str(item.get("module_shape") or "square"),  # type: ignore[arg-type]
                    eye_shape=str(item.get("eye_shape") or "square"),  # type: ignore[arg-type]
                    prefer_svg=bool(item.get("prefer_svg", False)),
                    builtin=False,
                )
            )
        return presets

    def save_custom_preset(self, preset: QrPreset) -> QrPreset:
        if not self.allow_write:
            return preset
        existing = self.load_custom_presets()
        kept = [p for p in existing if p.id != preset.id]
        kept.append(preset)
        atomic_write_json(
            self.presets_path,
            {
                "schema_version": SCHEMA_VERSION,
                "items": [
                    {
                        "id": p.id,
                        "name": p.name,
                        "description": p.description,
                        "ecc": p.ecc,
                        "scale": p.scale,
                        "quiet_zone": p.quiet_zone,
                        "dark_color": p.dark_color,
                        "light_color": p.light_color,
                        "module_shape": p.module_shape,
                        "eye_shape": p.eye_shape,
                        "prefer_svg": p.prefer_svg,
                    }
                    for p in kept
                ],
            },
        )
        return preset
