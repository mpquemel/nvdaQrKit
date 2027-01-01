# -*- coding: UTF-8 -*-
"""Main-thread clipboard media I/O, timed secret auto-clear, and Screen-Curtain-safe capture."""

from __future__ import annotations

import ctypes
import io
import sys
import threading
import time
from pathlib import Path
from typing import Callable, Optional, Tuple

import wx

from ..core.decoder import IMAGE_EXTENSIONS
from ..core.models import DecoderUnavailableError, InvalidImageError
from .speech import announce, safe_log

CLIPBOARD_RETRIES = 3
CLIPBOARD_RETRY_DELAY_SEC = 0.04


def _open_clipboard_with_retry() -> bool:
    """Open wx.TheClipboard with 3 short retries against transient Windows clipboard locks."""
    for attempt in range(CLIPBOARD_RETRIES):
        try:
            if wx.TheClipboard.Open():
                return True
        except Exception:
            pass
        if attempt < CLIPBOARD_RETRIES - 1:
            time.sleep(CLIPBOARD_RETRY_DELAY_SEC)
    return False


def get_clipboard_text() -> str:
    """Read plain text from clipboard on the main thread."""
    if not hasattr(wx, "TheClipboard"):
        return ""
    if not _open_clipboard_with_retry():
        return ""
    try:
        if wx.TheClipboard.IsSupported(wx.DataFormat(wx.DF_UNICODETEXT)):
            data = wx.TextDataObject()
            if wx.TheClipboard.GetData(data):
                return data.GetText().strip()
    except Exception:
        return ""
    finally:
        try:
            wx.TheClipboard.Close()
        except Exception:
            pass
    return ""


def copy_text_to_clipboard(text: str) -> bool:
    """Write plain text to the Windows clipboard reliably with Flush()."""
    if not hasattr(wx, "TheClipboard"):
        return False
    if not _open_clipboard_with_retry():
        return False
    try:
        data = wx.TextDataObject(text)
        ok = bool(wx.TheClipboard.SetData(data))
        if ok:
            wx.TheClipboard.Flush()
        return ok
    except Exception:
        return False
    finally:
        try:
            wx.TheClipboard.Close()
        except Exception:
            pass


def clear_clipboard_if_matches(expected_secret: str) -> bool:
    """Clear the clipboard ONLY if its current text still exactly equals expected_secret."""
    current = get_clipboard_text()
    if current != expected_secret:
        return False
    if not _open_clipboard_with_retry():
        return False
    try:
        wx.TheClipboard.Clear()
        wx.TheClipboard.Flush()
        return True
    except Exception:
        return False
    finally:
        try:
            wx.TheClipboard.Close()
        except Exception:
            pass


class SecretClipboardCleaner:
    """Manages a single cancellable timed auto-clear for copied Wi-Fi/2FA secrets."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._timer: Optional[threading.Timer] = None
        self._terminated = False

    def schedule_clear(
        self,
        secret: str,
        timeout_sec: int,
        on_cleared_message: str = "",
    ) -> None:
        self.cancel()
        if timeout_sec <= 0 or not secret:
            return
        with self._lock:
            if self._terminated:
                return
            t = threading.Timer(
                float(timeout_sec),
                self._trigger_on_main,
                args=(secret, on_cleared_message),
            )
            t.daemon = True
            self._timer = t
            t.start()

    def _trigger_on_main(self, secret: str, message: str) -> None:
        with self._lock:
            if self._terminated:
                return
        wx.CallAfter(self._do_clear, secret, message)

    def _do_clear(self, secret: str, message: str) -> None:
        if self._terminated:
            return
        cleared = clear_clipboard_if_matches(secret)
        if cleared:
            safe_log("info", "clipboard_secret_cleared")
            if message:
                announce(message)

    def cancel(self) -> None:
        with self._lock:
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None

    def terminate(self) -> None:
        with self._lock:
            self._terminated = True
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None


def copy_png_to_clipboard(png_bytes: bytes) -> bool:
    """Copy PNG bytes to the Windows clipboard as a standard BitmapDataObject."""
    if not hasattr(wx, "TheClipboard") or not png_bytes:
        return False
    try:
        stream = io.BytesIO(png_bytes)
        img = wx.Image(stream, wx.BITMAP_TYPE_PNG)
        if not img.IsOk():
            return False
        bmp = wx.Bitmap(img)
    except Exception:
        return False

    if not _open_clipboard_with_retry():
        return False
    try:
        data = wx.BitmapDataObject(bmp)
        ok = bool(wx.TheClipboard.SetData(data))
        if ok:
            wx.TheClipboard.Flush()
        return ok
    except Exception:
        return False
    finally:
        try:
            wx.TheClipboard.Close()
        except Exception:
            pass


def has_image_in_clipboard() -> bool:
    """Check quickly on the main thread whether the clipboard has a bitmap or image file."""
    if not hasattr(wx, "TheClipboard"):
        return False
    if not _open_clipboard_with_retry():
        return False
    try:
        if wx.TheClipboard.IsSupported(wx.DataFormat(wx.DF_BITMAP)):
            return True
        if hasattr(wx, "DF_DIB") and wx.TheClipboard.IsSupported(wx.DataFormat(wx.DF_DIB)):
            return True
        if wx.TheClipboard.IsSupported(wx.DataFormat(wx.DF_FILENAME)):
            fdata = wx.FileDataObject()
            if wx.TheClipboard.GetData(fdata):
                for fn in fdata.GetFilenames():
                    if Path(fn).suffix.lower() in IMAGE_EXTENSIONS and Path(fn).is_file():
                        return True
    except Exception:
        return False
    finally:
        try:
            wx.TheClipboard.Close()
        except Exception:
            pass
    return False


def read_image_from_clipboard() -> Optional[Tuple[bytes | str, str]]:
    """Read either a bitmap (as PNG bytes) or a copied image file path from the clipboard.

    Returns (png_bytes_or_path, source_label) or None if no image is present.
    """
    if not hasattr(wx, "TheClipboard"):
        return None
    if not _open_clipboard_with_retry():
        return None
    try:
        # 1. Copied file(s) from Windows Explorer (Ctrl+C on an image file)
        if wx.TheClipboard.IsSupported(wx.DataFormat(wx.DF_FILENAME)):
            fdata = wx.FileDataObject()
            if wx.TheClipboard.GetData(fdata):
                for fn in fdata.GetFilenames():
                    p = Path(fn)
                    if p.suffix.lower() in IMAGE_EXTENSIONS and p.is_file():
                        return str(p), p.name

        # 2. Bitmap / DIB (screenshot, browser Copy Image, Paint, etc.)
        has_bmp = wx.TheClipboard.IsSupported(wx.DataFormat(wx.DF_BITMAP)) or (
            hasattr(wx, "DF_DIB") and wx.TheClipboard.IsSupported(wx.DataFormat(wx.DF_DIB))
        )
        if has_bmp:
            bdata = wx.BitmapDataObject()
            if wx.TheClipboard.GetData(bdata):
                bmp = bdata.GetBitmap()
                if bmp.IsOk():
                    img = bmp.ConvertToImage()
                    if img.IsOk():
                        buf = io.BytesIO()
                        img.SaveFile(buf, wx.BITMAP_TYPE_PNG)
                        return buf.getvalue(), "clipboard"
    except Exception:
        return None
    finally:
        try:
            wx.TheClipboard.Close()
        except Exception:
            pass
    return None


# ---------------------------------------------------------------------------
# Screen / Window / Navigator Object Capture (Windows GDI + PrintWindow)
# ---------------------------------------------------------------------------


def _pil_from_bgra_dib(width: int, height: int, bgra_bytes: bytes):
    try:
        from PIL import Image
    except ImportError as exc:
        raise DecoderUnavailableError("Pillow is required for screen capture decoding.") from exc
    return Image.frombuffer("RGB", (width, height), bgra_bytes, "raw", "BGRX", 0, 1).copy()


def _capture_win32_dc_to_pil(src_dc: int, x: int, y: int, width: int, height: int, hwnd: int = 0):
    """Capture a Win32 DC or Window (via PrintWindow for Screen Curtain compatibility)."""
    if sys.platform != "win32":
        raise InvalidImageError("Screen capture is only supported on Windows.")
    if width <= 0 or height <= 0:
        raise InvalidImageError("Capture region has zero dimensions.")

    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    gdi32 = ctypes.windll.gdi32  # type: ignore[attr-defined]

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", ctypes.c_uint32),
            ("biWidth", ctypes.c_int32),
            ("biHeight", ctypes.c_int32),
            ("biPlanes", ctypes.c_uint16),
            ("biBitCount", ctypes.c_uint16),
            ("biCompression", ctypes.c_uint32),
            ("biSizeImage", ctypes.c_uint32),
            ("biXPelsPerMeter", ctypes.c_int32),
            ("biYPelsPerMeter", ctypes.c_int32),
            ("biClrUsed", ctypes.c_uint32),
            ("biClrImportant", ctypes.c_uint32),
        ]

    class BITMAPINFO(ctypes.Structure):
        _fields_ = [
            ("bmiHeader", BITMAPINFOHEADER),
            ("bmiColors", ctypes.c_uint32 * 3),
        ]

    mem_dc = gdi32.CreateCompatibleDC(src_dc)
    if not mem_dc:
        raise InvalidImageError("Failed to create compatible device context.")
    hbitmap = gdi32.CreateCompatibleBitmap(src_dc, width, height)
    if not hbitmap:
        gdi32.DeleteDC(mem_dc)
        raise InvalidImageError("Failed to allocate capture bitmap.")

    old_obj = gdi32.SelectObject(mem_dc, hbitmap)
    try:
        captured_ok = False
        if hwnd:
            # PW_RENDERFULLCONTENT (0x00000002) renders DirectComposition/Chromium/WPF
            # windows even when NVDA Screen Curtain blacks out the physical display!
            PW_RENDERFULLCONTENT = 0x00000002
            if user32.PrintWindow(hwnd, mem_dc, PW_RENDERFULLCONTENT):
                captured_ok = True
            elif user32.PrintWindow(hwnd, mem_dc, 0):
                captured_ok = True

        if not captured_ok:
            SRCCOPY = 0x00CC0020
            CAPTUREBLT = 0x40000000
            if not gdi32.BitBlt(mem_dc, 0, 0, width, height, src_dc, x, y, SRCCOPY | CAPTUREBLT):
                raise InvalidImageError("BitBlt screen capture failed.")

        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = width
        bmi.bmiHeader.biHeight = -height  # top-down DIB
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = 0  # BI_RGB

        buf_size = width * height * 4
        buf = ctypes.create_string_buffer(buf_size)
        DIB_RGB_COLORS = 0
        lines = gdi32.GetDIBits(mem_dc, hbitmap, 0, height, buf, ctypes.byref(bmi), DIB_RGB_COLORS)
        if lines == 0:
            raise InvalidImageError("Failed to read bitmap pixels from device context.")

        return _pil_from_bgra_dib(width, height, buf.raw)
    finally:
        gdi32.SelectObject(mem_dc, old_obj)
        gdi32.DeleteObject(hbitmap)
        gdi32.DeleteDC(mem_dc)


def capture_window_pil(hwnd: int):
    """Capture a specific Win32 window into a PIL Image (Screen Curtain compatible)."""
    if sys.platform != "win32" or not hwnd:
        raise InvalidImageError("No active window handle available to capture.")

    user32 = ctypes.windll.user32  # type: ignore[attr-defined]

    class RECT(ctypes.Structure):
        _fields_ = [
            ("left", ctypes.c_long),
            ("top", ctypes.c_long),
            ("right", ctypes.c_long),
            ("bottom", ctypes.c_long),
        ]

    rect = RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        raise InvalidImageError("Could not query window coordinates.")
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    if width <= 0 or height <= 0:
        raise InvalidImageError("Active window has zero size or is minimized.")

    win_dc = user32.GetWindowDC(hwnd)
    if not win_dc:
        raise InvalidImageError("Could not acquire window device context.")
    try:
        return _capture_win32_dc_to_pil(win_dc, 0, 0, width, height, hwnd=hwnd)
    finally:
        user32.ReleaseDC(hwnd, win_dc)


def capture_screen_pil():
    """Capture the virtual desktop / primary screen into a PIL Image."""
    if sys.platform != "win32":
        raise InvalidImageError("Screen capture is only supported on Windows.")
    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    SM_XVIRTUALSCREEN = 76
    SM_YVIRTUALSCREEN = 77
    SM_CXVIRTUALSCREEN = 78
    SM_CYVIRTUALSCREEN = 79
    x = user32.GetSystemMetrics(SM_XVIRTUALSCREEN)
    y = user32.GetSystemMetrics(SM_YVIRTUALSCREEN)
    w = user32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
    h = user32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
    if w <= 0 or h <= 0:
        w = user32.GetSystemMetrics(0)
        h = user32.GetSystemMetrics(1)
        x, y = 0, 0
    screen_dc = user32.GetDC(0)
    if not screen_dc:
        raise InvalidImageError("Could not acquire screen device context.")
    try:
        return _capture_win32_dc_to_pil(screen_dc, x, y, w, h, hwnd=0)
    finally:
        user32.ReleaseDC(0, screen_dc)


def capture_rect_pil(rect: Tuple[int, int, int, int]):
    """Capture a specific screen rectangle (left, top, width, height) into a PIL Image."""
    if sys.platform != "win32":
        raise InvalidImageError("Region capture is only supported on Windows.")
    left, top, width, height = rect
    if width <= 0 or height <= 0:
        raise InvalidImageError("Navigator object has no visible screen rectangle.")
    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    screen_dc = user32.GetDC(0)
    if not screen_dc:
        raise InvalidImageError("Could not acquire screen device context.")
    try:
        return _capture_win32_dc_to_pil(screen_dc, left, top, width, height, hwnd=0)
    finally:
        user32.ReleaseDC(0, screen_dc)
