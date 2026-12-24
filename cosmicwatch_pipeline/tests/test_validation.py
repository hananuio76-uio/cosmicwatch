"""Unit tests for Pydantic validation models."""

import sys
from pathlib import Path
from datetime import datetime

import pytest
from pydantic import ValidationError

# Ensure pipeline root is on sys.path so `validation` is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validation import AsteroidRecord  # noqa: E402


def test_valid_record_accepted():
    """A well-formed record should pass validation."""
    record = {
        "des": "2025 AB",
        "orbit_id": 1,
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": 0.025,
        "dist_min": 0.020,
        "dist_max": 0.030,
        "v_rel": 12.5,
        "v_inf": 11.2,
        "t_sigma_f": "0",
        "h": 22.5,
        "diameter": None,
        "diameter_sigma": None,
        "fullname": "Asteroid 2025 AB",
    }

    asteroid = AsteroidRecord.model_validate(record)
    assert asteroid.des == "2025 AB"
    assert asteroid.dist == 0.025
    assert asteroid.v_rel == 12.5


def test_invalid_distance_rejected():
    """A non-positive distance should be rejected."""
    record = {
        "des": "2025 AB",
        "orbit_id": 1,
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": -0.025,  # invalid: negative
        "dist_min": 0.020,
        "dist_max": 0.030,
        "v_rel": 12.5,
        "v_inf": 11.2,
        "t_sigma_f": "0",
        "h": 22.5,
        "diameter": None,
        "diameter_sigma": None,
        "fullname": "Asteroid 2025 AB",
    }

    with pytest.raises(ValidationError):
        AsteroidRecord.model_validate(record)


def test_invalid_velocity_rejected():
    """A non-positive relative velocity should be rejected."""
    record = {
        "des": "2025 AB",
        "orbit_id": 1,
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": 0.025,
        "dist_min": 0.020,
        "dist_max": 0.030,
        "v_rel": 0,  # invalid: zero
        "v_inf": 11.2,
        "t_sigma_f": "0",
        "h": 22.5,
        "diameter": None,
        "diameter_sigma": None,
        "fullname": "Asteroid 2025 AB",
    }

    with pytest.raises(ValidationError):
        AsteroidRecord.model_validate(record)


def test_empty_designation_rejected():
    """An empty designation should be rejected."""
    record = {
        "des": "   ",  # invalid: whitespace only
        "orbit_id": 1,
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": 0.025,
        "v_rel": 12.5,
        "t_sigma_f": "0",
        "h": 22.5,
        "diameter": None,
        "diameter_sigma": None,
        "fullname": "Asteroid 2025 AB",
    }

    with pytest.raises(ValidationError):
        AsteroidRecord.model_validate(record)


def test_optional_fields_can_be_none():
    """Optional fields should accept None values."""
    record = {
        "des": "2025 AB",
        "orbit_id": None,
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": 0.025,
        "v_rel": 12.5,
        "v_inf": None,
        "t_sigma_f": None,
        "h": None,
        "diameter": None,
        "diameter_sigma": None,
        "fullname": None,
    }

    asteroid = AsteroidRecord.model_validate(record)
    assert asteroid.orbit_id is None
    assert asteroid.v_inf is None
    assert asteroid.h is None


@pytest.mark.parametrize("field", ["v_inf", "h", "diameter", "diameter_sigma"])
def test_non_positive_optional_numeric_values_rejected(field):
    """Optional physical measurements must be positive when present."""
    record = {
        "des": "2025 AB",
        "orbit_id": 1,
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": 0.025,
        "dist_min": 0.020,
        "dist_max": 0.030,
        "v_rel": 12.5,
        "v_inf": 11.2,
        "t_sigma_f": "0",
        "h": 22.5,
        "diameter": None,
        "diameter_sigma": None,
        "fullname": "Asteroid 2025 AB",
    }
    record[field] = 0
    with pytest.raises(ValidationError):
        AsteroidRecord.model_validate(record)


def test_strings_are_stripped_and_extra_fields_rejected():
    record = {
        "des": "  2025 AB  ",
        "orbit_id": 1,
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": 0.025,
        "dist_min": 0.020,
        "dist_max": 0.030,
        "v_rel": 12.5,
        "v_inf": 11.2,
        "t_sigma_f": " 0 ",
        "h": 22.5,
        "diameter": None,
        "diameter_sigma": None,
        "fullname": "   (2025 AB)   ",
    }
    asteroid = AsteroidRecord.model_validate(record)
    assert asteroid.des == "2025 AB"
    assert asteroid.fullname == "(2025 AB)"
    assert asteroid.t_sigma_f == "0"

    with pytest.raises(ValidationError):
        AsteroidRecord.model_validate({**record, "unexpected": "value"})


def test_non_finite_values_rejected():
    record = {
        "des": "2025 AB",
        "jd": 2460000.5,
        "cd": datetime(2025, 1, 15, 12, 30),
        "dist": float("inf"),
        "v_rel": 12.5,
    }
    with pytest.raises(ValidationError):
        AsteroidRecord.model_validate(record)