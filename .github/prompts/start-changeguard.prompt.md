---
name: start-changeguard
description: Start or resume development of ChangeGuard, a GitHub-based change-management control testing project.
agent: agent
---

Read the repository's `.github/copilot-instructions.md` and the `grc-continuous-assurance` skill first.

Then inspect the current repository and summarize:
- What is already implemented
- The project structure and configuration
- The next smallest useful development step

ChangeGuard is a standalone project for testing change-management controls using the GitHub REST API. Its initial control is CHANGE-001. Use GitHub pull request, review, and merge data to identify potential control exceptions. Treat findings as potential exceptions unless the available evidence supports a stronger conclusion.

Keep this project separate from ControlSight. Do not assume it uses ControlSight's database, schema, files, or implementation. Prefer small, testable steps; protect credentials; keep secrets out of source control; and document data limitations and evidence provenance.

Before making substantial changes, explain the proposed step and wait for approval. Do not make changes merely to match an assumed project plan.
