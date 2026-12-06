"""
Architecture - ChangeGuard Module Organization
"""

## Module Overview

ChangeGuard is organized into focused modules that separate concerns:

### `config.py`

**Responsibility:** Environment configuration and credential handling.

- Loads configuration from `.env` file using `python-dotenv`
- Provides a `Config` dataclass with GitHub API settings
- Never hardcodes or logs credentials

**Used by:** All modules that need GitHub API access.

### `github_client.py`

**Responsibility:** GitHub REST API communication.

- Handles API requests (pagination, authentication)
- Provides methods to retrieve PRs and reviews
- Raises explicit exceptions for API failures
- Independent of control testing logic

**Used by:** Control modules that need live GitHub data.

### `controls.py`

**Responsibility:** Control testing logic.

- Implements CHANGE-001 (segregation of duties)
- Provides two execution modes:
  - `test()` — Uses live GitHub API (requires valid config)
  - `test_with_data()` — Uses provided PR/review data (testable)
  - `test_with_client()` — Uses provided client (intermediate)
- Returns consistent result structure with findings
- Logic is deterministic and independently testable

## Data Flow

```
Environment Variables (.env)
       ↓
config.py (Config object)
       ↓
       ├─→ github_client.py (GitHub API client)
       │          ↓
       │   GitHub REST API
       │          ↓
       │   PR and review data
       │          ↓
       └─→ controls.py (CHANGE-001)
              ↓
         Finding objects
              ↓
         Test results (JSON-serializable)
```

## Testing Strategy

**Unit tests** (`test_config.py`, `test_controls.py`):
- Test control logic without external API calls
- Use mock data from `fixtures/github_responses.py`
- Cover normal cases, exceptions, edge cases, and error conditions
- Run offline and fast

**Integration tests** (not yet implemented):
- Would test against a local GitHub test repository
- Would verify github_client pagination and error handling
- Would confirm end-to-end data flow

## Exception Handling

Control testing distinguishes between:
- **Control exceptions:** PRs that violate the control (findings list)
- **Test errors:** API failures or data issues (error field in result)
- **Normal cases:** PRs that pass the control (no findings)

Result structure:
```json
{
  "control_id": "CHANGE-001",
  "status": "pass|fail|error",
  "findings": [...],
  "records_tested": N,
  "exceptions_found": N,
  "execution_timestamp": "ISO-8601",
  "error": "optional error message"
}
```

## Extension Points

Future controls can follow the same pattern:
1. Create a new control class (e.g., `CHANGE_002`)
2. Implement `test()` and `test_with_data()` methods
3. Return consistent result structure
4. Add unit tests with mock data
5. Add to test execution coordinator
