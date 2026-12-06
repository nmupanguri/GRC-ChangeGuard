# ChangeGuard Dashboard - Screenshots & Walkthrough

This document showcases the ChangeGuard dashboard for GitHub visitors who cannot run the application locally.

**Note:** To run the dashboard yourself, see [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md)

---

## Dashboard Overview

ChangeGuard provides an interactive Streamlit dashboard for testing GitHub change-management controls. The dashboard displays real-time test results, violations, and evidence for segregation-of-duties auditing.

**Key Pages:**
1. 🏠 **Home** - Quick test interface and results summary
2. 📊 **Control Overview** - Full test execution and metrics
3. 🔴 **Findings** - Violation explorer with filtering
4. 🔍 **Evidence Explorer** - PR data and review evidence

---

## 🏠 Page 1: Home Dashboard

![Home Page](screenshots/home.png)

### What You See:

**Left Column - Test Interface:**
- Repository owner and name input
- Quick "Run Tests" button
- Results summary with key metrics
- Findings preview with violation details

**Right Column - Documentation:**
- Quick links to other pages
- CHANGE-001 control explanation
- Overview of what the control tests

### Key Features:

✅ **Quick Test Interface** - Run tests directly from home page  
✅ **Results Summary** - See status, records tested, exceptions, pass rate  
✅ **Findings Preview** - View violations without leaving home  
✅ **Easy Navigation** - Quick links to detailed pages  

### Test Example:

The dashboard shows results from testing the fixtures repository:
- **Status:** ❌ FAIL (violations detected)
- **Records Tested:** 7 PRs
- **Exceptions Found:** 2 violations
- **Pass Rate:** 71.4%

---

## 📊 Page 2: Control Overview

![Control Overview Page](screenshots/control_overview.png)

### What You See:

**Top Section - Test Controls:**
- Target repository selector
- Repository owner and name input
- "Run All Controls" button for full test execution

**Metrics Section:**
- Status indicator (✅ PASS or ❌ FAIL)
- Records Tested count
- Exceptions Found count
- Pass Rate percentage

**Control Details Section:**
- CHANGE-001 control objective
- Violation types detected in this run
- Test coverage information

**Findings Table:**
- PR number and title
- Exception type
- Author name
- Merger name
- Sortable and filterable columns

### Key Metrics Explained:

| Metric | Meaning |
|--------|---------|
| **Status** | Overall pass/fail of all controls |
| **Records Tested** | Number of PRs evaluated (7) |
| **Exceptions Found** | Number of violations detected (2) |
| **Pass Rate** | Percentage without violations (71.4%) |

### Violation Types:

- **`no_approval`** - PR merged without any review or approval
- **`same_reviewer_and_merger`** - Same person approved and merged
- **`author_approved_own_pr`** - Author approved their own change

---

## 🔴 Page 3: Findings

![Findings Page](screenshots/findings.png)

### What You See:

**Summary Metrics:**
- Total findings count
- Number of exception types
- Records tested total

**Filter Section:**
- Multi-select filter by exception type
- Multi-select filter by author
- Dynamically updates finding count

**Findings List:**
- Expandable finding cards
- Each shows: PR number, title, exception type, author, merger
- Link to view PR on GitHub

**Detailed Violation Explanations:**
When you expand a finding, you see:
- **Type:** The specific violation (e.g., `no_approval`)
- **Description:** What the violation means
- **Why It Matters:** Control principle explanation
- **GitHub Link:** Direct link to view the PR

### Export Options:

📥 **Download Findings as CSV**
- Excel-compatible format
- Includes all violation details
- Useful for audit reports and compliance documentation

---

## 🔍 Page 4: Evidence Explorer

![Evidence Explorer Page](screenshots/evidence_explorer.png)

### What You See:

**Summary Statistics:**
- Number of merged PRs
- Number of closed/unmerged PRs
- Total documented reviews
- Total documented mergers

**Display Options:**
- Toggle between Table and Details view
- Choose sort order (PR Number, Title, State)

**Table View:**
Shows all PRs with columns:
- PR # - Pull request number
- Title - PR title (truncated)
- Author - GitHub account that created PR
- Status - Merged 🔗 or Closed ❌
- Reviews - Count of documented reviews
- Merger - Account that merged the PR

**Details View:**
Expandable cards for each PR showing:
- **PR Information:** Number, title, state, author, URL
- **Merge Information:** Merged timestamp, commit hash, merger
- **Review Evidence:** Documented reviews with approval status
- **PR Body:** Preview of the PR description

### Evidence Sources:

Evidence comes from multiple sources:
- **API Data** - Live PR data from GitHub
- **PR Description** - Documented reviews in PR body
- **Commit Message** - Documented merger in merge commit

### Export Options:

📥 **Download Evidence as CSV**
- PR metadata, reviews, merge info
- Useful for audit trail and compliance

📥 **Download Evidence as JSON**
- Machine-readable format
- Complete evidence data
- Useful for automation and integration

---

## 📈 Test Results Summary

### Fixture Repository Test

**Repository:** `nmupanguri/changeguard-test-fixtures`

**Test Execution:**
- **Total Scenarios:** 7
- **Violations Detected:** 2
- **Pass Rate:** 71.4% (5 passing, 2 failing)

### Detailed Results:

| # | Scenario | PR | Status | Finding |
|---|----------|----|----|---|
| 1 | Proper Segregation | #1 | ✅ PASS | 3 different people: author → approver → merger |
| 2 | Same Approve & Merge | #2 | ✅ PASS | Same person approves & merges (but ≠ author) |
| 3 | Self-Approval | #3 | ❌ **FAIL** | 🔴 Author approved & merged own PR |
| 4 | No Approval | #4 | ❌ **FAIL** | 🔴 Merged without any review |
| 5 | Mixed Reviews | #5 | ⏳ CONDITIONAL | Multiple reviewers; needs policy interpretation |
| 6 | Closed Unmerged | #6 | ✅ PASS | Correctly excluded (not merged) |
| 7 | Review Progression | #7 | ⏳ CONDITIONAL | Review history; needs validation logic |

### Violations Found:

**🔴 PR #4 - Scenario 4: No Approval**
- **Type:** `no_approval`
- **Issue:** Merged without any review
- **Description:** PR merged without any approval reviews
- **Why It Matters:** All changes should require independent approval before merging

**🔴 PR #3 - Scenario 3: Self-Approval**
- **Type:** `no_approval` (no independent approvals)
- **Issue:** Author approved their own change
- **Description:** Author created and approved the PR (no independent review)
- **Why It Matters:** Segregation of duties requires independent approval

---

## 🎯 Key Insights

### What CHANGE-001 Control Tests

**Segregation of Duties Principle:**
> "No single person should be able to author, approve, AND merge a change"

The control verifies:
- ✅ Approver ≠ Merger
- ✅ Author ≠ Approver
- ✅ Every merge requires at least one approval
- ✅ Non-merged PRs are excluded from scope

### Test Results Interpretation

**PASS (Status = ✅)**
- All PRs follow proper segregation of duties
- Control objectives met
- No remediation needed

**FAIL (Status = ❌)**
- Violations detected (see Findings page)
- May require policy review or remediation
- Document and track violations

**CONDITIONAL (⏳)**
- Violation type depends on organizational policy
- Review and adjust control logic as needed

---

## 🚀 How to Run the Dashboard

### Quick Start

```bash
cd /home/kelvin/Documents/GRC-ChangeGuard
conda activate grc
streamlit run app/Home.py
```

### Access

```
http://localhost:8501
```

### Test the Default Repository

1. Navigate to **Control Overview**
2. Click **Run All Controls**
3. View results showing 2 violations
4. Explore violations in **Findings**
5. Download evidence from **Evidence Explorer**

---

## 📚 Additional Resources

- **[README.md](README.md)** - Project overview and setup
- **[DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md)** - Complete user guide
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Technical summary

---

## 💡 Use Cases

### For Auditors:
- Monitor GitHub change-management compliance
- Identify segregation-of-duties violations
- Generate audit reports with CSV export
- Track violations over time

### For DevOps Teams:
- Enforce change control policies
- Validate pull request workflows
- Identify at-risk repositories
- Track compliance trends

### For Security Teams:
- Audit code review processes
- Validate approval workflows
- Detect unauthorized changes
- Demonstrate SOX/compliance readiness

---

## 🔐 Security Notes

- **Credentials:** GitHub token stored in `.env` (excluded from git)
- **Permissions:** Read-only access to repositories
- **Data:** No sensitive data stored locally
- **Privacy:** Only processes public PR metadata

---

## 📞 Questions?

Refer to [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md) for:
- Troubleshooting
- Configuration
- Advanced usage
- Export options

---

**Version:** 1.0.0  
**Control:** CHANGE-001  
**Status:** ✅ Production Ready  
**Last Updated:** 2026-12-06

🔍 **Happy auditing!**
