# prompt-hook

A [Claude Code](https://claude.ai/code) hook that enriches short prompts with
targeted context before they reach Claude. When you type a brief prompt like
*"fix the login bug"*, the hook detects what kind of task it is, asks you **one
focused question**, and prepends your answer as `additionalContext`.

## How It Works

1. You submit a prompt in Claude Code.
2. The `UserPromptSubmit` hook intercepts it.
3. The hook classifies the prompt by task type (Bug Fix, Feature, Refactor, …).
4. It detects what context is missing from the prompt.
5. It asks you **exactly one** focused question (e.g. *"What is the expected behavior?"*).
6. Your answer is sent back to Claude as `additionalContext`.
7. Claude receives a richer prompt without you having to write an essay.

## Install

```bash
pip install prompt-hook
prompt-hook install
```

`prompt-hook install` appends the hook entry to `~/.claude/settings.json`.
It is safe to run multiple times — it will not create duplicates.

## Per-Project Setup

Copy `CLAUDE.md` into your project root so Claude knows how to interpret the
`additionalContext` field it receives:

```bash
cp "$(python -c 'import prompt_hook, os; print(os.path.dirname(prompt_hook.__file__))')/CLAUDE.md" .
```

Or paste the contents of [CLAUDE.md](CLAUDE.md) manually.

## Uninstall

```bash
prompt-hook uninstall
```

This removes the hook entry from `~/.claude/settings.json` while preserving
all other settings.

## Escape Hatches

The hook passes through without asking questions in any of these cases:

| Condition | Reason |
|-----------|--------|
| Prompt starts with `!!` | Explicit bypass — no questions asked |
| Non-interactive terminal | Can't ask questions in CI or piped scripts |
| Prompt > 40 words | Already detailed enough |
| Prompt contains ` ``` ` | Contains a code block — already specific |
| < 10 words **and** no task keywords | Too vague to classify meaningfully |

## Supported Task Types

| Type | Trigger keywords (examples) |
|------|-----------------------------|
| Bug Fix | fix, bug, error, crash, broken, failing |
| Feature | add, implement, create, build, integrate |
| Refactor | refactor, clean up, restructure, simplify |
| Code Review | review, check, audit, inspect, evaluate |
| Testing | test, unit test, coverage, pytest, mock |
| Documentation | document, docs, docstring, readme, comment |
| Architecture | design, architect, schema, system, pattern |

## CLI Reference

```
prompt-hook run          # Read hook payload from stdin (called by Claude Code)
prompt-hook install      # Add hook to ~/.claude/settings.json
prompt-hook uninstall    # Remove hook from ~/.claude/settings.json
prompt-hook --help       # Show help
```

## Customize

To add task types or tweak questions, edit
`src/prompt_hook/schemas.py` in a local clone:

```python
from prompt_hook.schemas import TaskType, Slot, TASK_TYPES

TASK_TYPES.append(
    TaskType(
        name="Deploy",
        keywords=["deploy", "release", "ship", "publish"],
        slots=[
            Slot(
                key="environment",
                question="Which environment? (staging / production)",
                required=True,
                hints=["staging", "prod", "production", "environment"],
            ),
        ],
    )
)
```

## Development

```bash
git clone https://github.com/yourusername/prompt-hook
cd prompt-hook
pip install -e ".[dev]"
pytest
ruff check .
mypy src/prompt_hook
python -m build   # produces wheel + sdist in dist/
```

## License

MIT
