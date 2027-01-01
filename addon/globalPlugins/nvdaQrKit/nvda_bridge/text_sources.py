# -*- coding: UTF-8 -*-
"""Extraction of text and window/object context from NVDA before opening dialogs."""

from __future__ import annotations

import ctypes
import sys
from dataclasses import dataclass
from typing import Optional, Tuple

from .clipboard_media import get_clipboard_text, has_image_in_clipboard


@dataclass(frozen=True)
class ContextSnapshot:
    """Point-in-time snapshot captured right before opening the Hub or dialogs."""

    foreground_hwnd: int = 0
    navigator_rect: Optional[Tuple[int, int, int, int]] = None
    selected_text: str = ""
    navigator_text: str = ""
    clipboard_text: str = ""
    clipboard_has_image: bool = False


def get_foreground_hwnd() -> int:
    """Return the active Win32 foreground window handle (0 on non-Windows)."""
    if sys.platform != "win32":
        return 0
    try:
        return int(ctypes.windll.user32.GetForegroundWindow())  # type: ignore[attr-defined]
    except Exception:
        return 0


def get_selected_text() -> str:
    """Read currently selected text from focus or browse-mode treeInterceptor."""
    try:
        import api
        import textInfos

        obj = api.getFocusObject()
        if obj is None:
            return ""
        tree = getattr(obj, "treeInterceptor", None)
        if tree is not None and getattr(tree, "isReady", False) and not getattr(tree, "passThrough", False):
            try:
                info = tree.makeTextInfo(textInfos.POSITION_SELECTION)
                if info and not info.isCollapsed and info.text:
                    return str(info.text).strip()
            except Exception:
                pass
        try:
            info = obj.makeTextInfo(textInfos.POSITION_SELECTION)
            if info and not info.isCollapsed and info.text:
                return str(info.text).strip()
        except Exception:
            pass
    except Exception:
        pass
    return ""


def get_navigator_text() -> str:
    """Extract text, value, name, or description from NVDA's current navigator object."""
    try:
        import api

        nav = api.getNavigatorObject()
        if nav is None:
            return ""
        for attr in ("value", "name", "description"):
            val = getattr(nav, attr, None)
            if isinstance(val, str) and val.strip():
                return val.strip()
    except Exception:
        pass
    return ""


def get_navigator_rect() -> Optional[Tuple[int, int, int, int]]:
    """Return (left, top, width, height) of the current navigator object if visible."""
    try:
        import api

        nav = api.getNavigatorObject()
        loc = getattr(nav, "location", None)
        if loc is None:
            return None
        left = int(getattr(loc, "left", 0))
        top = int(getattr(loc, "top", 0))
        width = int(getattr(loc, "width", 0))
        height = int(getattr(loc, "height", 0))
        if width > 4 and height > 4:
            return (left, top, width, height)
    except Exception:
        pass
    return None


def capture_context_snapshot() -> ContextSnapshot:
    """Capture foreground HWND, selection, navigator object, and clipboard state cleanly."""
    return ContextSnapshot(
        foreground_hwnd=get_foreground_hwnd(),
        navigator_rect=get_navigator_rect(),
        selected_text=get_selected_text(),
        navigator_text=get_navigator_text(),
        clipboard_text=get_clipboard_text(),
        clipboard_has_image=has_image_in_clipboard(),
    )


def choose_best_text_source(snapshot: ContextSnapshot) -> Tuple[str, str]:
    """Select best non-empty text source (priority: selection -> clipboard -> navigator)."""
    if snapshot.selected_text:
        return snapshot.selected_text, "selection"
    if snapshot.clipboard_text:
        return snapshot.clipboard_text, "clipboard"
    if snapshot.navigator_text:
        return snapshot.navigator_text, "navigator"
    return "", "manual"
