"""Context gap detection and interactive user questioning."""
from __future__ import annotations

import sys

from .schemas import Slot, TaskType


def _is_already_in_prompt(hints: list[str], prompt: str) -> bool:
    """Return True if any hint word appears in the prompt (case-insensitive)."""
    lower = prompt.lower()
    return any(hint in lower for hint in hints)


def detect_gaps(task_types: list[TaskType], prompt: str) -> list[Slot]:
    """Return slots whose content is not already implied by the prompt.

    De-duplicates by slot key across multiple task types so each key is
    only evaluated once even when several task types share it.
    """
    seen: set[str] = set()
    gaps: list[Slot] = []
    for task in task_types:
        for slot in task.slots:
            if slot.key not in seen:
                seen.add(slot.key)
                if not _is_already_in_prompt(slot.hints, prompt):
                    gaps.append(slot)
    return gaps


def ask_user(gaps: list[Slot]) -> dict[str, str]:
    """Ask exactly ONE required question and return {key: answer}.

    Returns {} if:
    - no required slots are missing, or
    - the user provides a blank answer, or
    - stdin is not available (EOFError).
    """
    for slot in gaps:
        if slot.required:
            print(f"\n{slot.question} ", end="", flush=True, file=sys.stderr)
            try:
                answer = input().strip()
            except EOFError:
                return {}
            if answer:
                return {slot.key: answer}
            return {}
    return {}


def build_context(
    prompt: str,
    task_types: list[TaskType],
    answers: dict[str, str],
    gaps: list[Slot] | None = None,
) -> str:
    """Assemble the additionalContext string from classification and answers."""
    # Build a key→question map from the gap slots so labels match schemas.py
    question_for: dict[str, str] = {}
    if gaps:
        for slot in gaps:
            question_for[slot.key] = slot.question

    type_names = ", ".join(t.name for t in task_types)
    lines = [
        "--- Additional Context (treat this as authoritative) ---",
        f"Task Type: {type_names}",
        f"Original Prompt: {prompt}",
    ]
    for key, value in answers.items():
        label = question_for.get(key, key.replace("_", " ").title())
        lines.append(f"{label}: {value}")
    return "\n".join(lines)
