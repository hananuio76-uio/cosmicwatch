"""Unit tests for pipeline configuration."""

import os
from pathlib import Path

import pytest

# Ensure pipeline root is on sys.path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import PipelineConfig  # noqa: E402


def test_config_defaults():
    """Default configuration values should be set correctly."""
    config = PipelineConfig()
    assert config.api_body == "Earth"
    assert config.api_date_min == "2024-01-01"
    assert config.api_date_max == "2025-12-31"
    assert config.api_limit == 1000
    assert config.api_max_retries == 3
    assert config.api_retry_backoff == 2.0


def test_config_from_env(monkeypatch):
    """Configuration should read from environment variables."""
    monkeypatch.setenv("NASA_API_LIMIT", "500")
    monkeypatch.setenv("NASA_API_DATE_MIN", "2023-01-01")
    monkeypatch.setenv("NASA_API_MAX_RETRIES", "5")

    config = PipelineConfig()
    assert config.api_limit == 500
    assert config.api_date_min == "2023-01-01"
    assert config.api_max_retries == 5


def test_config_paths():
    """Path attributes should be Path objects."""
    config = PipelineConfig()
    assert isinstance(config.base_dir, Path)
    assert isinstance(config.raw_dir, Path)
    assert isinstance(config.processed_dir, Path)
    assert isinstance(config.database_dir, Path)
    assert isinstance(config.db_path, Path)


def test_config_optional_api_key(monkeypatch):
    """The public API is keyless; NASA_API_KEY is sent only when configured."""
    monkeypatch.delenv("NASA_API_KEY", raising=False)
    assert PipelineConfig().api_key is None

    monkeypatch.setenv("NASA_API_KEY", "test-key")
    assert PipelineConfig().api_key == "test-key"