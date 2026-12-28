# Agents instructions

## Before changing code

- Read the relevant implementation, tests, and project documentation first.
- Keep changes focused on the requested behavior; avoid unrelated refactors.
- Preserve existing user changes and established project patterns.
- If requirements are ambiguous or a requested change conflicts with the architecture, explain the issue and ask before proceeding.

## Architecture

- Preserve the dependency direction: `presentation -> application -> domain` and `infrastructure -> application -> domain`.
- `domain` and `application` must not import presentation or infrastructure modules.
- Define external dependencies as ports in `application/ports`; implement them in `infrastructure/adapters`.
- Construct concrete adapters and wire use cases in `bootstrap.py`.

## Quality and safety

- Support Python 3.11 and newer; follow the strict mypy and Ruff configuration in `pyproject.toml`.
- Prefer precise types, explicit error handling, and small changes over broad casts, silent fallbacks, or broad exception handling.
- For behavior changes, write a focused test first, run it to confirm it fails for the expected reason, then implement the smallest change that makes it pass. Refactor with tests green. For changes where TDD doesn’t apply, briefly explain why.
- Add focused tests for behavior changes and meaningful edge cases. Do not weaken assertions or reduce coverage requirements to make a change pass.
- Do not add dependencies, access secrets, or introduce external side effects unless the task requires it.
- Do not claim a check passed unless you ran it successfully; report checks that could not be run.
- Review the final diff for scope, architecture, and unintended changes.

## Project checks

CI runs:

```text
pre-commit run --all-files
mypy src tests
pytest
pip-audit
```

The CI matrix tests Python 3.11, 3.12, and 3.13. Pytest is configured to require 100% coverage.
