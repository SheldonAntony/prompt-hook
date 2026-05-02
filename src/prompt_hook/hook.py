"""Main hook entry point — reads Claude Code hook payload from stdin."""
from __future__ import annotations

import json
import sys

from .classifier import classify
from .enricher import ask_user, build_context, detect_gaps
from .schemas import TASK_TYPES


def _word_count(text: str) -> int:
    return len(text.split())


def _has_task_keywords(text: str) -> bool:
    """Quick check: does the prompt mention any recognised task keyword?"""
    lower = text.lower()
    return any(kw in lower for task in TASK_TYPES for kw in task.keywords)


def main() -> None:
    """Process a Claude Code UserPromptSubmit payload.

    Reads JSON from stdin, applies four escape hatches, then optionally
    enriches the prompt with additionalContext gathered interactively.

    Output contract:
      - ``{}``                               — pass through unchanged
      - ``{"additionalContext": "..."}``     — inject context before prompt
    """
    # ── Read hook payload ──────────────────────────────────────────────────
    try:
        raw = sys.stdin.read()
        payload: dict[str, object] = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        print("{}")
        return

    prompt = str(payload.get("prompt", ""))

    # ── Escape hatch 1: !! prefix bypass ──────────────────────────────────
    if prompt.startswith("!!"):
        print("{}")
        return

    # ── Escape hatch 2: non-interactive environment ────────────────────────
    # isatty() returns True when Claude Code invokes the hook via a pty so
    # that interactive questions are possible.  When stdin is a plain pipe
    # (CI, scripts, tests that opt out) we pass through silently.
    if not sys.stdin.isatty():
        print("{}")
        return

    word_count = _word_count(prompt)

    # ── Escape hatch 3: long / detailed prompt (>40 words OR code block) ──
    if word_count > 40 or "```" in prompt:
        print("{}")
        return

    # ── Escape hatch 4: trivial prompt (<10 words AND no task keywords) ───
    if word_count < 10 and not _has_task_keywords(prompt):
        print("{}")
        return

    # ── Classify ───────────────────────────────────────────────────────────
    task_types = classify(prompt)
    if not task_types:
        print("{}")
        return

    # ── Detect gaps and ask ONE question ──────────────────────────────────
    gaps = detect_gaps(task_types, prompt)
    answers = ask_user(gaps)

    if not answers:
        print("{}")
        return

    context = build_context(prompt, task_types, answers, gaps)
    print(json.dumps({"additionalContext": context}))
