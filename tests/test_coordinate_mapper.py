"""Tests for coordinate mapper."""

import pytest

from gesturex.input.coordinate_mapper import CoordinateMapper


@pytest.fixture
def mapper():
    return CoordinateMapper(screen_w=1920, screen_h=1080, active_zone_ratio=0.7, dead_zone_px=5)


def test_center_mapping(mapper):
    """Center of camera should map near center of screen."""
    x, y = mapper.map(0.5, 0.5)
    assert abs(x - 960) < 50
    assert abs(y - 540) < 50


def test_mirroring(mapper):
    """Left in camera should map to right on screen (mirroring)."""
    mapper_no_dz = CoordinateMapper(screen_w=1920, screen_h=1080, active_zone_ratio=0.7, dead_zone_px=0)
    x_left, _ = mapper_no_dz.map(0.2, 0.5)
    mapper_no_dz.reset()
    x_right, _ = mapper_no_dz.map(0.8, 0.5)
    assert x_left > x_right


def test_edge_clamping(mapper):
    """Extreme coordinates should clamp to screen bounds."""
    x, y = mapper.map(0.0, 0.0)
    assert x >= 0 and y >= 0
    mapper.reset()
    x, y = mapper.map(1.0, 1.0)
    assert x <= 1919 and y <= 1079


def test_dead_zone():
    """Small movements within dead zone should not change position."""
    mapper = CoordinateMapper(screen_w=1920, screen_h=1080, active_zone_ratio=0.7, dead_zone_px=50)
    x1, y1 = mapper.map(0.5, 0.5)
    x2, y2 = mapper.map(0.501, 0.501)
    assert x1 == x2 and y1 == y2
