"""Two-finger scroll gesture detection."""

from collections import deque


class ScrollDetector:
    """Detects scroll gesture using index + middle finger vertical movement."""

    def __init__(
        self,
        window_size: int = 5,
        velocity_threshold: float = 0.005,
    ):
        self._window_size = window_size
        self._velocity_threshold = velocity_threshold
        self._y_history: deque = deque(maxlen=window_size)

    def update(self, landmarks, finger_states: list[bool]) -> int:
        """Update scroll detection.

        Args:
            landmarks: MediaPipe hand landmarks.
            finger_states: [thumb, index, middle, ring, pinky].

        Returns:
            Scroll amount: positive = up, negative = down, 0 = no scroll.
        """
        # Precondition: index + middle extended, ring + pinky bent
        index_ext = finger_states[1]
        middle_ext = finger_states[2]
        ring_bent = not finger_states[3]
        pinky_bent = not finger_states[4]

        if not (index_ext and middle_ext and ring_bent and pinky_bent):
            self._y_history.clear()
            return 0

        # Track midpoint Y of index tip (8) and middle tip (12)
        mid_y = (landmarks[8].y + landmarks[12].y) / 2.0
        self._y_history.append(mid_y)

        if len(self._y_history) < self._window_size:
            return 0

        # Velocity = change over window
        velocity = self._y_history[-1] - self._y_history[0]

        if abs(velocity) < self._velocity_threshold:
            return 0

        # Proportional scroll amount (Y increases downward in MediaPipe)
        # Moving fingers up (decreasing Y) = scroll up (positive)
        speed = abs(velocity) / self._velocity_threshold
        amount = max(1, min(5, int(speed)))

        if velocity < 0:
            return amount   # Fingers moved up → scroll up
        else:
            return -amount  # Fingers moved down → scroll down

    def reset(self):
        """Reset detector state."""
        self._y_history.clear()
