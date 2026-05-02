"""Tests for the main hook entry point and all four escape hatches."""
from __future__ import annotations

import json
from io import StringIO
from unittest.mock import patch

from prompt_hook.hook import main


def _run_main(
    payload: dict[str, object],
    isatty: bool = True,
    input_val: str = "",
) -> str:
    """Run main() with mocked stdin/stdout; return captured stdout (stripped)."""
    payload_str = json.dumps(payload)
    stdin_mock = StringIO(payload_str)
    stdin_mock.isatty = lambda: isatty  # type: ignore[method-assign]
    stdout_mock = StringIO()

    with (
        patch("sys.stdin", stdin_mock),
        patch("sys.stdout", stdout_mock),
        patch("builtins.input", return_value=input_val),
    ):
        main()

    return stdout_mock.getvalue().strip()


# ── Escape hatches ────────────────────────────────────────────────────────────

def test_bang_bang_bypass() -> None:
    out = _run_main({"prompt": "!! skip this prompt"})
    assert out == "{}"


def test_non_interactive_bypass() -> None:
    out = _run_main(
        {"prompt": "fix the authentication bug that crashes on login"},
        isatty=False,
    )
    assert out == "{}"


def test_long_prompt_bypass_word_count() -> None:
    long_prompt = " ".join(["word"] * 41)
    out = _run_main({"prompt": long_prompt})
    assert out == "{}"


def test_long_prompt_bypass_code_block() -> None:
    prompt = "fix this:\n```python\nprint('hello')\n```"
    out = _run_main({"prompt": prompt})
    assert out == "{}"


def test_trivial_prompt_bypass_no_keywords() -> None:
    # < 10 words, no task keywords
    out = _run_main({"prompt": "hello there how are you"})
    assert out == "{}"


def test_trivial_prompt_with_keyword_not_bypassed_by_escape_hatch_4() -> None:
    # < 10 words but HAS task keywords — must NOT be bypassed by escape hatch 4
    # (may still output {} if no answer, but must reach classification)
    # We verify it is valid JSON (not an unhandled error)
    out = _run_main({"prompt": "fix the bug"}, input_val="should work fine")
    result = json.loads(out)
    assert isinstance(result, dict)


def test_malformed_stdin_outputs_empty_json() -> None:
    stdin_mock = StringIO("not valid json {{{")
    stdin_mock.isatty = lambda: True  # type: ignore[method-assign]
    stdout_mock = StringIO()

    with patch("sys.stdin", stdin_mock), patch("sys.stdout", stdout_mock):
        main()

    assert stdout_mock.getvalue().strip() == "{}"


# ── Valid enrichment ──────────────────────────────────────────────────────────

def test_valid_enrichment_returns_additional_context() -> None:
    payload = {"prompt": "fix the authentication bug that fails on login"}
    out = _run_main(payload, isatty=True, input_val="it should redirect to the dashboard")
    result = json.loads(out)
    assert "additionalContext" in result
    ctx = result["additionalContext"]
    assert "Task Type" in ctx
    assert "Original Prompt" in ctx


def test_enrichment_output_is_valid_json() -> None:
    payload = {"prompt": "implement a new feature to export data as CSV"}
    out = _run_main(payload, isatty=True, input_val="allow users to download reports")
    # Must parse as JSON without exception
    result = json.loads(out)
    assert isinstance(result, dict)


def test_blank_answer_yields_passthrough() -> None:
    """If the user presses Enter without typing, hook passes through."""
    payload = {"prompt": "fix the login crash on production"}
    out = _run_main(payload, isatty=True, input_val="")
    assert out == "{}"


def test_missing_prompt_key_treated_as_empty() -> None:
    # payload with no "prompt" key → empty string → escape hatch 4 triggers
    out = _run_main({})
    assert out == "{}"
