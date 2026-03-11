"""Wave gesture detection for left/right click."""

import time
from collections import deque


class WaveDetector:
    """Detects quick lateral hand waves for click gestures.

    Tracks wrist (landmark 0) horizontal movement over a short time window.
    A fast lateral displacement triggers a wave event.

    In camera coordinates (raw MediaPipe):
    - User waves left → raw X increases → returns LEFT (-1)
    - User waves right → raw X decreases → returns RIGHT (+1)
    """

    LEFT = -1
    RIGHT = 1
    NONE = 0

    def __init__(
        self,
        displacement_threshold: float = 0.08,
        time_window_ms: int = 200,
        cooldown_ms: int = 600,
    ):
        self._disp_threshold = displacement_threshold
        self._time_window_ms = time_window_ms
        self._cooldown_ms = cooldown_ms

        self._history: deque[tuple[float, float]] = deque()  # (x, time_ms)
        self._last_wave_time: float = 0.0
        self._last_dx: float = 0.0

    @property
    def last_dx(self) -> float:
        """Last computed horizontal displacement (for debug display)."""
        return self._last_dx

    def update(self, landmarks) -> int:
        """Update with new landmarks.

        Returns:
            -1 for left wave, +1 for right wave, 0 for no wave.
        """
        wrist_x = landmarks[0].x
        now = time.perf_counter() * 1000

        self._history.append((wrist_x, now))

        # Trim entries older than the time window
        while self._history and now - self._history[0][1] > self._time_window_ms:
            self._history.popleft()

        if len(self._history) < 3:
            self._last_dx = 0.0
            return self.NONE

        # Cooldown check
        if now - self._last_wave_time < self._cooldown_ms:
            self._last_dx = 0.0
            return self.NONE

        # Compute displacement over the window
        dx = self._history[-1][0] - self._history[0][0]
        self._last_dx = dx

        if abs(dx) >= self._disp_threshold:
            self._last_wave_time = now
            self._history.clear()
            # Camera is mirrored: user waves left → raw X increases
            if dx > 0:
                return self.LEFT
            else:
                return self.RIGHT

        return self.NONE

    def reset(self):
        """Reset detector state."""
        self._history.clear()
        self._last_dx = 0.0
