"""
Tests for configuration module.
"""

import pytest
import os
import tempfile
from changeguard.config import Config, load_config


def test_config_initialization():
    """Test Config dataclass initialization."""
    config = Config(
        github_token="test_token",
        github_owner="test_owner",
        github_repository="test_repo"
    )

    assert config.github_token == "test_token"
    assert config.github_owner == "test_owner"
    assert config.github_repository == "test_repo"
    assert config.github_api_url == "https://api.github.com"


def test_config_custom_api_url():
    """Test Config with custom API URL."""
    config = Config(
        github_token="token",
        github_owner="owner",
        github_repository="repo",
        github_api_url="https://github.company.com/api/v3"
    )

    assert config.github_api_url == "https://github.company.com/api/v3"


def test_load_config_from_env(monkeypatch):
    """Test loading config from environment variables."""
    monkeypatch.setenv("GITHUB_TOKEN", "env_token")
    monkeypatch.setenv("GITHUB_OWNER", "env_owner")
    monkeypatch.setenv("GITHUB_REPOSITORY", "env_repo")
    monkeypatch.setenv("GITHUB_API_URL", "https://custom.api.github.com")

    config = load_config()

    assert config.github_token == "env_token"
    assert config.github_owner == "env_owner"
    assert config.github_repository == "env_repo"
    assert config.github_api_url == "https://custom.api.github.com"


def test_load_config_missing_values(monkeypatch):
    """Test loading config with missing values (should still create Config object)."""
    # Clear environment
    for key in ["GITHUB_TOKEN", "GITHUB_OWNER", "GITHUB_REPOSITORY", "GITHUB_API_URL"]:
        monkeypatch.delenv(key, raising=False)

    config = load_config()

    assert config.github_token is None
    assert config.github_owner is None
    assert config.github_repository is None
    assert config.github_api_url == "https://api.github.com"  # Default
