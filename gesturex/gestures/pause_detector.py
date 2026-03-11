"""Closed-fist pause/resume toggle detection."""


class PauseDetector:
    """Detects closed fist (all fingers bent) to toggle pause state."""

    def __init__(self, frame_threshold: int = 5):
        self._frame_threshold = frame_threshold
        self._consecutive_frames = 0
        self._paused = False
        self._toggled_this_gesture = False

    @property
    def paused(self) -> bool:
        return self._paused

    def update(self, finger_states: list[bool]) -> bool:
        """Update with current finger states.

        Args:
            finger_states: [thumb, index, middle, ring, pinky] — True=extended.

        Returns:
            True if pause state was toggled this frame.
        """
        all_bent = not any(finger_states)

        if all_bent:
            self._consecutive_frames += 1
            if (
                self._consecutive_frames >= self._frame_threshold
                and not self._toggled_this_gesture
            ):
                self._paused = not self._paused
                self._toggled_this_gesture = True
                return True
        else:
            self._consecutive_frames = 0
            self._toggled_this_gesture = False

        return False

    def reset(self):
        """Reset detector state."""
        self._consecutive_frames = 0
        self._paused = False
        self._toggled_this_gesture = False
