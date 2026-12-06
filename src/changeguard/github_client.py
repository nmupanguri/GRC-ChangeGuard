"""
GitHub REST API client.
"""

from typing import Optional, List, Dict, Any
import requests
from .config import Config


class GitHubClient:
    """Client for GitHub REST API."""

    def __init__(self, config: Config):
        """
        Initialize GitHub client.

        Args:
            config: Configuration object with GitHub credentials.
        """
        self.config = config
        self.session = requests.Session()

        if config.github_token:
            self.session.headers.update({
                "Authorization": f"token {config.github_token}",
                "Accept": "application/vnd.github.v3+json"
            })

    def get_pull_requests(
        self,
        owner: Optional[str] = None,
        repo: Optional[str] = None,
        state: str = "closed"
    ) -> List[Dict[str, Any]]:
        """
        Retrieve pull requests from a repository.

        Args:
            owner: Repository owner (defaults to config value).
            repo: Repository name (defaults to config value).
            state: PR state filter ('open', 'closed', 'all').

        Returns:
            List of pull request objects.

        Raises:
            ValueError: If owner/repo not provided.
            requests.RequestException: If API call fails.
        """
        owner = owner or self.config.github_owner
        repo = repo or self.config.github_repository

        if not owner or not repo:
            raise ValueError("Repository owner and name are required")

        url = f"{self.config.github_api_url}/repos/{owner}/{repo}/pulls"
        params = {"state": state, "per_page": 100}

        prs = []
        while url:
            response = self.session.get(url, params=params)
            response.raise_for_status()

            prs.extend(response.json())

            # Handle pagination
            if "next" in response.links:
                url = response.links["next"]["url"]
            else:
                break

        return prs

    def get_pull_request_reviews(
        self,
        owner: Optional[str] = None,
        repo: Optional[str] = None,
        pull_number: int = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve reviews for a specific pull request.

        Args:
            owner: Repository owner.
            repo: Repository name.
            pull_number: Pull request number.

        Returns:
            List of review objects.

        Raises:
            ValueError: If parameters are missing.
            requests.RequestException: If API call fails.
        """
        owner = owner or self.config.github_owner
        repo = repo or self.config.github_repository

        if not owner or not repo or pull_number is None:
            raise ValueError("Repository owner, name, and PR number are required")

        url = f"{self.config.github_api_url}/repos/{owner}/{repo}/pulls/{pull_number}/reviews"

        response = self.session.get(url)
        response.raise_for_status()

        return response.json()
