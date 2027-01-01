# -*- coding: UTF-8 -*-
"""Controlled background worker pool for NVDA QR Kit.

All Pillow/zxing-cpp processing runs off the main thread; all UI and speech
callbacks are marshaled exclusively back onto the main thread via wx.CallAfter.
"""

from __future__ import annotations

import concurrent.futures
import threading
from typing import Any, Callable, Optional, Set

import wx

from .speech import play_progress_tone, safe_log_exception


class BackgroundWorkerManager:
    """ThreadPoolExecutor wrapper with cancellation, 400ms progress cues, and non-blocking shutdown."""

    def __init__(self, max_workers: int = 2) -> None:
        self._executor = concurrent.futures.ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix="nvdaQrKit-worker",
        )
        self._lock = threading.Lock()
        self._active_events: Set[threading.Event] = set()
        self._terminated = False

    def is_terminated(self) -> bool:
        return self._terminated

    def submit(
        self,
        task_fn: Callable[[threading.Event], Any],
        on_success: Callable[[Any], None],
        on_error: Callable[[BaseException], None],
        *,
        on_slow: Optional[Callable[[], None]] = None,
        slow_delay_sec: float = 0.4,
        timeout_sec: float = 10.0,
        progress_tones: bool = True,
    ) -> threading.Event:
        """Schedule task_fn on a worker thread and deliver outcome on the main wx thread."""
        cancel_event = threading.Event()
        done_event = threading.Event()

        with self._lock:
            if self._terminated:
                cancel_event.set()
                return cancel_event
            self._active_events.add(cancel_event)

        slow_timer: Optional[threading.Timer] = None
        if on_slow is not None and slow_delay_sec > 0:
            def _notify_slow() -> None:
                if not done_event.is_set() and not cancel_event.is_set() and not self._terminated:
                    def _run_slow() -> None:
                        if not done_event.is_set() and not cancel_event.is_set() and not self._terminated:
                            play_progress_tone(progress_tones)
                            on_slow()
                    wx.CallAfter(_run_slow)

            slow_timer = threading.Timer(slow_delay_sec, _notify_slow)
            slow_timer.daemon = True
            slow_timer.start()

        timeout_timer: Optional[threading.Timer] = None
        if timeout_sec > 0:
            def _trigger_timeout() -> None:
                if not done_event.is_set():
                    cancel_event.set()

            timeout_timer = threading.Timer(timeout_sec, _trigger_timeout)
            timeout_timer.daemon = True
            timeout_timer.start()

        def _runner() -> None:
            try:
                result = task_fn(cancel_event)
            except BaseException as exc:
                safe_log_exception("worker_task_failed", exc)
                if not self._terminated and not cancel_event.is_set():
                    wx.CallAfter(self._safe_dispatch, on_error, exc, cancel_event)
            else:
                if not self._terminated and not cancel_event.is_set():
                    wx.CallAfter(self._safe_dispatch, on_success, result, cancel_event)
            finally:
                done_event.set()
                if slow_timer is not None:
                    slow_timer.cancel()
                if timeout_timer is not None:
                    timeout_timer.cancel()
                with self._lock:
                    self._active_events.discard(cancel_event)

        try:
            self._executor.submit(_runner)
        except RuntimeError as exc:
            done_event.set()
            if slow_timer is not None:
                slow_timer.cancel()
            if timeout_timer is not None:
                timeout_timer.cancel()
            with self._lock:
                self._active_events.discard(cancel_event)
            if not self._terminated:
                wx.CallAfter(on_error, exc)

        return cancel_event

    def _safe_dispatch(
        self,
        callback: Callable[[Any], None],
        value: Any,
        cancel_event: threading.Event,
    ) -> None:
        if self._terminated or cancel_event.is_set():
            return
        try:
            callback(value)
        except Exception as exc:
            safe_log_exception("ui_callback_failed", exc)

    def cancel_all(self) -> None:
        with self._lock:
            for ev in list(self._active_events):
                ev.set()

    def shutdown(self) -> None:
        """Signal cancellation and shut down executor without ever blocking NVDA terminate()."""
        with self._lock:
            self._terminated = True
            for ev in list(self._active_events):
                ev.set()
            self._active_events.clear()
        try:
            self._executor.shutdown(wait=False, cancel_futures=True)
        except TypeError:
            self._executor.shutdown(wait=False)
