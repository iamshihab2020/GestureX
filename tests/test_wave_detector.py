"""Tests for wave gesture detector."""

from gesturex.gestures.wave_detector import WaveDetector


class FakeLandmark:
    def __init__(self, x=0.5, y=0.5, z=0.0):
        self.x = x
        self.y = y
        self.z = z


def _make_landmarks(wrist_x=0.5):
    """Create 21 landmarks with specified wrist X."""
    lms = [FakeLandmark(x=wrist_x)] + [FakeLandmark() for _ in range(20)]
    return lms


def test_initial_no_wave():
    det = WaveDetector()
    result = det.update(_make_landmarks(0.5))
    assert result == WaveDetector.NONE


def test_needs_enough_frames():
    det = WaveDetector(displacement_threshold=0.05, time_window_ms=500)
    det.update(_make_landmarks(0.5))
    result = det.update(_make_landmarks(0.6))
    assert result == WaveDetector.NONE


def test_left_wave():
    """User waves left -> raw X increases -> LEFT detected."""
    det = WaveDetector(displacement_threshold=0.08, time_window_ms=500, cooldown_ms=0)
    # Small steps that stay below threshold until the big jump
    results = []
    for x in [0.40, 0.41, 0.42]:
        results.append(det.update(_make_landmarks(x)))
    # Now a big displacement that crosses threshold
    results.append(det.update(_make_landmarks(0.50)))
    assert WaveDetector.LEFT in results


def test_right_wave():
    """User waves right -> raw X decreases -> RIGHT detected."""
    det = WaveDetector(displacement_threshold=0.08, time_window_ms=500, cooldown_ms=0)
    results = []
    for x in [0.60, 0.59, 0.58]:
        results.append(det.update(_make_landmarks(x)))
    results.append(det.update(_make_landmarks(0.50)))
    assert WaveDetector.RIGHT in results


def test_below_threshold_no_wave():
    det = WaveDetector(displacement_threshold=0.1, time_window_ms=500, cooldown_ms=0)
    results = []
    for x in [0.50, 0.51, 0.52, 0.53, 0.54, 0.55]:
        results.append(det.update(_make_landmarks(x)))
    # Total displacement is only 0.05, below 0.1 threshold
    assert all(r == WaveDetector.NONE for r in results)


def test_cooldown():
    """After a wave, no new wave during cooldown."""
    det = WaveDetector(displacement_threshold=0.08, time_window_ms=500, cooldown_ms=10000)
    # Trigger first wave
    results = []
    for x in [0.40, 0.41, 0.42]:
        results.append(det.update(_make_landmarks(x)))
    results.append(det.update(_make_landmarks(0.50)))
    assert WaveDetector.LEFT in results

    # Try another wave immediately — should be blocked by cooldown
    results2 = []
    for x in [0.40, 0.41, 0.42]:
        results2.append(det.update(_make_landmarks(x)))
    results2.append(det.update(_make_landmarks(0.50)))
    assert all(r == WaveDetector.NONE for r in results2)


def test_reset():
    det = WaveDetector()
    det.update(_make_landmarks(0.5))
    det.update(_make_landmarks(0.6))
    det.reset()
    assert det.last_dx == 0.0
