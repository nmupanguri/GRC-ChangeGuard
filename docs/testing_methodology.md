"""
Control Testing Methodology
"""

## CHANGE-001: Segregation of Duties in Pull Request Approval and Merge

### Control Objective

Ensure that GitHub pull requests are approved by one account and merged by a different account, preventing a single user from approving and implementing their own changes without review by another party.

### Control Description

This control evaluates merged pull requests to identify potential segregation-of-duties exceptions:

1. **Same person approved and merged:** The approving reviewer account is the same as the account that performed the merge.
2. **Author approved own change:** The pull request author performed an approval review before merge.

### Test Procedure

1. Retrieve all merged pull requests from the target repository
2. For each merged PR:
   - Identify the merge account (from `merged_by` field)
   - Retrieve all reviews for the PR
   - Extract all accounts with APPROVED review state
   - Identify the PR author
3. Compare:
   - If merged_by is in the approval set → Flag as exception
   - If PR author is in the approval set → Flag as exception
4. Record findings with supporting evidence (PR number, URL, timestamp)

### Expected Result

Zero exceptions. All merged pull requests should have approval from an account other than the merger and other than the author.

### Evidence Sources

- **GitHub REST API endpoints:**
  - `GET /repos/{owner}/{repo}/pulls` — Pull request data
  - `GET /repos/{owner}/{repo}/pulls/{pull_number}/reviews` — Review data
- **PR fields used:**
  - `number`, `title`, `html_url`, `user.login` (author), `merged`, `merged_by.login`, `merged_at`
- **Review fields used:**
  - `state` (APPROVED only), `user.login`

### Limitations and Assumptions

1. **Historical accuracy:** Current review metadata reflects the current state of the PR, not necessarily the state at the time of merge. Dismissed reviews are ignored; they should not count as effective approvals.

2. **Multiple approvals:** If multiple accounts approve a PR, only one needs to be different from the merger. If any approver is the same as the merger, the exception is flagged.

3. **Author bypass detection:** If the author approves their own PR (via review), it is flagged as an exception. This assumes that reviewing your own code before merge is undesirable for segregation-of-duties purposes.

4. **Merged PRs only:** Unmerged, open PRs are excluded from testing. They do not count toward the population tested.

5. **API limitations:** 
   - Rate limiting may apply to live GitHub API access
   - Very large repositories may require pagination and multiple API calls
   - If review data cannot be retrieved for a PR, that PR is skipped

6. **Synthetic test data:** Mock data is used for automated testing and demonstration.

### Test Cases

#### Case 1: Normal segregation (Pass)
- PR author: alice
- Approver: bob
- Merger: charlie
- Result: No exception

#### Case 2: Same person approved and merged (Exception)
- PR author: alice
- Approver: charlie
- Merger: charlie
- Result: Exception — "same_reviewer_and_merger"

#### Case 3: Author approved own change (Exception)
- PR author: alice
- Approver: alice
- Merger: bob
- Result: Exception — "author_approved_own_pr"

#### Case 4: Unmerged PR (Excluded)
- Status: not merged
- Result: PR is excluded from testing population

#### Case 5: Multiple approvers, one matches merger (Exception)
- PR author: alice
- Approvers: bob, charlie
- Merger: charlie
- Result: Exception — "same_reviewer_and_merger"

#### Case 6: Dismissed review ignored (Pass)
- PR author: alice
- Review 1: DISMISSED by charlie
- Review 2: APPROVED by bob
- Merger: charlie
- Result: No exception (dismissed review not counted)

### Finding Classification

Each exception finding includes:
- **PR identifiers:** PR number, title, URL
- **Parties involved:** Author, merger, reviewers
- **Exception type:** Specific violation detected
- **Description:** Human-readable explanation
- **Timestamp:** When exception was detected

### Metrics

- **Records tested:** Number of merged PRs evaluated
- **Exceptions found:** Number of PRs flagged
- **Exception rate:** Exceptions / Records tested × 100 %
- **Control status:** Pass if 0 exceptions, Fail otherwise

### Reproducibility

Test results can be independently verified by:
1. Querying the same GitHub repository APIs
2. Using the same PR/review filter criteria (merged, review state = APPROVED)
3. Applying identical comparison logic
4. Reviewing the evidence (PR identifiers, URLs, timestamps)

The test is designed to produce identical results when run twice on the same repository data.
