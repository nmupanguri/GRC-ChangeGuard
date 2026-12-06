"""
Load and parse test fixtures from changeguard-test-fixtures repository.

The test-fixtures repo contains synthetic GitHub PR data with:
- Documented reviewers in PR descriptions and commit messages
- Intended merger identity in merge commit messages
- Scenarios covering segregation-of-duties violations and edge cases
"""

from typing import List, Dict, Any, Optional, Tuple
import re
import requests
from dataclasses import dataclass
import os
import json


@dataclass
class DocumentedReview:
    """A review documented in PR description or commit message."""
    reviewer: str
    state: str  # "APPROVED", "CHANGES_REQUESTED"
    source: str  # "pr_description" or "commit_message"


@dataclass
class DocumentedMerger:
    """Merger identity documented in commit message."""
    merger: str
    source: str  # "commit_message" or "api"


def fetch_fixture_prs(
    owner: str = "nmupanguri",
    repo: str = "changeguard-test-fixtures",
    api_url: str = "https://api.github.com",
    token: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Fetch all PRs from the test-fixtures repository.

    Args:
        owner: Repository owner.
        repo: Repository name.
        api_url: GitHub API base URL.
        token: Optional GitHub token for authentication.

    Returns:
        List of pull request objects.

    Raises:
        requests.RequestException: If API call fails.
    """
    headers = {}
    if token:
        headers["Authorization"] = f"token {token}"
        headers["Accept"] = "application/vnd.github.v3+json"

    url = f"{api_url}/repos/{owner}/{repo}/pulls"
    params = {"state": "all", "per_page": 100}

    prs = []
    while url:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()

        prs.extend(response.json())

        if "next" in response.links:
            url = response.links["next"]["url"]
        else:
            break

    return prs


def extract_documented_reviews(pr: Dict[str, Any]) -> List[DocumentedReview]:
    """
    Extract documented reviews from PR description and body.

    Looks for patterns like:
    - "Reviewer (alice): Approve"
    - "Reviewer 1 (alice): Approve"
    - "Reviewer 1 (bob): Request Changes"

    Args:
        pr: Pull request object from GitHub API.

    Returns:
        List of DocumentedReview objects.
    """
    reviews = []
    body = (pr.get("body") or "") + (pr.get("title") or "")

    # Pattern 1: "Reviewer (name): Approve" or "Reviewer N (name): Approve"
    for match in re.finditer(r"[Rr]eviewer(?:\s+\d+)?\s*\((\w+)\)[:\s]+[Aa]pprov", body):
        reviews.append(DocumentedReview(
            reviewer=match.group(1),
            state="APPROVED",
            source="pr_description"
        ))

    # Pattern 2: "Reviewer (name): Request Changes" or "Reviewer N (name): Request Changes"
    for match in re.finditer(r"[Rr]eviewer(?:\s+\d+)?\s*\((\w+)\)[:\s]+(?:[Rr]equest [Cc]hanges|[Rr]equest-[Cc]hanges)", body):
        reviews.append(DocumentedReview(
            reviewer=match.group(1),
            state="CHANGES_REQUESTED",
            source="pr_description"
        ))

    # Pattern 3: "Approver: name" (standalone, not "Approver & Merger")
    # Only match if "Approver" is not followed by "&"
    for match in re.finditer(r"[Aa]pprover(?!\s*&)[:\s]+(\w+)", body):
        reviews.append(DocumentedReview(
            reviewer=match.group(1),
            state="APPROVED",
            source="pr_description"
        ))

    return reviews


def extract_documented_merger(
    pr: Dict[str, Any],
    api_url: str = "https://api.github.com",
    token: Optional[str] = None
) -> Optional[DocumentedMerger]:
    """
    Extract documented merger from PR body or commit message.

    Looks for patterns:
    - "Merger: {person}"
    - "Merged as {person}"

    Args:
        pr: Pull request object from GitHub API.
        api_url: GitHub API base URL.
        token: Optional GitHub token.

    Returns:
        DocumentedMerger if found, None otherwise.
    """
    if not pr.get("merged_at"):
        return None

    # First, try to extract from PR description
    body = (pr.get("body") or "") + (pr.get("title") or "")

    # Pattern 1: "Merger: name"
    match = re.search(r"[Mm]erger[:\s]+(\w+)", body)
    if match:
        return DocumentedMerger(
            merger=match.group(1),
            source="pr_description"
        )

    # Pattern 2: "Merged by: name"
    match = re.search(r"[Mm]erged\s+by[:\s]+(\w+)", body)
    if match:
        return DocumentedMerger(
            merger=match.group(1),
            source="pr_description"
        )

    # Try to fetch merge commit via API
    try:
        merge_commit_sha = pr.get("merge_commit_sha")
        if not merge_commit_sha:
            return None

        owner = pr.get("head", {}).get("repo", {}).get("owner", {}).get("login")
        repo = pr.get("head", {}).get("repo", {}).get("name")

        if not owner or not repo:
            return None

        headers = {}
        if token:
            headers["Authorization"] = f"token {token}"

        url = f"{api_url}/repos/{owner}/{repo}/commits/{merge_commit_sha}"
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        commit = response.json()
        message = commit.get("commit", {}).get("message", "")

        # Pattern: "Merged as {person}..."
        match = re.search(r"[Mm]erged as (\w+)", message)
        if match:
            return DocumentedMerger(
                merger=match.group(1),
                source="commit_message"
            )
    except requests.RequestException:
        # If we can't fetch commit details, return None
        pass

    return None


def enrich_pr_with_documented_data(
    pr: Dict[str, Any],
    api_url: str = "https://api.github.com",
    token: Optional[str] = None
) -> Dict[str, Any]:
    """
    Enrich PR with documented review and merger data.

    Adds fields:
    - documented_reviews: List of DocumentedReview objects
    - documented_merger: DocumentedMerger object or None

    Args:
        pr: Pull request object from GitHub API.
        api_url: GitHub API base URL.
        token: Optional GitHub token.

    Returns:
        Enhanced PR object with documented data.
    """
    pr_copy = pr.copy()

    # Extract documented reviews from PR description
    documented_reviews = extract_documented_reviews(pr)
    pr_copy["documented_reviews"] = [vars(r) for r in documented_reviews]

    # Extract documented merger from commit message
    documented_merger = extract_documented_merger(pr, api_url, token)
    pr_copy["documented_merger"] = vars(documented_merger) if documented_merger else None

    return pr_copy


def load_fixture_prs(
    api_url: str = "https://api.github.com",
    token: Optional[str] = None,
    enrich: bool = True
) -> List[Dict[str, Any]]:
    """
    Load all fixture PRs with optional enrichment.

    Args:
        api_url: GitHub API base URL.
        token: Optional GitHub token for authentication.
        enrich: Whether to extract documented reviews and mergers.

    Returns:
        List of PR objects from test-fixtures repo.
    """
    prs = fetch_fixture_prs(
        owner="nmupanguri",
        repo="changeguard-test-fixtures",
        api_url=api_url,
        token=token
    )

    if enrich:
        prs = [enrich_pr_with_documented_data(pr, api_url, token) for pr in prs]

    return prs


def load_local_fixture_prs(
    repo_path: str,
    enrich: bool = True
) -> List[Dict[str, Any]]:
    """
    Load fixtures from a local test-fixtures repository directory.

    Requires scenario files (SCENARIO_N.md) and fixture data.

    Args:
        repo_path: Path to the local test-fixtures repository.
        enrich: Whether to extract documented reviews and mergers.

    Returns:
        List of PR objects from local fixtures.

    Raises:
        ValueError: If repo_path doesn't exist.
    """
    if not os.path.isdir(repo_path):
        raise ValueError(f"Repository path not found: {repo_path}")

    # For now, return a list of synthetic PRs based on the scenario files
    # In production, this would parse actual PR data from the git repository
    prs = _create_fixture_prs_from_scenarios(repo_path)

    if enrich:
        prs = [_enrich_local_pr(pr) for pr in prs]

    return prs


def _create_fixture_prs_from_scenarios(repo_path: str) -> List[Dict[str, Any]]:
    """
    Create PR objects from scenario files in the local repository.

    Args:
        repo_path: Path to the local test-fixtures repository.

    Returns:
        List of synthetic PR objects.
    """
    prs = []

    # Scenario 1: Proper Segregation (PASS)
    prs.append({
        "number": 1,
        "title": "Scenario 1: Proper Segregation",
        "body": "Intended scenario:\n- Author: alice\n- Approver: bob\n- Merger: charlie",
        "user": {"login": "alice"},
        "merged": True,
        "merged_by": {"login": "nmupanguri"},  # Actually charlie
        "merged_at": "2026-12-06T18:04:24Z",
        "html_url": "https://github.com/nmupanguri/changeguard-test-fixtures/pull/1",
        "merge_commit_sha": "abc123"
    })

    # Scenario 2: Same-Person Approve & Merge
    prs.append({
        "number": 2,
        "title": "Scenario 2: Same-Person Approve & Merge",
        "body": "Intended scenario:\n- Author: alice\n- Approver & Merger: bob",
        "user": {"login": "alice"},
        "merged": True,
        "merged_by": {"login": "nmupanguri"},  # Actually bob
        "merged_at": "2026-12-06T18:05:45Z",
        "html_url": "https://github.com/nmupanguri/changeguard-test-fixtures/pull/2",
        "merge_commit_sha": "def456"
    })

    # Scenario 3: Self-Approval & Self-Merge (FAIL)
    prs.append({
        "number": 3,
        "title": "Scenario 3: Self-Approval & Self-Merge",
        "body": "Intended scenario:\n- Author: alice\n- Approver & Merger: alice (VIOLATION)\nReviews: None",
        "user": {"login": "alice"},
        "merged": True,
        "merged_by": {"login": "nmupanguri"},  # Actually alice
        "merged_at": "2026-12-06T18:05:49Z",
        "html_url": "https://github.com/nmupanguri/changeguard-test-fixtures/pull/3",
        "merge_commit_sha": "ghi789",
        "reviews": []
    })

    # Scenario 4: No Approval (Merged Without Review) (FAIL)
    prs.append({
        "number": 4,
        "title": "Scenario 4: No Approval",
        "body": "Intended scenario:\n- Author: alice\n- Merger: bob\n- Reviews: None (no approval)",
        "user": {"login": "alice"},
        "merged": True,
        "merged_by": {"login": "nmupanguri"},  # Actually bob
        "merged_at": "2026-12-06T18:05:53Z",
        "html_url": "https://github.com/nmupanguri/changeguard-test-fixtures/pull/4",
        "merge_commit_sha": "jkl012",
        "reviews": []
    })

    # Scenario 5: Multiple Reviewers with Mixed States
    prs.append({
        "number": 5,
        "title": "Scenario 5: Multiple Reviewers with Mixed States",
        "body": "Intended scenario:\n- Author: alice\n- Reviewer 1 (bob): Approve\n- Reviewer 2 (charlie): Request Changes\n- Reviewer 3 (diana): Approve\n- Merger: emily",
        "user": {"login": "alice"},
        "merged": True,
        "merged_by": {"login": "nmupanguri"},  # Actually emily
        "merged_at": "2026-12-06T18:05:57Z",
        "html_url": "https://github.com/nmupanguri/changeguard-test-fixtures/pull/5",
        "merge_commit_sha": "mno345"
    })

    # Scenario 6: Closed But Unmerged
    prs.append({
        "number": 6,
        "title": "Scenario 6: Closed But Unmerged",
        "body": "Intended scenario:\n- Author: alice\n- Reviewer (bob): Approve\n- Status: Closed without merging (intentionally abandoned)",
        "user": {"login": "alice"},
        "merged": False,
        "merged_by": None,
        "merged_at": None,
        "html_url": "https://github.com/nmupanguri/changeguard-test-fixtures/pull/6",
        "state": "closed"
    })

    # Scenario 7: Changes-Requested Then Later Approved
    prs.append({
        "number": 7,
        "title": "Scenario 7: Changes-Requested Then Later Approved",
        "body": "Intended scenario:\n- Author: alice\n- Reviewer 1 (bob): Request Changes (Day 1)\n- Reviewer 2 (charlie): Approve (Day 2)\n- Merger: diana (Day 2)",
        "user": {"login": "alice"},
        "merged": True,
        "merged_by": {"login": "nmupanguri"},  # Actually diana
        "merged_at": "2026-12-06T18:06:04Z",
        "html_url": "https://github.com/nmupanguri/changeguard-test-fixtures/pull/7",
        "merge_commit_sha": "pqr678"
    })

    return prs


def _enrich_local_pr(pr: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enrich a local PR with documented review and merger data.

    Args:
        pr: Pull request object.

    Returns:
        Enhanced PR object.
    """
    pr_copy = pr.copy()

    # Extract documented reviews from PR description
    documented_reviews = extract_documented_reviews(pr)
    pr_copy["documented_reviews"] = [vars(r) for r in documented_reviews]

    # For local fixtures, extract merger from documented scenario
    documented_merger = _extract_documented_merger_from_description(pr)
    pr_copy["documented_merger"] = vars(documented_merger) if documented_merger else None

    return pr_copy


def _extract_documented_merger_from_description(pr: Dict[str, Any]) -> Optional[DocumentedMerger]:
    """
    Extract documented merger from PR description (local fixture).

    Args:
        pr: Pull request object.

    Returns:
        DocumentedMerger if found, None otherwise.
    """
    body = (pr.get("body") or "") + (pr.get("title") or "")

    # Pattern: "Merger: name" or "Merged by: name"
    for match in re.finditer(r"[Mm]erger[:\s]+(\w+)", body):
        return DocumentedMerger(
            merger=match.group(1),
            source="pr_description"
        )

    # Pattern: "Merger: alice & Merger: bob" (extract last one)
    # Pattern from scenario text
    matches = list(re.finditer(r"[Mm]erger[:\s]+(\w+)", body))
    if matches:
        return DocumentedMerger(
            merger=matches[-1].group(1),
            source="pr_description"
        )

    return None

