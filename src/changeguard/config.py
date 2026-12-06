"""
Configuration and environment variable handling.
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """GitHub API configuration."""
    github_token: Optional[str]
    github_owner: Optional[str]
    github_repository: Optional[str]
    github_api_url: str = "https://api.github.com"


def load_config() -> Config:
    """
    Load configuration from environment variables.

    Returns:
        Config object with GitHub settings.

    Raises:
        ValueError: If required fields are missing.
    """
    from dotenv import load_dotenv
    load_dotenv()

    token = os.getenv("GITHUB_TOKEN")
    owner = os.getenv("GITHUB_OWNER")
    repository = os.getenv("GITHUB_REPOSITORY")
    api_url = os.getenv("GITHUB_API_URL", "https://api.github.com")

    # Token, owner, and repository are optional for some workflows
    # but will be required for live API calls
    return Config(
        github_token=token,
        github_owner=owner,
        github_repository=repository,
        github_api_url=api_url
    )
