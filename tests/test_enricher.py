"""Tests for detect_gaps, ask_user, and build_context."""
from __future__ import annotations

from unittest.mock import patch

from prompt_hook.enricher import (
    _is_already_in_prompt,
    ask_user,
    build_context,
    detect_gaps,
)
from prompt_hook.schemas import Slot, TaskType

# ── helpers ──────────────────────────────────────────────────────────────────

def _task(name: str, *slots: Slot) -> TaskType:
    return TaskType(name=name, keywords=["fix"], slots=list(slots))


def _slot(key: str, required: bool, hints: list[str] | None = None) -> Slot:
    return Slot(key=key, question=f"Question for {key}?", required=required, hints=hints or [])


# ── _is_already_in_prompt ────────────────────────────────────────────────────

def test_hint_present_returns_true() -> None:
    assert _is_already_in_prompt(["expected", "should"], "it should return 200") is True


def test_hint_absent_returns_false() -> None:
    assert _is_already_in_prompt(["expected", "should"], "fix the login bug") is False


def test_hint_case_insensitive() -> None:
    assert _is_already_in_prompt(["expected"], "The EXPECTED result is 200") is True


def test_empty_hints_returns_false() -> None:
    assert _is_already_in_prompt([], "any prompt") is False


def test_partial_hint_match() -> None:
    # "expect" is a substring of "expected" — hints are substring-matched
    assert _is_already_in_prompt(["expected"], "I expected it to work") is True


# ── detect_gaps ──────────────────────────────────────────────────────────────

def test_detect_gaps_returns_missing_slots() -> None:
    task = _task("Bug Fix", _slot("expected", required=True, hints=["expected", "should"]))
    gaps = detect_gaps([task], "fix the login page")
    assert any(s.key == "expected" for s in gaps)


def test_detect_gaps_skips_already_answered_slot() -> None:
    task = _task("Bug Fix", _slot("expected", required=True, hints=["expected", "should"]))
    gaps = detect_gaps([task], "fix the login page, it should return 200")
    assert not any(s.key == "expected" for s in gaps)


def test_detect_gaps_deduplicates_across_task_types() -> None:
    slot = _slot("expected", required=True, hints=[])
    task1 = _task("Bug Fix", slot)
    task2 = _task("Feature", slot)
    gaps = detect_gaps([task1, task2], "fix something")
    keys = [s.key for s in gaps]
    assert keys.count("expected") == 1


def test_optional_slots_included_in_gaps() -> None:
    task = _task("Bug Fix", _slot("repro", required=False, hints=["reproduce"]))
    gaps = detect_gaps([task], "fix login")
    assert any(s.key == "repro" for s in gaps)


def test_all_slots_present_returns_empty_gaps() -> None:
    task = _task(
        "Bug Fix",
        _slot("expected", required=True, hints=["expected"]),
        _slot("actual", required=True, hints=["actual"]),
    )
    gaps = detect_gaps([task], "the expected value differs from the actual value")
    assert gaps == []


# ── ask_user ─────────────────────────────────────────────────────────────────

def test_ask_user_asks_first_required_slot() -> None:
    gaps = [
        _slot("expected", required=True),
        _slot("actual", required=True),
    ]
    with patch("builtins.input", return_value="200 OK"):
        result = ask_user(gaps)
    assert result == {"expected": "200 OK"}


def test_ask_user_skips_optional_before_required() -> None:
    gaps = [
        _slot("repro", required=False),
        _slot("expected", required=True),
    ]
    with patch("builtins.input", return_value="redirect to dashboard"):
        result = ask_user(gaps)
    # Optional slot skipped; required slot asked
    assert "expected" in result
    assert "repro" not in result


def test_ask_user_returns_empty_when_no_required_slots() -> None:
    gaps = [_slot("repro", required=False)]
    result = ask_user(gaps)
    assert result == {}


def test_ask_user_returns_empty_on_eof() -> None:
    gaps = [_slot("expected", required=True)]
    with patch("builtins.input", side_effect=EOFError):
        result = ask_user(gaps)
    assert result == {}


def test_ask_user_returns_empty_on_blank_answer() -> None:
    gaps = [_slot("expected", required=True)]
    with patch("builtins.input", return_value="   "):
        result = ask_user(gaps)
    assert result == {}


def test_ask_user_returns_empty_list_of_gaps() -> None:
    assert ask_user([]) == {}


# ── build_context ─────────────────────────────────────────────────────────────

def test_build_context_contains_task_type() -> None:
    task = _task("Bug Fix")
    ctx = build_context("fix login", [task], {"expected": "200 OK"})
    assert "Task Type: Bug Fix" in ctx


def test_build_context_contains_original_prompt() -> None:
    task = _task("Bug Fix")
    ctx = build_context("fix login", [task], {})
    assert "Original Prompt: fix login" in ctx


def test_build_context_contains_separator() -> None:
    task = _task("Bug Fix")
    ctx = build_context("fix login", [task], {})
    assert "--- Additional Context (treat this as authoritative) ---" in ctx


def test_build_context_contains_answer_value() -> None:
    task = _task("Bug Fix")
    ctx = build_context("fix login", [task], {"expected": "redirect to home"})
    assert "redirect to home" in ctx


def test_build_context_multiple_task_types() -> None:
    task1 = _task("Bug Fix")
    task2 = _task("Testing")
    ctx = build_context("fix login", [task1, task2], {})
    assert "Bug Fix" in ctx
    assert "Testing" in ctx


def test_build_context_uses_slot_question_as_label() -> None:
    # When gaps are passed, the slot's question text should be used as the label
    gap = Slot(key="expected", question="What is the expected behavior?", required=True)
    task = _task("Bug Fix", gap)
    ctx = build_context("fix login", [task], {"expected": "200 OK"}, gaps=[gap])
    assert "What is the expected behavior?: 200 OK" in ctx


def test_build_context_falls_back_to_key_title_without_gaps() -> None:
    task = _task("Feature")
    ctx = build_context("add feature", [task], {"test_type": "unit"})
    assert "Test Type: unit" in ctx
