# -*- coding: UTF-8 -*-
"""Installation hooks for NVDA QR Kit.

Preserves all existing user data (favorites, presets, opt-in history) during
upgrades and prepares the base-only configuration section when supported.
"""

from __future__ import annotations

from pathlib import Path


def onInstall() -> None:
    """Prepare persistent user data directory safely on add-on installation."""
    try:
        import NVDAState

        if not NVDAState.shouldWriteToDisk():
            return
    except Exception:
        pass

    try:
        import globalVars

        data_dir = Path(globalVars.appArgs.configPath) / "nvdaQrKit"
        data_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

    # Register persistent config section on NVDA 2026.3+ if available
    try:
        import config

        if hasattr(config, "configSections") and hasattr(config.configSections, "registerSection"):
            from globalPlugins.nvdaQrKit.config_store import CONFSPEC, CONFIG_SECTION

            config.configSections.registerSection(CONFIG_SECTION, CONFSPEC, isBaseOnly=True)
    except Exception:
        pass
