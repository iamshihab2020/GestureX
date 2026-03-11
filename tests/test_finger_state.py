"""Tests for finger state detection."""

import math
import pytest

from gesturex.gestures.finger_state import get_finger_states, FINGER_LANDMARKS, FINGER_ORDER


class FakeLandmark:
    """Minimal landmark with x, y, z."""
    def __init__(self, x, y, z=0.0):
        self.x = x
        self.y = y
        self.z = z


def make_landmarks_all_extended():
    """Create 21 landmarks where all fingers are fully extended (straight)."""
    lm = [FakeLandmark(0, 0)] * 21
    lm[0] = FakeLandmark(0.5, 0.8)
    lm[1] = FakeLandmark(0.35, 0.7)
    lm[2] = FakeLandmark(0.25, 0.6)
    lm[3] = FakeLandmark(0.15, 0.5)
    lm[4] = FakeLandmark(0.05, 0.4)
    lm[5] = FakeLandmark(0.4, 0.6)
    lm[6] = FakeLandmark(0.4, 0.45)
    lm[7] = FakeLandmark(0.4, 0.3)
    lm[8] = FakeLandmark(0.4, 0.15)
    lm[9] = FakeLandmark(0.5, 0.58)
    lm[10] = FakeLandmark(0.5, 0.43)
    lm[11] = FakeLandmark(0.5, 0.28)
    lm[12] = FakeLandmark(0.5, 0.13)
    lm[13] = FakeLandmark(0.6, 0.6)
    lm[14] = FakeLandmark(0.6, 0.45)
    lm[15] = FakeLandmark(0.6, 0.3)
    lm[16] = FakeLandmark(0.6, 0.15)
    lm[17] = FakeLandmark(0.7, 0.65)
    lm[18] = FakeLandmark(0.7, 0.5)
    lm[19] = FakeLandmark(0.7, 0.35)
    lm[20] = FakeLandmark(0.7, 0.2)
    return lm


def make_landmarks_all_bent():
    """Create 21 landmarks where all fingers are fully bent."""
    lm = [FakeLandmark(0, 0)] * 21
    lm[0] = FakeLandmark(0.5, 0.8)
    lm[1] = FakeLandmark(0.35, 0.7)
    lm[2] = FakeLandmark(0.25, 0.6)
    lm[3] = FakeLandmark(0.3, 0.65)
    lm[4] = FakeLandmark(0.35, 0.7)
    lm[5] = FakeLandmark(0.4, 0.6)
    lm[6] = FakeLandmark(0.4, 0.5)
    lm[7] = FakeLandmark(0.4, 0.55)
    lm[8] = FakeLandmark(0.4, 0.65)
    lm[9] = FakeLandmark(0.5, 0.58)
    lm[10] = FakeLandmark(0.5, 0.48)
    lm[11] = FakeLandmark(0.5, 0.53)
    lm[12] = FakeLandmark(0.5, 0.63)
    lm[13] = FakeLandmark(0.6, 0.6)
    lm[14] = FakeLandmark(0.6, 0.5)
    lm[15] = FakeLandmark(0.6, 0.55)
    lm[16] = FakeLandmark(0.6, 0.65)
    lm[17] = FakeLandmark(0.7, 0.65)
    lm[18] = FakeLandmark(0.7, 0.55)
    lm[19] = FakeLandmark(0.7, 0.6)
    lm[20] = FakeLandmark(0.7, 0.7)
    return lm


def test_all_extended():
    lm = make_landmarks_all_extended()
    states = get_finger_states(lm)
    assert len(states) == 5
    assert all(states), f"Expected all True, got {states}"


def test_all_bent():
    lm = make_landmarks_all_bent()
    states = get_finger_states(lm)
    assert not any(states), f"Expected all False, got {states}"


def test_single_finger_extended():
    lm = make_landmarks_all_bent()
    lm[5] = FakeLandmark(0.4, 0.6)
    lm[6] = FakeLandmark(0.4, 0.45)
    lm[7] = FakeLandmark(0.4, 0.3)
    lm[8] = FakeLandmark(0.4, 0.15)
    states = get_finger_states(lm)
    assert states[1] is True
    assert states[2] is False


def test_3d_coordinates():
    lm = make_landmarks_all_extended()
    for l in lm:
        l.z = 0.1
    states = get_finger_states(lm)
    assert all(states)
