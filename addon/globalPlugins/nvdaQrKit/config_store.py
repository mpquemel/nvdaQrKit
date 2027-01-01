# -*- coding: UTF-8 -*-
"""Typed NVDA configuration access and privacy profile isolation for NVDA QR Kit."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import config
import globalVars

CONFIG_SECTION = "nvdaQrKit"

CONFSPEC: Dict[str, str] = {
    "defaultEcc": 'option("L", "M", "Q", "H", default="M")',
    "defaultScale": "integer(default=10, min=2, max=40)",
    "defaultQuietZone": "integer(default=4, min=0, max=16)",
    "defaultPreset": 'string(default="high_contrast")',
    "enableHistory": "boolean(default=False)",
    "historyMaxItems": "integer(default=30, min=5, max=200)",
    "excludeSensitiveFromHistory": "boolean(default=True)",
    "autoVerifyGenerated": "boolean(default=True)",
    "progressTones": "boolean(default=True)",
    "maxImageSizeMB": "integer(default=20, min=1, max=50)",
    "clipboardSecretTimeoutSec": "integer(default=30, min=0, max=300)",
    "useLayeredKeyMode": "boolean(default=False)",
}

DEFAULTS: Dict[str, Any] = {
    "defaultEcc": "M",
    "defaultScale": 10,
    "defaultQuietZone": 4,
    "defaultPreset": "high_contrast",
    "enableHistory": False,
    "historyMaxItems": 30,
    "excludeSensitiveFromHistory": True,
    "autoVerifyGenerated": True,
    "progressTones": True,
    "maxImageSizeMB": 20,
    "clipboardSecretTimeoutSec": 30,
    "useLayeredKeyMode": False,
}

# Privacy-critical settings live exclusively in the base profile (profiles[0])
BASE_ONLY_KEYS = frozenset(
    {
        "enableHistory",
        "historyMaxItems",
        "excludeSensitiveFromHistory",
        "clipboardSecretTimeoutSec",
    }
)


def init_config() -> None:
    """Register nvdaQrKit confspec and NVDA 2026.3+ configSections (with fallback)."""
    config.conf.spec[CONFIG_SECTION] = dict(CONFSPEC)
    if CONFIG_SECTION not in config.conf:
        config.conf[CONFIG_SECTION] = dict(DEFAULTS)
    else:
        for k, v in DEFAULTS.items():
            if k not in config.conf[CONFIG_SECTION]:
                config.conf[CONFIG_SECTION][k] = v

    # NVDA 2026.3+ persistent section registration (isBaseOnly=True for privacy)
    try:
        if hasattr(config, "configSections") and hasattr(config.configSections, "registerSection"):
            config.configSections.registerSection(CONFIG_SECTION, dict(CONFSPEC), isBaseOnly=True)
    except Exception:
        pass


def _get_section(base_only: bool = False) -> Dict[str, Any]:
    if base_only and hasattr(config.conf, "profiles") and config.conf.profiles:
        base_profile = config.conf.profiles[0]
        if CONFIG_SECTION not in base_profile:
            base_profile[CONFIG_SECTION] = dict(DEFAULTS)
        return base_profile[CONFIG_SECTION]
    if CONFIG_SECTION not in config.conf:
        init_config()
    return config.conf[CONFIG_SECTION]


def get_setting(key: str) -> Any:
    """Read a typed setting, consulting the base profile for privacy-sensitive keys."""
    if key not in DEFAULTS:
        raise KeyError(f"Unknown nvdaQrKit config key: {key}")
    sec = _get_section(base_only=(key in BASE_ONLY_KEYS))
    val = sec.get(key, DEFAULTS[key])
    # Fallback to active config if base profile hasn't been populated yet
    if key not in sec and CONFIG_SECTION in config.conf and key in config.conf[CONFIG_SECTION]:
        val = config.conf[CONFIG_SECTION][key]
    return val


def set_setting(key: str, value: Any) -> None:
    """Write a setting, routing privacy-sensitive keys to the base profile."""
    if key not in DEFAULTS:
        raise KeyError(f"Unknown nvdaQrKit config key: {key}")
    if key in BASE_ONLY_KEYS and hasattr(config.conf, "profiles") and config.conf.profiles:
        base_profile = config.conf.profiles[0]
        if CONFIG_SECTION not in base_profile:
            base_profile[CONFIG_SECTION] = dict(DEFAULTS)
        base_profile[CONFIG_SECTION][key] = value
    sec = _get_section(base_only=False)
    sec[key] = value


def get_all_settings() -> Dict[str, Any]:
    """Return a snapshot dictionary of all nvdaQrKit settings."""
    return {k: get_setting(k) for k in DEFAULTS}


def get_data_dir() -> Path:
    """Return <configPath>/nvdaQrKit (portable-NVDA and -c compatible)."""
    return Path(globalVars.appArgs.configPath) / CONFIG_SECTION
