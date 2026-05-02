"""Settings.json read/write helpers for install and uninstall."""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any


def get_settings_path() -> Path:
    """Return the canonical path to ~/.claude/settings.json."""
    return Path.home() / ".claude" / "settings.json"


def read_settings(path: Path) -> dict[str, Any]:
    """Read settings from *path*.

    Returns ``{}`` if the file does not exist.
    Raises ``ValueError`` if the file contains invalid JSON.
    """
    if not path.exists():
        return {}
    try:
        text = path.read_text(encoding="utf-8")
        result: dict[str, Any] = json.loads(text)
        return result
    except json.JSONDecodeError as exc:
        raise ValueError(f"Malformed JSON in {path}: {exc}") from exc


def write_settings(path: Path, data: dict[str, Any]) -> None:
    """Write *data* to *path* as pretty-printed JSON, creating parent dirs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _get_hook_entries(settings: dict[str, Any]) -> list[Any]:
    hooks: Any = settings.get("hooks", {})
    if not isinstance(hooks, dict):
        return []
    entries: Any = hooks.get("UserPromptSubmit", [])
    if not isinstance(entries, list):
        return []
    return entries  # type: ignore[return-value]


def is_already_installed(settings: dict[str, Any], command: str) -> bool:
    """Return True if *command* is already registered in UserPromptSubmit."""
    for entry in _get_hook_entries(settings):
        if not isinstance(entry, dict):
            continue
        for hook in entry.get("hooks", []):
            if isinstance(hook, dict) and hook.get("command") == command:
                return True
    return False


def add_hook(settings: dict[str, Any], command: str) -> dict[str, Any]:
    """Return a new settings dict with *command* appended to UserPromptSubmit.

    Is a no-op (returns a deep copy) if the command is already installed.
    Never mutates *settings*.
    """
    if is_already_installed(settings, command):
        return copy.deepcopy(settings)

    settings = copy.deepcopy(settings)
    hooks_root: dict[str, Any] = settings.setdefault("hooks", {})
    ups: list[Any] = hooks_root.setdefault("UserPromptSubmit", [])
    ups.append({"hooks": [{"type": "command", "command": command}]})
    return settings


def remove_hook(settings: dict[str, Any], command: str) -> dict[str, Any]:
    """Return a new settings dict with *command* removed from UserPromptSubmit.

    Is a no-op (returns a deep copy) if the command is not present.
    Never mutates *settings*.
    """
    settings = copy.deepcopy(settings)
    entries: list[Any] = (
        settings.get("hooks", {}).get("UserPromptSubmit", [])
    )
    new_entries: list[Any] = []
    for entry in entries:
        if not isinstance(entry, dict):
            new_entries.append(entry)
            continue
        remaining = [
            h for h in entry.get("hooks", [])
            if not (isinstance(h, dict) and h.get("command") == command)
        ]
        if remaining:
            updated = dict(entry)
            updated["hooks"] = remaining
            new_entries.append(updated)

    if "hooks" in settings and "UserPromptSubmit" in settings["hooks"]:
        settings["hooks"]["UserPromptSubmit"] = new_entries
    return settings
