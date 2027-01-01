"""Pure-Python translation registry for NVDA QR Kit core modules.

Preserves strict core purity: zero NVDA, wxPython, or network imports.
Defaults to the identity function (English) so standalone usage and unit tests
work out of the box without any NVDA runtime.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Callable, Iterator, Mapping, Optional, Union

TranslatorFn = Callable[[str], str]
TranslatorLike = Union[TranslatorFn, Mapping[str, str]]


def _identity(message: str) -> str:
    return message


_translator: TranslatorFn = _identity


def _coerce_translator(translator: Optional[TranslatorLike]) -> Optional[TranslatorFn]:
    if translator is None:
        return None
    if callable(translator):
        return translator
    if isinstance(translator, Mapping):
        mapping = translator
        return lambda msg: mapping.get(msg, msg)
    raise TypeError(f"Unsupported translator type: {type(translator).__name__}")


def set_translator(fn: Optional[TranslatorLike]) -> None:
    """Register a gettext-compatible callable or mapping (None resets to English)."""
    global _translator
    coerced = _coerce_translator(fn)
    _translator = coerced if coerced is not None else _identity


def get_translator() -> TranslatorFn:
    """Return the currently active core translator callable."""
    return _translator


def resolve_translator(translate: Optional[TranslatorLike] = None) -> TranslatorFn:
    """Return an explicit translator if provided, otherwise the registered global one."""
    coerced = _coerce_translator(translate)
    return coerced if coerced is not None else _translator


def gettext(message: str) -> str:
    """Translate a message using the currently registered core translator."""
    return _translator(message)


@contextmanager
def use_translator(fn: Optional[TranslatorLike]) -> Iterator[None]:
    """Temporarily override the global core translator (useful for tests)."""
    previous = _translator
    set_translator(fn)
    try:
        yield
    finally:
        set_translator(previous)
