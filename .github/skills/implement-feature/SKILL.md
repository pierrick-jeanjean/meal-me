---
name: implement-feature
description: Implement or extend product behavior in the MealMe Python project. Use when asked to add a feature or change existing behavior.
argument-hint: "[feature request and acceptance criteria]"
---

# Implement a feature

Use the user's request and conversation as the feature description. Identify observable acceptance criteria from the request; ask for clarification before editing if an important behavior or constraint is ambiguous.

## Required workflow
1. Read the entire repository-root `AGENTS.md` before exploring or editing. Treat it as required. If it is missing or unreadable, stop and tell the user.
2. Inspect the current worktree and relevant implementation, tests, and documentation. Preserve existing user changes.
3. Clarify acceptance criteria, identify the correct architecture layer, and briefly state the approach. Ask before proceeding if an important requirement is ambiguous.
4. Write or update focused tests for the expected behavior **before changing production code**.
5. Run the focused tests and confirm they fail for the expected reason. If they fail because of a test or setup problem, fix that first. For focused runs, use `pytest <test-file> --no-cov` to avoid the project's global coverage threshold.
6. Implement the smallest change that makes the tests pass. Refactor with tests green; do not add unrelated changes, unnecessary dependencies, or external side effects.
7. Run the applicable project checks listed in `AGENTS.md`. Report exact results; never claim a check passed unless it was run successfully. Run full `pytest` for final verification.
8. Review the final diff for correctness, architecture, scope, and unintended changes. If TDD does not apply to the task, explain why.

Finish with a concise report of what changed, checks run and their results, and anything blocked or still uncertain.
