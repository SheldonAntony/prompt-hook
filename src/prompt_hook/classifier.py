"""Keyword-scoring classifier for developer prompts."""
from __future__ import annotations

from .schemas import TASK_TYPES, TaskType


def classify(prompt: str) -> list[TaskType]:
    """Return task types whose score is within 1 point of the top scorer.

    An empty or whitespace-only prompt returns [].
    Tie handling: any task type whose score is >= (max_score - 1) is included.
    """
    if not prompt.strip():
        return []

    lower = prompt.lower()
    scored = [
        (task, sum(1 for kw in task.keywords if kw in lower))
        for task in TASK_TYPES
    ]
    scored = [(task, s) for task, s in scored if s > 0]

    if not scored:
        return []

    max_score = max(s for _, s in scored)
    return [task for task, s in scored if s >= max_score - 1]
