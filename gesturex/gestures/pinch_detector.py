"""Pinch detection with hysteresis and multi-gate protection."""

import time
from enum import Enum, auto


class PinchState(Enum):
    """States of the pinch detection state machine."""

    IDLE = auto()
    CANDIDATE = auto()
    CONFIRMED = auto()
    FIRE = auto()
    COOLDOWN = auto()


class PinchDetector:
    """Detects left-click pinch gesture (thumb tip to index tip).

    Uses normalized distance with hysteresis and 4-gate protection:
    1. Frame count confirmation
    2. Velocity gate (not implemented yet — placeholder)
    3. Dwell time
    4. Cooldown
    """

    def __init__(
        self,
        engage_threshold: float = 0.045,
        release_threshold: float = 0.06,
        confirm_frames: int = 4,
        dwell_ms: int = 150,
        cooldown_ms: int = 300,
    ):
        self._engage = engage_threshold
        self._release = release_threshold
        self._confirm_frames = confirm_frames
        self._dwell_ms = dwell_ms
        self._cooldown_ms = cooldown_ms

        self._state = PinchState.IDLE
        self._candidate_count = 0
        self._confirm_time: float = 0.0
        self._cooldown_start: float = 0.0

    @property
    def state(self) -> PinchState:
        return self._state

    @staticmethod
    def normalized_distance(landmarks) -> float:
        """Compute pinch distance normalized by hand size.

        Distance between thumb tip (4) and index tip (8),
        normalized by wrist (0) to middle MCP (9).
        """
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        wrist = landmarks[0]
        mid_mcp = landmarks[9]

        dx = thumb_tip.x - index_tip.x
        dy = thumb_tip.y - index_tip.y
        dz = thumb_tip.z - index_tip.z
        pinch_dist = (dx**2 + dy**2 + dz**2) ** 0.5

        rx = wrist.x - mid_mcp.x
        ry = wrist.y - mid_mcp.y
        rz = wrist.z - mid_mcp.z
        ref_dist = (rx**2 + ry**2 + rz**2) ** 0.5

        if ref_dist < 1e-6:
            return 1.0
        return pinch_dist / ref_dist

    def update(self, landmarks) -> bool:
        """Update pinch state with new landmarks.

        Returns:
            True if a click should fire this frame.
        """
        dist = self.normalized_distance(landmarks)
        now = time.perf_counter() * 1000  # ms

        if self._state == PinchState.IDLE:
            if dist < self._engage:
                self._state = PinchState.CANDIDATE
                self._candidate_count = 1

        elif self._state == PinchState.CANDIDATE:
            if dist < self._engage:
                self._candidate_count += 1
                if self._candidate_count >= self._confirm_frames:
                    self._state = PinchState.CONFIRMED
                    self._confirm_time = now
            else:
                self._state = PinchState.IDLE
                self._candidate_count = 0

        elif self._state == PinchState.CONFIRMED:
            if dist > self._release:
                # Released before dwell — cancel
                self._state = PinchState.IDLE
            elif now - self._confirm_time >= self._dwell_ms:
                self._state = PinchState.FIRE
                self._cooldown_start = now
                return True

        elif self._state == PinchState.FIRE:
            self._state = PinchState.COOLDOWN

        elif self._state == PinchState.COOLDOWN:
            if dist > self._release:
                if now - self._cooldown_start >= self._cooldown_ms:
                    self._state = PinchState.IDLE
            # Stay in cooldown until released AND cooldown elapsed

        return False

    def reset(self):
        """Reset detector state."""
        self._state = PinchState.IDLE
        self._candidate_count = 0
