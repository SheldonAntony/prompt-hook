"""Task type definitions for the prompt hook classifier."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Slot:
    """A piece of context to potentially gather from the user."""

    key: str
    question: str
    required: bool
    hints: list[str] = field(default_factory=list)


@dataclass
class TaskType:
    """A recognised category of development task."""

    name: str
    keywords: list[str]
    slots: list[Slot]


TASK_TYPES: list[TaskType] = [
    TaskType(
        name="Bug Fix",
        keywords=[
            "fix", "bug", "error", "broken", "crash", "issue", "fail",
            "failing", "exception", "traceback", "wrong", "incorrect",
            "not working", "doesn't work", "problem",
        ],
        slots=[
            Slot(
                key="expected",
                question="What is the expected behavior?",
                required=True,
                hints=["should", "expected", "want", "suppose", "meant to"],
            ),
            Slot(
                key="actual",
                question="What is the actual/current behavior?",
                required=True,
                hints=["actual", "currently", "instead", "but", "however"],
            ),
            Slot(
                key="repro",
                question="What are the steps to reproduce?",
                required=False,
                hints=["reproduce", "repro", "steps", "when i", "if i"],
            ),
        ],
    ),
    TaskType(
        name="Feature",
        keywords=[
            "add", "implement", "create", "build", "new feature", "feature",
            "support", "enable", "allow", "want to", "need to", "integrate",
        ],
        slots=[
            Slot(
                key="goal",
                question="What is the goal or purpose of this feature?",
                required=True,
                hints=["goal", "purpose", "so that", "because", "want to", "in order"],
            ),
            Slot(
                key="constraints",
                question="Any constraints or requirements to keep in mind?",
                required=False,
                hints=["constraint", "require", "must", "should", "limitation", "only"],
            ),
        ],
    ),
    TaskType(
        name="Refactor",
        keywords=[
            "refactor", "clean up", "cleanup", "restructure", "reorganize",
            "simplify", "rewrite", "extract", "rename", "move",
        ],
        slots=[
            Slot(
                key="motivation",
                question="Why is this refactoring needed?",
                required=True,
                hints=["because", "since", "motivation", "reason", "makes it"],
            ),
            Slot(
                key="scope",
                question="What is the scope? (specific files, module, or entire codebase)",
                required=False,
                hints=["scope", "file", "module", "class", "function", "only"],
            ),
        ],
    ),
    TaskType(
        name="Code Review",
        keywords=[
            "review", "check", "look at", "audit", "inspect", "evaluate",
            "assess", "feedback", "thoughts on",
        ],
        slots=[
            Slot(
                key="focus",
                question="What should the review focus on? (e.g. security, performance, style)",
                required=True,
                hints=["focus", "look for", "care about", "security", "performance", "style"],
            ),
        ],
    ),
    TaskType(
        name="Testing",
        keywords=[
            "test", "tests", "unit test", "integration test", "coverage",
            "pytest", "spec", "mock", "assert", "write tests",
        ],
        slots=[
            Slot(
                key="test_type",
                question="What type of tests? (unit, integration, e2e, etc.)",
                required=True,
                hints=["unit", "integration", "e2e", "end-to-end", "functional"],
            ),
            Slot(
                key="coverage_target",
                question="What should the tests specifically cover?",
                required=False,
                hints=["cover", "test case", "scenario", "edge case"],
            ),
        ],
    ),
    TaskType(
        name="Documentation",
        keywords=[
            "document", "docs", "docstring", "readme", "comment", "explain",
            "describe", "write docs", "add comments",
        ],
        slots=[
            Slot(
                key="audience",
                question="Who is the target audience? (end users, developers, etc.)",
                required=True,
                hints=["audience", "user", "developer", "for", "who"],
            ),
            Slot(
                key="doc_format",
                question="What format? (docstrings, README, inline comments, etc.)",
                required=False,
                hints=["format", "docstring", "readme", "markdown", "inline"],
            ),
        ],
    ),
    TaskType(
        name="Architecture",
        keywords=[
            "architect", "design", "structure", "pattern", "system", "schema",
            "model", "plan", "approach", "how should", "what is the best way",
        ],
        slots=[
            Slot(
                key="constraints",
                question="Any technical constraints or requirements?",
                required=True,
                hints=["constraint", "require", "must", "technology", "stack", "using"],
            ),
            Slot(
                key="scale",
                question="What is the expected scale? (users, data volume, etc.)",
                required=False,
                hints=["scale", "users", "traffic", "size", "volume"],
            ),
        ],
    ),
]
