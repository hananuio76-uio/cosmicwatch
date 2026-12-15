"""Unit tests for the retry-with-backoff utility."""

import sys
from pathlib import Path

import pytest

# Ensure pipeline root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from retry import retry_with_backoff  # noqa: E402


def test_retry_succeeds_on_first_attempt():
    """A function that succeeds should return immediately without retries."""
    calls = []

    @retry_with_backoff(max_retries=3, backoff_factor=2.0)
    def always_ok():
        calls.append(1)
        return "ok"

    result = always_ok()
    assert result == "ok"
    assert len(calls) == 1


def test_retry_succeeds_after_failures():
    """A function that fails then succeeds should retry and return."""
    calls = []

    @retry_with_backoff(max_retries=3, backoff_factor=0.01)
    def fail_twice_then_ok():
        calls.append(1)
        if len(calls) < 3:
            raise ValueError("not yet")
        return "success"

    result = fail_twice_then_ok()
    assert result == "success"
    assert len(calls) == 3


def test_retry_raises_after_max_retries():
    """A function that always fails should raise after max_retries + 1 attempts."""
    calls = []

    @retry_with_backoff(max_retries=2, backoff_factor=0.01)
    def always_fail():
        calls.append(1)
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        always_fail()

    # Initial call + max_retries = 3 total attempts
    assert len(calls) == 3