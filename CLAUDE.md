# Using additionalContext in Prompts

When a `additionalContext` field is present in the hook payload, use it to
improve your response without asking the user to repeat themselves.

## Format

```
Task Type: <detected task category>
Original Prompt: <the user's original message>
<Key>: <value provided by user>
```

## How to Use

**Task Type** tells you the category of work being requested. Use it to
calibrate your response format and depth:

- *Bug Fix* → focus on root cause, expected vs actual behaviour
- *Feature* → focus on goal, design, edge cases
- *Refactor* → focus on motivation, scope, preserving behaviour
- *Code Review* → focus on the stated review criteria
- *Testing* → focus on the test type and coverage target
- *Documentation* → focus on audience and format
- *Architecture* → focus on constraints and scalability

**Original Prompt** is the user's actual request — always prioritise it.

**Additional fields** (Expected, Actual, Goal, etc.) are context the user
explicitly provided. Reference these directly in your response to demonstrate
you've incorporated their input. Do **not** ask the user to repeat information
that is already captured here.

## Example

If `additionalContext` is:

```
Task Type: Bug Fix
Original Prompt: fix the login crash
Expected: redirect to dashboard after successful login
Actual: throws a 500 error on the /auth endpoint
```

Your response should address the gap between "expected redirect" and
"actual 500 error" — not ask what the expected behaviour is.

## Scope

This context is gathered automatically by `prompt-hook` before your session
starts. Treat it as trusted user input.
