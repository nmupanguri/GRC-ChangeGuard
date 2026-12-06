# ChangeGuard — Copilot Instructions

## Project purpose

ChangeGuard is a standalone GRC engineering project for testing change-management controls using GitHub data.

The initial control is CHANGE-001. It uses GitHub pull request, review, and merge information to identify potential change-management or segregation-of-duties exceptions.

Keep this repository independent from ControlSight. Do not assume that ControlSight's files, database schema, configuration, or implementation exist here.

## Working approach

- First inspect the existing repository, README, project documentation, and tests.
- Prefer small, incremental, testable changes.
- Before substantial changes, explain the proposed approach and wait for approval.
- Do not invent requirements or assume an implementation phase exists unless it is documented here.
- When a requirement is unclear, identify the uncertainty and ask one focused question.

## Control-testing principles

- Make control logic explicit, deterministic, and testable.
- Distinguish confirmed findings from potential exceptions and data-quality limitations.
- Preserve the evidence and reasoning behind each result, including relevant pull request identifiers and timestamps when available.
- Document assumptions, exclusions, and limitations.
- Do not treat current review data as definitive proof of what was approved at the time of merge unless the available evidence supports that conclusion.
- Include tests for normal cases, exceptions, missing data, and API errors.

## GitHub API and credentials

- Use the GitHub REST API for the project’s GitHub data collection.
- Use the least-privilege access needed for the task.
- Never hard-code tokens or commit credentials.
- Store local secrets in `.env`; commit only a placeholder-based `.env.example`.
- Handle pagination, rate limits, missing fields, and API failures deliberately.
- Do not make live API calls or modify remote GitHub data unless explicitly requested.

## Architecture and dependencies

- Follow the architecture and technology choices documented in this repository.
- Do not add a database, dashboard framework, or dependency without a clear need.
- Keep data collection, control evaluation, persistence, and presentation logic separated where practical.
- If Streamlit is used, treat it as the presentation layer; keep control logic independently testable.
- Avoid coupling the project to ControlSight-specific names, schemas, or paths.

## Documentation and quality

- Update documentation when behavior, configuration, or control logic changes.
- Provide clear setup and run instructions.
- Add or update tests for control logic and important edge cases.
- Keep outputs understandable to an IT auditor: explain what was tested, what evidence was used, and why a result was flagged.
