# ChangeGuard Dashboard - User Guide

## Overview

The ChangeGuard Dashboard is an interactive Streamlit application for testing and visualizing GitHub change-management controls. It provides real-time insights into pull request review and merge workflows.

## Getting Started

### Prerequisites
- Python 3.11+
- Conda environment with dependencies installed
- GitHub personal access token (configured in `.env`)

### Quick Start

1. **Activate the conda environment:**
   ```bash
   conda activate grc
   ```

2. **Run the dashboard:**
   ```bash
   streamlit run app/Home.py
   ```

3. **Open in browser:**
   ```
   http://localhost:8501
   ```

## Dashboard Pages

### 🏠 Home (Main Page)

**Purpose:** Dashboard entry point and quick test interface

**Features:**
- Repository test interface
- Real-time control execution
- Results summary with metrics
- Quick access to other pages

**How to Use:**
1. Enter repository owner and name (defaults to test-fixtures repo)
2. Click "Run Tests"
3. View results and findings
4. Navigate to detailed pages for more information

**Example:**
- Owner: `nmupanguri`
- Repository: `changeguard-test-fixtures`

---

### 📊 Control Overview

**Purpose:** Detailed control test results and performance metrics

**Features:**
- Full test execution interface
- Control metrics (Status, Records Tested, Exceptions, Pass Rate)
- Control objective and details
- Findings table with sortable columns

**How to Use:**
1. Select test target (Configured Repository or Custom)
2. Click "Run All Controls"
3. Review metrics and findings
4. Click expanders for detailed violation information

**Metrics Explained:**
- **Status:** Overall pass/fail status of all controls
- **Records Tested:** Number of PRs evaluated
- **Exceptions Found:** Number of violations detected
- **Pass Rate:** Percentage of PRs without violations

---

### 🔴 Findings

**Purpose:** Explore and analyze detected control violations

**Features:**
- Comprehensive findings list with expandable details
- Multi-filter capability (exception type, author)
- Detailed violation explanations
- CSV export for audit reports

**Exception Types:**
- `no_approval` - PR merged without any approval
- `same_reviewer_and_merger` - Same person approved and merged
- `author_approved_own_pr` - Author approved their own change

**How to Use:**
1. View findings automatically loaded from latest test
2. Use filters to narrow results
3. Click expanders to read violation details
4. Export as CSV for documentation

---

### 🔍 Evidence Explorer

**Purpose:** Browse and analyze pull request evidence data

**Features:**
- PR data table or detail view
- Documented reviews and mergers
- Review and merge evidence display
- CSV/JSON export capabilities

**Display Modes:**
- **Table Mode:** Quick overview of all PRs
- **Details Mode:** Complete PR information with review evidence

**Data Exported:**
- PR metadata (number, title, author, state)
- Merge information (timestamp, commit hash)
- Documented reviews (from PR descriptions)
- Documented mergers (from commit messages)

**How to Use:**
1. Select view mode (Table or Details)
2. Choose sort order
3. Scroll through PR data
4. Click expanders for full details
5. Export evidence for audit trail

---

## CHANGE-001 Control Details

### Control Objective

Segregation of Duties in Pull Request Reviews: Identify pull requests where
the approving reviewer and the account that merged the change are the same,
or where a pull request author approved their own change.

### Why It Matters

Segregation of duties is a fundamental IT control principle that prevents:
- **Unauthorized changes:** Requires independent review
- **Fraud:** Prevents single person from controlling entire change lifecycle
- **Quality issues:** Ensures multiple eyes on code changes
- **Compliance violations:** Satisfies regulatory requirements

### What It Tests

✅ **Proper Segregation**
- Author, Approver, and Merger are different people
- **Result:** PASS ✓

⚠️ **Same Person Approves & Merges**
- Approver and Merger are the same person (but not author)
- **Result:** CONDITIONAL (depends on policy)

❌ **Self-Approval (Violation)**
- Author approves their own PR
- **Result:** FAIL ✗

❌ **No Approval (Violation)**
- PR merged without any review or approval
- **Result:** FAIL ✗

### Test Scenarios

The test-fixtures repository provides 7 scenarios:

| # | Scenario | PR | Expected | Coverage |
|---|----------|----|----|---|
| 1 | Proper segregation | #1 | ✅ PASS | 3 different people |
| 2 | Same approve & merge | #2 | ⚠️ CONDITIONAL | Policy-dependent |
| 3 | Self-approval | #3 | ❌ FAIL | Violation detection |
| 4 | No approval | #4 | ❌ FAIL | Missing approval |
| 5 | Mixed reviews | #5 | ⚠️ CONDITIONAL | Conflict handling |
| 6 | Closed unmerged | #6 | ✅ N/A | Correctly excluded |
| 7 | Review progression | #7 | ⚠️ CONDITIONAL | History validation |

---

## Configuration

### Environment Variables (.env)

Required for dashboard operation:

```bash
# GitHub API Access
GITHUB_TOKEN=your_personal_access_token_here
GITHUB_OWNER=your_github_username
GITHUB_REPOSITORY=your_repo_name
GITHUB_API_URL=https://api.github.com
```

### .env.example

A template is provided:

```bash
cp .env.example .env
# Edit .env with your credentials
```

### GitHub Token Permissions

Minimum required:
- `Contents: Read` access to target repository
- Repository visibility: Public or Private (with appropriate token scope)

### Setup Instructions

1. Create GitHub personal access token at: https://github.com/settings/tokens
2. Select scopes:
   - `repo` (for private repos) OR `public_repo` (for public repos)
   - `read:user` (optional, for profile info)
3. Copy token to `.env` file
4. Add repository owner and name

---

## Usage Examples

### Example 1: Test the Default Fixture Repository

```bash
# .env already configured with test-fixtures
streamlit run app/Home.py

# In dashboard:
# 1. Click "Run Tests" on Home page
# 2. View results showing 2 violations (Scenarios 3 & 4)
# 3. Navigate to Findings to see details
```

### Example 2: Test a Custom Repository

```bash
# Update .env
GITHUB_OWNER=your_org
GITHUB_REPOSITORY=your_repo

# Run dashboard
streamlit run app/Home.py

# In dashboard:
# 1. Go to Control Overview
# 2. Select "Custom Repository"
# 3. Enter owner and repo name
# 4. Click "Run All Controls"
```

### Example 3: Export Findings for Audit

```bash
# In Findings page:
# 1. Click "Download Findings as CSV"
# 2. Use spreadsheet for audit documentation
# 3. Share with compliance team
```

---

## Understanding Test Results

### Results Interpretation

**PASS (Status = ✅)**
- No violations detected
- All PRs follow proper segregation of duties
- Control objectives are met

**FAIL (Status = ❌)**
- Violations detected
- Review violations.py page for details
- May require remediation or policy review

**CONDITIONAL**
- Violation type depends on organizational policy
- Review expected results and adjust control logic as needed

### Metrics Interpretation

**Records Tested = 7, Exceptions Found = 2**
- 7 PRs were evaluated
- 2 violations were detected
- Pass Rate = 71.4% (5 passing, 2 failing)

---

## Troubleshooting

### "GitHub token not configured"
**Solution:** Create `.env` file with valid GITHUB_TOKEN

### "404 Not Found" error
**Solution:** Verify repository owner and name are correct; check token has access

### "No findings - all controls passed!"
**Solution:** This is normal if repository has good segregation of duties; test with another repo

### Dashboard won't start
**Solution:** 
```bash
# Reinstall dependencies
conda run -n grc pip install -r requirements.txt

# Try running with debug output
streamlit run app/Home.py --logger.level=debug
```

---

## Export & Reporting

### CSV Export Options

**Findings CSV:**
- PR number, title, exception type
- Author, merger, description
- Useful for audit reports

**Evidence CSV:**
- Complete PR metadata
- Documented reviews and mergers
- Used for compliance documentation

### JSON Export

**Evidence JSON:**
- Complete evidence in machine-readable format
- PR data with documentation
- Useful for automation and integration

---

## Project Structure

```
app/
├── Home.py                    # Main dashboard (default page)
└── pages/
    ├── 01_Control_Overview.py # Test results & metrics
    ├── 02_Findings.py         # Violation explorer
    └── 03_Evidence_Explorer.py # PR data browser

src/changeguard/
├── config.py          # Environment configuration
├── github_client.py    # GitHub API connectivity
├── controls.py         # Control testing logic
└── fixtures.py         # Test fixture loading

requirements.txt       # Python dependencies
.env.example          # Configuration template
```

---

## Support & Documentation

- **GitHub:** https://github.com/nmupanguri/changeguard-test-fixtures
- **Control Details:** See `docs/` directory
- **API Reference:** GitHub REST API https://docs.github.com/en/rest

---

## Version Information

- **ChangeGuard Version:** 1.0.0
- **Control:** CHANGE-001 (Segregation of Duties)
- **Dashboard:** Streamlit
- **Last Updated:** 2026-12-06

---

**Happy auditing! 🔍**
