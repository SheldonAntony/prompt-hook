"""Command-line interface for prompt-hook."""
from __future__ import annotations

import argparse
import sys

from .installer import (
    add_hook,
    get_settings_path,
    is_already_installed,
    read_settings,
    remove_hook,
    write_settings,
)

_HOOK_COMMAND = "prompt-hook run"


def cmd_run(args: argparse.Namespace) -> int:  # noqa: ARG001
    """Read hook payload from stdin and write enriched output to stdout."""
    from .hook import main

    main()
    return 0


def cmd_install(args: argparse.Namespace) -> int:  # noqa: ARG001
    """Install the hook into ~/.claude/settings.json."""
    path = get_settings_path()
    try:
        settings = read_settings(path)
    except ValueError as exc:
        print(f"Error reading {path}: {exc}", file=sys.stderr)
        return 1

    if is_already_installed(settings, _HOOK_COMMAND):
        print("prompt-hook is already installed.")
        return 0

    settings = add_hook(settings, _HOOK_COMMAND)
    write_settings(path, settings)
    print(f"prompt-hook installed to {path}")
    return 0


def cmd_uninstall(args: argparse.Namespace) -> int:  # noqa: ARG001
    """Remove the hook from ~/.claude/settings.json."""
    path = get_settings_path()
    if not path.exists():
        print("~/.claude/settings.json not found — nothing to do.")
        return 0

    try:
        settings = read_settings(path)
    except ValueError as exc:
        print(f"Error reading {path}: {exc}", file=sys.stderr)
        return 1

    if not is_already_installed(settings, _HOOK_COMMAND):
        print("prompt-hook is not installed — nothing to do.")
        return 0

    settings = remove_hook(settings, _HOOK_COMMAND)
    write_settings(path, settings)
    print(f"prompt-hook removed from {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prompt-hook",
        description="Claude Code prompt enrichment hook",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Read hook payload from stdin and enrich it")
    run_p.set_defaults(func=cmd_run)

    install_p = sub.add_parser(
        "install", help="Add hook to ~/.claude/settings.json"
    )
    install_p.set_defaults(func=cmd_install)

    uninstall_p = sub.add_parser(
        "uninstall", help="Remove hook from ~/.claude/settings.json"
    )
    uninstall_p.set_defaults(func=cmd_uninstall)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    sys.exit(args.func(args))
