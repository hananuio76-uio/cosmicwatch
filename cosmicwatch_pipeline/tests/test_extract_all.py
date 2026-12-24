"""Tests for API extraction pagination and metadata without network access."""

import json
import sys
from pathlib import Path

import pytest

PIPELINE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PIPELINE_DIR / "data" / "raw"
sys.path.insert(0, str(PIPELINE_DIR))
sys.path.insert(0, str(RAW_DIR))

import extract_all  # noqa: E402


def test_build_params_includes_optional_api_key(monkeypatch):
    monkeypatch.setattr(extract_all.config, "api_key", None)
    assert "api_key" not in extract_all.build_params(0, 100)

    monkeypatch.setattr(extract_all.config, "api_key", "test-key")
    assert extract_all.build_params(0, 100)["api_key"] == "test-key"


def test_extract_data_paginates_and_writes_raw_json(monkeypatch, tmp_path):
    monkeypatch.setattr(extract_all.config, "api_limit", 2)

    pages = {
        0: {
            "total": 3,
            "fields": ["des", "dist", "v_rel"],
            "signature": "1.5",
            "data": [["A", "0.01", "5"], ["B", "0.02", "6"]],
        },
        2: {
            "total": 3,
            "fields": ["des", "dist", "v_rel"],
            "signature": "1.5",
            "data": [["C", "0.03", "7"]],
        },
    }
    calls = []

    def fake_fetch(session, offset, limit):
        calls.append((offset, limit))
        return pages[offset]

    monkeypatch.setattr(extract_all, "fetch_batch", fake_fetch)
    output_file = tmp_path / "asteroids_raw.json"
    result = extract_all.extract_data(output_file)

    assert result["count"] == 3
    assert result["fields"] == ["des", "dist", "v_rel"]
    assert calls == [(0, 2), (2, 2)]
    assert json.loads(output_file.read_text(encoding="utf-8"))["count"] == 3


def test_extract_data_raises_when_api_returns_incomplete_data(monkeypatch, tmp_path):
    def fake_fetch(session, offset, limit):
        return {
            "total": 3,
            "fields": ["des"],
            "signature": "1.5",
            "data": [["A"]] if offset == 0 else [],
        }

    monkeypatch.setattr(extract_all, "fetch_batch", fake_fetch)
    with pytest.raises(ValueError, match="Extraction incomplete"):
        extract_all.extract_data(tmp_path / "raw.json")
