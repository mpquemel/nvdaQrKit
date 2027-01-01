"""Unit tests for core/storage.py and config_store.py (opt-in history, favorites, profiles)."""

from __future__ import annotations

from pathlib import Path

from globalPlugins.nvdaQrKit.config_store import (
    CONFIG_SECTION,
    get_setting,
    init_config,
    set_setting,
)
from globalPlugins.nvdaQrKit.core.models import QrPreset
from globalPlugins.nvdaQrKit.core.storage import QrKitStorage


def test_history_is_strictly_opt_in_and_excludes_sensitive_by_default(tmp_path: Path) -> None:
    storage = QrKitStorage(tmp_path)

    # Disabled by default -> history.json MUST NOT EXIST on disk!
    entry = storage.record_history(
        action="decoded",
        content="https://example.org",
        enable_history=False,
    )
    assert entry is None
    assert not storage.history_path.exists()

    # Enabled, exclude_sensitive=True -> Wi-Fi password and 2FA secret MUST NOT be stored!
    wifi_entry = storage.record_history(
        action="decoded",
        content="WIFI:T:WPA;S:Home;P:SuperSecret123;;",
        enable_history=True,
        exclude_sensitive=True,
    )
    assert wifi_entry is None
    otp_entry = storage.record_history(
        action="decoded",
        content="otpauth://totp/App:user?secret=ABCDEF123456",
        enable_history=True,
        exclude_sensitive=True,
    )
    assert otp_entry is None
    assert not storage.history_path.exists()

    # Safe URL recorded when enabled, respecting max_items cap
    for i in range(7):
        storage.record_history(
            action="generated",
            content=f"https://example.org/{i}",
            enable_history=True,
            exclude_sensitive=True,
            max_items=5,
        )
    loaded = storage.load_history()
    assert len(loaded) == 5
    assert loaded[0].content == "https://example.org/6"

    # Immediate wipe removes history.json completely
    assert storage.clear_history() is True
    assert not storage.history_path.exists()


def test_favorites_crud_export_import_and_corrupt_json_recovery(tmp_path: Path) -> None:
    storage = QrKitStorage(tmp_path)
    assert storage.load_favorites() == []
    assert not storage.favorites_path.exists()

    fav = storage.add_favorite(name="My Site", content="https://example.org", ecc="Q")
    assert fav.payload_kind == "url"
    assert storage.favorites_path.is_file()

    assert storage.rename_favorite(fav.id, "Official Website") is True
    assert storage.load_favorites()[0].name == "Official Website"

    backup = tmp_path / "backup.json"
    assert storage.export_favorites(backup) == 1

    assert storage.delete_favorite(fav.id) is True
    assert storage.load_favorites() == []

    imported = storage.import_favorites(backup, merge=True)
    assert imported == 1
    assert storage.load_favorites()[0].name == "Official Website"

    # Corrupt JSON file must recover cleanly without crashing
    storage.favorites_path.write_text("{corrupt json!!!", encoding="utf-8")
    assert storage.load_favorites() == []

    # Custom user presets
    custom = QrPreset(
        id="custom_brand",
        name="Brand Blue",
        description="Custom brand preset",
        ecc="Q",
        scale=12,
        dark_color="#003366",
        light_color="#FFFFFF",
        builtin=False,
    )
    storage.save_custom_preset(custom)
    loaded_presets = storage.load_custom_presets()
    assert len(loaded_presets) == 1 and loaded_presets[0].id == "custom_brand"


def test_config_store_defaults_base_profile_and_config_sections(isolated_nvda_env: Path) -> None:
    import config

    init_config()
    assert CONFIG_SECTION in config.conf.spec
    assert CONFIG_SECTION in config.configSections.registered
    assert config.configSections.registered[CONFIG_SECTION]["isBaseOnly"] is True

    assert get_setting("enableHistory") is False
    assert get_setting("excludeSensitiveFromHistory") is True
    assert get_setting("defaultEcc") == "M"
    assert get_setting("useLayeredKeyMode") is False

    # Writing privacy key goes to base profile (profiles[0])
    set_setting("enableHistory", True)
    assert config.conf.profiles[0][CONFIG_SECTION]["enableHistory"] is True
    assert get_setting("enableHistory") is True
