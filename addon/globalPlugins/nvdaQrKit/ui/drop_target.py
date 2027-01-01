# -*- coding: UTF-8 -*-
"""Drag-and-drop image file target for NVDA QR Kit dialogs."""

from __future__ import annotations

from pathlib import Path
from typing import Callable, List

import wx

from ..core.decoder import IMAGE_EXTENSIONS


class QrImageDropTarget(wx.FileDropTarget):
    """Accepts dropped raster image files and forwards them to a callback on the main thread."""

    def __init__(self, on_files: Callable[[List[str]], None]) -> None:
        super().__init__()
        self._on_files = on_files

    def OnDropFiles(self, x: int, y: int, filenames: List[str]) -> bool:
        valid = [
            f
            for f in filenames
            if Path(f).is_file() and Path(f).suffix.lower() in IMAGE_EXTENSIONS
        ]
        if not valid:
            return False
        wx.CallAfter(self._on_files, valid)
        return True
