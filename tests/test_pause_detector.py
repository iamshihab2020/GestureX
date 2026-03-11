"""Tests for pause detector."""

import pytest

from gesturex.gestures.pause_detector import PauseDetector


@pytest.fixture
def detector():
    return PauseDetector(frame_threshold=5)


def test_initial_state(detector):
    assert detector.paused is False


def test_not_enough_frames(detector):
    all_bent = [False, False, False, False, False]
    for _ in range(4):
        toggled = detector.update(all_bent)
        assert toggled is False
    assert detector.paused is False


def test_toggle_on_threshold(detector):
    all_bent = [False, False, False, False, False]
    for _ in range(5):
        toggled = detector.update(all_bent)
    assert toggled is True
    assert detector.paused is True


def test_double_toggle(detector):
    all_bent = [False, False, False, False, False]
    some_extended = [True, True, False, False, False]
    for _ in range(5):
        detector.update(all_bent)
    assert detector.paused is True
    detector.update(some_extended)
    for _ in range(5):
        detector.update(all_bent)
    assert detector.paused is False


def test_interrupt_resets_count(detector):
    all_bent = [False, False, False, False, False]
    some_extended = [True, True, False, False, False]
    for _ in range(3):
        detector.update(all_bent)
    detector.update(some_extended)
    for _ in range(4):
        detector.update(all_bent)
    assert detector.paused is False


def test_reset(detector):
    all_bent = [False, False, False, False, False]
    for _ in range(5):
        detector.update(all_bent)
    assert detector.paused is True
    detector.reset()
    assert detector.paused is False
