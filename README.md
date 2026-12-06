# ChangeGuard

A standalone GRC (Governance, Risk, and Compliance) project for testing GitHub change-management controls using the GitHub REST API.

## Purpose

ChangeGuard implements automated control testing to identify potential change-management and segregation-of-duties exceptions in GitHub repositories. The initial control (CHANGE-001) verifies that pull request reviewers and mergers are different accounts.

## Project Goals

This is a portfolio project demonstrating:
- Automated evidence collection from GitHub
- Deterministic control testing logic
- Clear exception identification and documentation
- Testable, independently verifiable results
- Professional audit-focused architecture

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.11+ |
| API Access | GitHub REST API |
| Configuration | python-dotenv |
| Testing | Pytest |

## Controls

### CHANGE-001: Segregation of Duties in Pull Request Reviews

**Objective:** Identify pull requests where the approving reviewer and the account that merged the change are the same, or where a pull request author approved their own change.

**Test:** Compare pull request review records against the merge account.

**Expected result:** All approved pull requests are merged by a different account than the approver(s).

## Project Structure

```
changeguard/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── src/
│   └── changeguard/
│       ├── __init__.py
│       ├── config.py           # Environment and configuration
│       ├── github_client.py     # GitHub API connectivity
│       └── controls.py          # Control testing logic
└── tests/
    ├── __init__.py
    ├── test_config.py
    ├── test_controls.py
    └── fixtures/
        └── github_responses.py  # Mock API responses
```

## Setup

### 1. Clone or download the repository
```bash
cd /path/to/changeguard
```

### 2. Create a Python virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure GitHub access (optional)

Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```

Add your GitHub credentials:
```
GITHUB_TOKEN=your_token_here
GITHUB_OWNER=your_username
GITHUB_REPOSITORY=your_repo
```

**Security note:** The `.env` file is excluded from version control. Never commit credentials.

### 5. Run tests
```bash
pytest -v
```

## Usage

### Testing a repository with live GitHub API
```python
from changeguard.controls import CHANGE_001
from changeguard.config import load_config

config = load_config()
findings = CHANGE_001.test(config)
print(findings)
```

### Testing with mock data
```python
from tests.fixtures.github_responses import mock_prs
from changeguard.controls import CHANGE_001

findings = CHANGE_001.test_with_data(mock_prs)
print(findings)
```

## Limitations

- **Sample data:** This project uses mock GitHub API responses for demonstration and testing.
- **Historical accuracy:** Current review metadata may not reflect the approval state at the time of merge. The control documents this limitation explicitly.
- **Rate limiting:** Live API access is subject to GitHub's rate limits.
- **Scope:** CHANGE-001 is the initial control; additional controls can be added incrementally.

## Documentation

- [Architecture](docs/architecture.md) — Module responsibilities and data flow
- [Control testing methodology](docs/testing_methodology.md) — How controls are tested and exceptions identified
- [Security](docs/security.md) — Credential handling and data protection

## License

MIT
