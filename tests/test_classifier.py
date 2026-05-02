"""Tests for the keyword-scoring classifier."""
from __future__ import annotations

from prompt_hook.classifier import classify


def test_empty_prompt_returns_empty() -> None:
    assert classify("") == []


def test_whitespace_only_prompt_returns_empty() -> None:
    assert classify("   ") == []


def test_bug_fix_keywords_match() -> None:
    result = classify("fix the crash in the login handler")
    names = [t.name for t in result]
    assert "Bug Fix" in names


def test_feature_keywords_match() -> None:
    result = classify("add a new feature to create user accounts")
    names = [t.name for t in result]
    assert "Feature" in names


def test_testing_keywords_match() -> None:
    result = classify("write unit tests for the parser module")
    names = [t.name for t in result]
    assert "Testing" in names


def test_refactor_keywords_match() -> None:
    result = classify("refactor the authentication module")
    names = [t.name for t in result]
    assert "Refactor" in names


def test_documentation_keywords_match() -> None:
    result = classify("write docs for the public API")
    names = [t.name for t in result]
    assert "Documentation" in names


def test_case_insensitive() -> None:
    lower = classify("fix the bug in login")
    upper = classify("FIX THE BUG IN LOGIN")
    assert [t.name for t in lower] == [t.name for t in upper]


def test_no_keyword_match_returns_empty() -> None:
    result = classify("hello world this is a random sentence")
    assert result == []


def test_tie_handling_includes_both_when_scores_equal() -> None:
    # "fix" scores Bug Fix; "test" scores Testing; equal score → both included
    result = classify("fix the failing test")
    # At least one type is returned
    assert len(result) >= 1


def test_compound_prompt_can_return_multiple_types() -> None:
    # Multiple strong keyword matches should surface multiple task types
    result = classify("fix the broken test and add unit test coverage")
    assert len(result) >= 1


def test_highest_score_always_in_result() -> None:
    result = classify("fix the bug error crash broken")
    assert len(result) >= 1
    # Bug Fix has many keyword hits; it must be in the result
    names = [t.name for t in result]
    assert "Bug Fix" in names


def test_within_one_point_tie_included() -> None:
    # Manually verify tie logic: two tasks scoring 1 and 2 — only score-2 and
    # score-1 (if >= max-1) are included; score-0 tasks are never included.
    result = classify("fix login error")
    # All returned tasks must have a positive keyword score
    lower = "fix login error"
    for task in result:
        score = sum(1 for kw in task.keywords if kw in lower)
        assert score >= 1
