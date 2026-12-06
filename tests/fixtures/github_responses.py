"""
Mock GitHub API responses for testing without live API calls.
"""


# PR #1: Normal case - different approver and merger
PR_1 = {
    "number": 1,
    "title": "Add feature X",
    "html_url": "https://github.com/example/repo/pull/1",
    "user": {"login": "alice"},
    "merged": True,
    "merged_at": "2024-01-15T10:30:00Z",
    "merged_by": {"login": "charlie"},
    "merge_commit_sha": "abc123"
}

REVIEWS_1 = [
    {"state": "APPROVED", "user": {"login": "bob"}},
]

# PR #2: Exception - same person approved and merged
PR_2 = {
    "number": 2,
    "title": "Fix bug Y",
    "html_url": "https://github.com/example/repo/pull/2",
    "user": {"login": "alice"},
    "merged": True,
    "merged_at": "2024-01-16T14:00:00Z",
    "merged_by": {"login": "charlie"},
    "merge_commit_sha": "def456"
}

REVIEWS_2 = [
    {"state": "APPROVED", "user": {"login": "charlie"}},  # Same as merger
]

# PR #3: Exception - author approved their own change
PR_3 = {
    "number": 3,
    "title": "Update documentation",
    "html_url": "https://github.com/example/repo/pull/3",
    "user": {"login": "alice"},
    "merged": True,
    "merged_at": "2024-01-17T11:20:00Z",
    "merged_by": {"login": "charlie"},
    "merge_commit_sha": "ghi789"
}

REVIEWS_3 = [
    {"state": "APPROVED", "user": {"login": "alice"}},  # Author
]

# PR #4: Not merged - should be ignored
PR_4 = {
    "number": 4,
    "title": "Work in progress",
    "html_url": "https://github.com/example/repo/pull/4",
    "user": {"login": "dave"},
    "merged": False,
    "merged_at": None,
    "merged_by": None,
    "merge_commit_sha": None
}

REVIEWS_4 = []


# Complete test dataset
MOCK_PRS = [PR_1, PR_2, PR_3, PR_4]

MOCK_REVIEWS = {
    1: REVIEWS_1,
    2: REVIEWS_2,
    3: REVIEWS_3,
    4: REVIEWS_4,
}


def get_test_dataset():
    """Return mock PR and review data for testing."""
    return MOCK_PRS, MOCK_REVIEWS
