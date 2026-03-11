"""Tests for scroll detector."""

import pytest

from gesturex.gestures.scroll_detector import ScrollDetector


class FakeLandmark:
    def __init__(self, x, y, z=0.0):
        self.x = x
        self.y = y
        self.z = z


def make_landmarks(index_tip_y: float, middle_tip_y: float):
    lm = [FakeLandmark(0.5, 0.5)] * 21
    lm[8] = FakeLandmark(0.4, index_tip_y)
    lm[12] = FakeLandmark(0.5, middle_tip_y)
    return lm


def test_wrong_fingers_no_scroll():
    d = ScrollDetector(window_size=3)
    lm = make_landmarks(0.3, 0.3)
    states = [False, False, False, False, False]
    assert d.update(lm, states) == 0


def test_window_must_fill():
    d = ScrollDetector(window_size=5)
    states = [False, True, True, False, False]
    lm = make_landmarks(0.5, 0.5)
    for _ in range(3):
        result = d.update(lm, states)
    assert result == 0


def test_scroll_up():
    d = ScrollDetector(window_size=3, velocity_threshold=0.005)
    states = [False, True, True, False, False]
    for y in [0.5, 0.48, 0.45]:
        lm = make_landmarks(y, y)
        result = d.update(lm, states)
    assert result > 0


def test_scroll_down():
    d = ScrollDetector(window_size=3, velocity_threshold=0.005)
    states = [False, True, True, False, False]
    for y in [0.3, 0.33, 0.36]:
        lm = make_landmarks(y, y)
        result = d.update(lm, states)
    assert result < 0


def test_below_threshold_no_scroll():
    d = ScrollDetector(window_size=3, velocity_threshold=0.1)
    states = [False, True, True, False, False]
    for y in [0.5, 0.501, 0.502]:
        lm = make_landmarks(y, y)
        result = d.update(lm, states)
    assert result == 0
