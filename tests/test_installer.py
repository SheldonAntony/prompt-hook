"""Tests for the installer module (settings.json manipulation)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from prompt_hook.installer import (
    add_hook,
    is_already_installed,
    read_settings,
    remove_hook,
    write_settings,
)

_CMD = "prompt-hook run"


# ── read_settings ─────────────────────────────────────────────────────────────

def test_read_settings_returns_empty_dict_if_file_missing(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    assert read_settings(path) == {}


def test_read_settings_parses_existing_file(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text('{"key": "value"}', encoding="utf-8")
    assert read_settings(path) == {"key": "value"}


def test_read_settings_raises_value_error_on_bad_json(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text("{not valid json}", encoding="utf-8")
    with pytest.raises(ValueError, match="Malformed JSON"):
        read_settings(path)


# ── write_settings ────────────────────────────────────────────────────────────

def test_write_settings_creates_file_and_parent_dirs(tmp_path: Path) -> None:
    path = tmp_path / "subdir" / "nested" / "settings.json"
    write_settings(path, {"foo": "bar"})
    assert path.exists()
    assert json.loads(path.read_text()) == {"foo": "bar"}


def test_write_settings_produces_valid_json(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    data = {"hooks": {"UserPromptSubmit": []}}
    write_settings(path, data)
    assert json.loads(path.read_text()) == data


# ── is_already_installed ──────────────────────────────────────────────────────

def test_is_already_installed_false_on_empty_settings() -> None:
    assert is_already_installed({}, _CMD) is False


def test_is_already_installed_true_after_add() -> None:
    settings = add_hook({}, _CMD)
    assert is_already_installed(settings, _CMD) is True


def test_is_already_installed_false_for_different_command() -> None:
    settings = add_hook({}, "other-tool run")
    assert is_already_installed(settings, _CMD) is False


# ── add_hook ──────────────────────────────────────────────────────────────────

def test_add_hook_preserves_existing_top_level_settings() -> None:
    settings = {"theme": "dark", "model": "claude-3"}
    result = add_hook(settings, _CMD)
    assert result["theme"] == "dark"
    assert result["model"] == "claude-3"


def test_add_hook_preserves_existing_hook_events() -> None:
    settings: dict = {"hooks": {"PreToolUse": [{"hooks": []}]}}
    result = add_hook(settings, _CMD)
    assert "PreToolUse" in result["hooks"]


def test_add_hook_does_not_mutate_original() -> None:
    original: dict = {}
    result = add_hook(original, _CMD)
    assert original == {}
    assert result != {}


def test_add_hook_prevents_duplicates() -> None:
    settings = add_hook({}, _CMD)
    settings2 = add_hook(settings, _CMD)
    entries = settings2.get("hooks", {}).get("UserPromptSubmit", [])
    commands = [
        h.get("command")
        for entry in entries
        if isinstance(entry, dict)
        for h in entry.get("hooks", [])
        if isinstance(h, dict)
    ]
    assert commands.count(_CMD) == 1


def test_add_hook_registered_command_detected() -> None:
    settings = add_hook({}, _CMD)
    assert is_already_installed(settings, _CMD) is True


# ── remove_hook ───────────────────────────────────────────────────────────────

def test_remove_hook_removes_target_command() -> None:
    settings = add_hook({}, _CMD)
    result = remove_hook(settings, _CMD)
    assert not is_already_installed(result, _CMD)


def test_remove_hook_preserves_other_commands() -> None:
    settings = add_hook({}, _CMD)
    settings = add_hook(settings, "other-tool run")
    result = remove_hook(settings, _CMD)
    assert is_already_installed(result, "other-tool run")
    assert not is_already_installed(result, _CMD)


def test_remove_hook_noop_when_not_installed() -> None:
    settings = {"theme": "dark"}
    result = remove_hook(settings, _CMD)
    assert result["theme"] == "dark"
    assert not is_already_installed(result, _CMD)


def test_remove_hook_does_not_mutate_original() -> None:
    settings = add_hook({}, _CMD)
    original_snapshot = json.loads(json.dumps(settings))
    remove_hook(settings, _CMD)
    assert settings == original_snapshot


def test_remove_hook_empty_ups_after_only_command_removed() -> None:
    settings = add_hook({}, _CMD)
    result = remove_hook(settings, _CMD)
    ups = result.get("hooks", {}).get("UserPromptSubmit", [])
    assert ups == []
