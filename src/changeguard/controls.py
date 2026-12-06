"""
Control testing logic.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime, UTC
from .config import Config
from .github_client import GitHubClient
from . import fixtures


@dataclass
class Finding:
    """A potential control exception."""
    pr_number: int
    pr_title: str
    pr_url: str
    pr_author: str
    merged_by: Optional[str]
    merged_at: Optional[str]
    exception_type: str  # e.g., "same_reviewer_and_merger", "author_approved_own_pr"
    exception_description: str
    detected_at: str = None

    def __post_init__(self):
        if self.detected_at is None:
            self.detected_at = datetime.now(UTC).isoformat()


class CHANGE_001:
    """
    Control CHANGE-001: Segregation of Duties in Pull Request Approval and Merge.

    Objective: Identify pull requests where the approving reviewer and the
    account that merged the change are the same, or where a pull request
    author approved their own change.
    """

    control_id = "CHANGE-001"
    control_name = "Segregation of Duties in Pull Request Reviews"

    @classmethod
    def test(
        cls,
        config: Config,
        owner: Optional[str] = None,
        repo: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute CHANGE-001 control test using live GitHub API.

        Args:
            config: Configuration with GitHub credentials.
            owner: Repository owner (optional, uses config default).
            repo: Repository name (optional, uses config default).

        Returns:
            Dictionary with test results and findings.
        """
        if not config.github_token or not config.github_owner or not config.github_repository:
            raise ValueError(
                "GITHUB_TOKEN, GITHUB_OWNER, and GITHUB_REPOSITORY must be configured in .env"
            )

        client = GitHubClient(config)
        return cls.test_with_client(client, owner, repo)

    @classmethod
    def test_with_client(
        cls,
        client: GitHubClient,
        owner: Optional[str] = None,
        repo: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute test using a provided client (testable variant).

        Args:
            client: GitHubClient instance.
            owner: Repository owner.
            repo: Repository name.

        Returns:
            Dictionary with test results.
        """
        try:
            prs = client.get_pull_requests(owner, repo, state="closed")
        except Exception as e:
            return {
                "control_id": cls.control_id,
                "status": "error",
                "error": str(e),
                "findings": [],
                "records_tested": 0,
                "exceptions_found": 0
            }

        findings = cls._evaluate_prs(client, prs, owner, repo)

        return {
            "control_id": cls.control_id,
            "status": "pass" if not findings else "fail",
            "findings": [vars(f) for f in findings],
            "records_tested": len(prs),
            "exceptions_found": len(findings),
            "execution_timestamp": datetime.now(UTC).isoformat()
        }

    @classmethod
    def test_with_data(
        cls,
        prs: List[Dict[str, Any]],
        reviews_by_pr: Optional[Dict[int, List[Dict[str, Any]]]] = None
    ) -> Dict[str, Any]:
        """
        Execute test with provided PR and review data (for testing/mocking).

        Args:
            prs: List of pull request objects.
            reviews_by_pr: Optional dict mapping PR number to reviews.

        Returns:
            Dictionary with test results.
        """
        findings = cls._evaluate_prs_offline(prs, reviews_by_pr or {})

        return {
            "control_id": cls.control_id,
            "status": "pass" if not findings else "fail",
            "findings": [vars(f) for f in findings],
            "records_tested": len(prs),
            "exceptions_found": len(findings),
            "execution_timestamp": datetime.now(UTC).isoformat()
        }

    @classmethod
    def _evaluate_prs(
        cls,
        client: GitHubClient,
        prs: List[Dict[str, Any]],
        owner: Optional[str],
        repo: Optional[str]
    ) -> List[Finding]:
        """
        Evaluate PRs for control exceptions using live API.

        Args:
            client: GitHub client.
            prs: List of pull requests.
            owner: Repository owner.
            repo: Repository name.

        Returns:
            List of findings.
        """
        findings = []

        for pr in prs:
            # Only check merged PRs (they have a merge_commit_sha)
            if not pr.get("merged"):
                continue

            pr_number = pr.get("number")
            merged_by = pr.get("merged_by", {}).get("login") if pr.get("merged_by") else None
            pr_author = pr.get("user", {}).get("login")

            # Retrieve reviews for this PR
            try:
                reviews = client.get_pull_request_reviews(owner, repo, pr_number)
            except Exception:
                # If we can't get reviews, we can't complete the test for this PR
                continue

            # Find approvals
            pr_findings = cls._check_pr_exceptions(pr, reviews, merged_by)
            findings.extend(pr_findings)

        return findings

    @classmethod
    def _evaluate_prs_offline(
        cls,
        prs: List[Dict[str, Any]],
        reviews_by_pr: Dict[int, List[Dict[str, Any]]]
    ) -> List[Finding]:
        """
        Evaluate PRs for control exceptions using provided data.

        Args:
            prs: List of pull requests.
            reviews_by_pr: Dict mapping PR number to reviews.

        Returns:
            List of findings.
        """
        findings = []

        for pr in prs:
            # Only check merged PRs
            if not pr.get("merged"):
                continue

            pr_number = pr.get("number")
            merged_by = pr.get("merged_by", {}).get("login") if pr.get("merged_by") else None

            reviews = reviews_by_pr.get(pr_number, [])
            pr_findings = cls._check_pr_exceptions(pr, reviews, merged_by)
            findings.extend(pr_findings)

        return findings

    @classmethod
    def test_with_fixture_data(
        cls,
        api_url: str = "https://api.github.com",
        token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute CHANGE-001 control test against test-fixtures repository.

        Uses documented reviews from PR descriptions and commit messages
        when GitHub API reviews are unavailable.

        Args:
            api_url: GitHub API base URL.
            token: Optional GitHub token for authentication.

        Returns:
            Dictionary with test results and findings.
        """
        try:
            prs = fixtures.load_fixture_prs(api_url=api_url, token=token, enrich=True)
        except Exception as e:
            return {
                "control_id": cls.control_id,
                "status": "error",
                "error": str(e),
                "findings": [],
                "records_tested": 0,
                "exceptions_found": 0
            }

        findings = cls._evaluate_fixture_prs(prs)

        return {
            "control_id": cls.control_id,
            "status": "pass" if not findings else "fail",
            "findings": [vars(f) for f in findings],
            "records_tested": len(prs),
            "exceptions_found": len(findings),
            "execution_timestamp": datetime.now(UTC).isoformat()
        }

    @classmethod
    def _evaluate_fixture_prs(cls, prs: List[Dict[str, Any]]) -> List[Finding]:
        """
        Evaluate fixture PRs for control exceptions.

        Uses documented reviews and mergers when available, falls back to API data.

        Args:
            prs: List of enriched pull request objects.

        Returns:
            List of findings.
        """
        findings = []

        for pr in prs:
            # Only check merged PRs (use merged_at from API or merged field)
            is_merged = pr.get("merged") or pr.get("merged_at") is not None
            if not is_merged:
                continue

            pr_number = pr.get("number")
            pr_title = pr.get("title", "")
            pr_url = pr.get("html_url", "")
            pr_author = pr.get("user", {}).get("login", "unknown")
            merged_at = pr.get("merged_at")

            # Determine merged_by: use documented merger if available, else API
            documented_merger = pr.get("documented_merger")
            if documented_merger:
                merged_by = documented_merger.get("merger")
            else:
                merged_by = pr.get("merged_by", {}).get("login") if pr.get("merged_by") else None

            # Determine reviews: use documented if API reviews are empty
            api_reviews = pr.get("reviews", [])
            documented_reviews = pr.get("documented_reviews", [])

            if not api_reviews and documented_reviews:
                # Use documented reviews
                reviews = [
                    {
                        "user": {"login": rev.get("reviewer")},
                        "state": rev.get("state"),
                        "source": "documented"
                    }
                    for rev in documented_reviews
                ]
            else:
                # Use API reviews (or empty if neither available)
                reviews = api_reviews

            # Check for exceptions
            pr_findings = cls._check_pr_exceptions(pr, reviews, merged_by)
            findings.extend(pr_findings)

        return findings

    @classmethod
    def _check_pr_exceptions(
        cls,
        pr: Dict[str, Any],
        reviews: List[Dict[str, Any]],
        merged_by: Optional[str]
    ) -> List[Finding]:
        """
        Check a single PR for control exceptions.

        Args:
            pr: Pull request object.
            reviews: List of reviews for the PR.
            merged_by: Account that merged the PR.

        Returns:
            List of findings for this PR.
        """
        findings = []
        pr_number = pr.get("number")
        pr_title = pr.get("title", "")
        pr_url = pr.get("html_url", "")
        pr_author = pr.get("user", {}).get("login", "unknown")
        merged_at = pr.get("merged_at")

        # Find approved reviews (state = "APPROVED")
        approvers = {
            review.get("user", {}).get("login")
            for review in reviews
            if review.get("state") == "APPROVED"
        }

        # Exception 1: No approvals found
        if merged_by and not approvers:
            findings.append(Finding(
                pr_number=pr_number,
                pr_title=pr_title,
                pr_url=pr_url,
                pr_author=pr_author,
                merged_by=merged_by,
                merged_at=merged_at,
                exception_type="no_approval",
                exception_description="Merged without any approval"
            ))

        # Exception 2: Same account approved and merged
        if merged_by and merged_by in approvers:
            findings.append(Finding(
                pr_number=pr_number,
                pr_title=pr_title,
                pr_url=pr_url,
                pr_author=pr_author,
                merged_by=merged_by,
                merged_at=merged_at,
                exception_type="same_reviewer_and_merger",
                exception_description=f"Account '{merged_by}' both approved and merged this PR"
            ))

        # Exception 3: PR author approved their own change
        if pr_author in approvers:
            findings.append(Finding(
                pr_number=pr_number,
                pr_title=pr_title,
                pr_url=pr_url,
                pr_author=pr_author,
                merged_by=merged_by,
                merged_at=merged_at,
                exception_type="author_approved_own_pr",
                exception_description=f"Author '{pr_author}' approved their own pull request"
            ))

        return findings
