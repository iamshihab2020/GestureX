"""Tests for configuration management."""

import json
import os
import pytest

from gesturex.config import Settings


@pytest.fixture
def temp_config(monkeypatch, tmp_path):
    config_dir = tmp_path / "GestureX"
    config_dir.mkdir()
    config_path = str(config_dir / "config.json")
    monkeypatch.setattr(Settings, "_config_path", staticmethod(lambda: config_path))
    return config_path


def test_defaults():
    s = Settings()
    assert s.camera_width == 640
    assert s.smoother_beta == 0.007
    assert s.pinch_engage_threshold == 0.09


def test_round_trip(temp_config):
    s = Settings(camera_width=1280, smoother_beta=0.01)
    s.save()
    loaded = Settings.load()
    assert loaded.camera_width == 1280
    assert loaded.smoother_beta == 0.01


def test_corruption_fallback(temp_config):
    with open(temp_config, "w") as f:
        f.write("not valid json {{{")
    loaded = Settings.load()
    assert loaded.camera_width == 640


def test_unknown_keys_ignored(temp_config):
    data = {"camera_width": 800, "unknown_future_key": True}
    with open(temp_config, "w") as f:
        json.dump(data, f)
    loaded = Settings.load()
    assert loaded.camera_width == 800
    assert not hasattr(loaded, "unknown_future_key")


def test_missing_file_returns_defaults():
    s = Settings()
    s2 = Settings.load()
    assert s2.camera_width == 640
