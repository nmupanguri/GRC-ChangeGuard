"""
Tests for CHANGE-001 control.
"""

import pytest
from changeguard.controls import CHANGE_001, Finding
from tests.fixtures.github_responses import MOCK_PRS, MOCK_REVIEWS


class TestCHANGE001:
    """Test CHANGE-001 control logic."""

    def test_control_attributes(self):
        """Test that control has required attributes."""
        assert CHANGE_001.control_id == "CHANGE-001"
        assert CHANGE_001.control_name == "Segregation of Duties in Pull Request Reviews"

    def test_test_with_mock_data(self):
        """Test control execution with mock data."""
        result = CHANGE_001.test_with_data(MOCK_PRS, MOCK_REVIEWS)

        assert result["control_id"] == "CHANGE-001"
        assert result["records_tested"] == 4  # 4 PRs
        assert result["exceptions_found"] == 2  # PRs 2 and 3
        assert result["status"] == "fail"
        assert "execution_timestamp" in result

    def test_findings_structure(self):
        """Test that findings have required fields."""
        result = CHANGE_001.test_with_data(MOCK_PRS, MOCK_REVIEWS)

        findings = result["findings"]
        assert len(findings) == 2

        for finding in findings:
            assert "pr_number" in finding
            assert "pr_title" in finding
            assert "pr_url" in finding
            assert "pr_author" in finding
            assert "merged_by" in finding
            assert "merged_at" in finding
            assert "exception_type" in finding
            assert "exception_description" in finding
            assert "detected_at" in finding

    def test_exception_same_reviewer_and_merger(self):
        """Test detection of same person approving and merging."""
        result = CHANGE_001.test_with_data(MOCK_PRS, MOCK_REVIEWS)
        findings = result["findings"]

        # PR #2 should be flagged
        pr2_findings = [f for f in findings if f["pr_number"] == 2]
        assert len(pr2_findings) == 1

        finding = pr2_findings[0]
        assert finding["exception_type"] == "same_reviewer_and_merger"
        assert "charlie" in finding["exception_description"]

    def test_exception_author_approved_own_pr(self):
        """Test detection of author approving their own PR."""
        result = CHANGE_001.test_with_data(MOCK_PRS, MOCK_REVIEWS)
        findings = result["findings"]

        # PR #3 should be flagged
        pr3_findings = [f for f in findings if f["pr_number"] == 3]
        assert len(pr3_findings) == 1

        finding = pr3_findings[0]
        assert finding["exception_type"] == "author_approved_own_pr"
        assert "alice" in finding["exception_description"]

    def test_unmerged_prs_ignored(self):
        """Test that unmerged PRs are not evaluated."""
        result = CHANGE_001.test_with_data(MOCK_PRS, MOCK_REVIEWS)

        # PR #4 is not merged, should not appear in findings
        pr4_findings = [f for f in result["findings"] if f["pr_number"] == 4]
        assert len(pr4_findings) == 0

    def test_normal_case_no_exceptions(self):
        """Test that normal PRs (different approver/merger) pass."""
        result = CHANGE_001.test_with_data(MOCK_PRS, MOCK_REVIEWS)

        # PR #1 is normal, should not appear in findings
        pr1_findings = [f for f in result["findings"] if f["pr_number"] == 1]
        assert len(pr1_findings) == 0

    def test_empty_prs(self):
        """Test control with no PRs."""
        result = CHANGE_001.test_with_data([], {})

        assert result["records_tested"] == 0
        assert result["exceptions_found"] == 0
        assert result["status"] == "pass"

    def test_pr_with_no_merger(self):
        """Test PR that is marked merged but has no merger info."""
        prs = [{
            "number": 10,
            "title": "Test PR",
            "html_url": "https://example.com/pr/10",
            "user": {"login": "author"},
            "merged": True,
            "merged_at": "2024-01-20T00:00:00Z",
            "merged_by": None,
        }]
        reviews = {10: [{"state": "APPROVED", "user": {"login": "reviewer"}}]}

        result = CHANGE_001.test_with_data(prs, reviews)

        assert result["exceptions_found"] == 0
        assert result["status"] == "pass"

    def test_multiple_approvers(self):
        """Test PR with multiple approvers."""
        prs = [{
            "number": 20,
            "title": "Multi-approval PR",
            "html_url": "https://example.com/pr/20",
            "user": {"login": "alice"},
            "merged": True,
            "merged_at": "2024-01-21T00:00:00Z",
            "merged_by": {"login": "charlie"},
        }]
        reviews = {
            20: [
                {"state": "APPROVED", "user": {"login": "bob"}},
                {"state": "APPROVED", "user": {"login": "dave"}},
            ]
        }

        result = CHANGE_001.test_with_data(prs, reviews)

        # No exceptions - charlie is not in the approver list
        assert result["exceptions_found"] == 0
        assert result["status"] == "pass"

    def test_multiple_approvers_one_matches_merger(self):
        """Test PR with multiple approvers where one is the merger."""
        prs = [{
            "number": 21,
            "title": "Multi-approval with collision",
            "html_url": "https://example.com/pr/21",
            "user": {"login": "alice"},
            "merged": True,
            "merged_at": "2024-01-21T00:00:00Z",
            "merged_by": {"login": "charlie"},
        }]
        reviews = {
            21: [
                {"state": "APPROVED", "user": {"login": "bob"}},
                {"state": "APPROVED", "user": {"login": "charlie"}},  # Matches merger
            ]
        }

        result = CHANGE_001.test_with_data(prs, reviews)

        assert result["exceptions_found"] == 1
        assert result["status"] == "fail"
        assert result["findings"][0]["exception_type"] == "same_reviewer_and_merger"

    def test_dismissed_reviews_ignored(self):
        """Test that dismissed reviews are ignored."""
        prs = [{
            "number": 30,
            "title": "PR with dismissed review",
            "html_url": "https://example.com/pr/30",
            "user": {"login": "alice"},
            "merged": True,
            "merged_at": "2024-01-22T00:00:00Z",
            "merged_by": {"login": "charlie"},
        }]
        reviews = {
            30: [
                {"state": "DISMISSED", "user": {"login": "charlie"}},
                {"state": "APPROVED", "user": {"login": "bob"}},
            ]
        }

        result = CHANGE_001.test_with_data(prs, reviews)

        # Dismissed review should not count as approval
        assert result["exceptions_found"] == 0
        assert result["status"] == "pass"
