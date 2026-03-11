"""Tests for pinch detector."""

import time
import pytest

from gesturex.gestures.pinch_detector import PinchDetector, PinchState


class FakeLandmark:
    def __init__(self, x, y, z=0.0):
        self.x = x
        self.y = y
        self.z = z


def make_landmarks(pinch_dist_ratio: float):
    lm = [FakeLandmark(0, 0)] * 21
    lm[0] = FakeLandmark(0.0, 0.0)
    lm[9] = FakeLandmark(0.0, 0.3)
    actual_dist = pinch_dist_ratio * 0.3
    lm[4] = FakeLandmark(0.5, 0.5)
    lm[8] = FakeLandmark(0.5 + actual_dist, 0.5)
    return lm


def test_initial_state():
    d = PinchDetector()
    assert d.state == PinchState.IDLE


def test_no_fire_below_confirm_frames():
    d = PinchDetector(engage_threshold=0.045, confirm_frames=4, dwell_ms=0, cooldown_ms=0)
    close = make_landmarks(0.03)
    for _ in range(3):
        result = d.update(close)
        assert result is False


def test_fire_after_confirm_and_dwell():
    d = PinchDetector(engage_threshold=0.045, confirm_frames=2, dwell_ms=0, cooldown_ms=0)
    close = make_landmarks(0.03)
    fired = False
    for _ in range(10):
        if d.update(close):
            fired = True
            break
    assert fired


def test_hysteresis():
    d = PinchDetector(engage_threshold=0.045, release_threshold=0.06)
    close = make_landmarks(0.03)
    for _ in range(4):
        d.update(close)
    middle = make_landmarks(0.05)
    d.update(middle)
    assert d.state != PinchState.IDLE


def test_cooldown():
    d = PinchDetector(
        engage_threshold=0.045, confirm_frames=2, dwell_ms=0, cooldown_ms=5000
    )
    close = make_landmarks(0.03)
    far = make_landmarks(0.1)
    for _ in range(10):
        d.update(close)
    d.update(far)
    d.update(far)
    for _ in range(10):
        result = d.update(close)
        assert result is False


def test_release_before_dwell_cancels():
    d = PinchDetector(engage_threshold=0.045, confirm_frames=2, dwell_ms=99999)
    close = make_landmarks(0.03)
    far = make_landmarks(0.1)
    for _ in range(5):
        d.update(close)
    d.update(far)
    assert d.state == PinchState.IDLE
