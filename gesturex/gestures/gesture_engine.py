"""Gesture orchestrator — combines detectors and emits gesture events."""

import time
from dataclasses import dataclass
from enum import Enum, auto

from gesturex.gestures.finger_state import get_finger_states
from gesturex.gestures.scroll_detector import ScrollDetector
from gesturex.config import Settings


class GestureType(Enum):
    """Types of gestures that can be detected."""

    NONE = auto()
    MOVE = auto()
    LEFT_CLICK = auto()
    RIGHT_CLICK = auto()
    SCROLL = auto()


@dataclass
class GestureEvent:
    """Event emitted by the gesture engine with type, coordinates, and state."""

    gesture: GestureType = GestureType.NONE
    coords: tuple[float, float] | None = None
    scroll_amount: int = 0
    paused: bool = False


class GestureEngine:
    """Orchestrates all gesture detectors with priority resolution.

    Two-hand gesture scheme:
    - RIGHT hand index finger extended → cursor follows index tip
    - RIGHT hand two-finger scroll — unchanged
    - LEFT hand thumb OR index up → LEFT CLICK
    - LEFT hand index + middle up together → RIGHT CLICK

    Priority: Scroll > Right Click (left 2-finger) > Left Click (left thumb/index) > Move
    """

    def __init__(self, settings: Settings | None = None):
        if settings is None:
            settings = Settings()

        self._scroll = ScrollDetector(
            window_size=settings.scroll_window_size,
            velocity_threshold=settings.scroll_velocity_threshold,
        )

        self._click_cooldown_ms = settings.trigger_click_cooldown_ms
        self._right_click_cooldown_ms = settings.right_click_cooldown_ms

        # Left hand pose state: "rest", "left", "right", or None (not seen yet)
        self._prev_left_pose: str | None = None
        self._last_click_time: float = 0.0
        self._last_right_click_time: float = 0.0

        # Pause (controlled by hotkey/tray only, not gesture)
        self._paused: bool = False

        # Debug
        self._left_hand_detected: bool = False
        self._left_thumb_up: bool = False
        self._left_gesture: str = ""

    @property
    def paused(self) -> bool:
        return self._paused

    @paused.setter
    def paused(self, value: bool):
        self._paused = value

    @property
    def left_hand_detected(self) -> bool:
        return self._left_hand_detected

    @property
    def left_thumb_up(self) -> bool:
        return self._left_thumb_up

    @property
    def left_gesture(self) -> str:
        return self._left_gesture

    def process_hands(self, hands) -> GestureEvent:
        """Process multiple detected hands and return gesture event.

        Args:
            hands: list of HandResult from tracker.process_multi()
        """
        if not hands:
            self._left_hand_detected = False
            self._left_thumb_up = False
            self._left_gesture = ""
            return GestureEvent()

        # Separate left and right hands
        right_hand_lm = None
        left_hand_lm = None
        for hand in hands:
            if hand.handedness == "Right":
                right_hand_lm = hand.landmarks
            elif hand.handedness == "Left":
                left_hand_lm = hand.landmarks

        # --- Left hand: click detection ---
        self._left_hand_detected = left_hand_lm is not None
        self._left_gesture = ""
        self._left_thumb_up = False

        # Determine current left hand pose
        # Key rule: index bent = always rest (clean transition back)
        current_pose = "rest"
        if left_hand_lm is not None:
            lf = get_finger_states(left_hand_lm)
            # lf = [thumb, index, middle, ring, pinky]

            if lf[1] and lf[2]:
                # Index + middle both up → right click pose
                current_pose = "right"
                self._left_gesture = "RIGHT CLICK"
            elif lf[1]:
                # Index up (middle not up) → left click pose
                current_pose = "left"
                self._left_gesture = "LEFT CLICK"
            # else: index is bent → rest (thumb doesn't matter)

        now = time.perf_counter() * 1000

        # Fire clicks on transition from "rest" to a click pose
        if self._prev_left_pose == "rest":
            if (
                current_pose == "right"
                and now - self._last_right_click_time >= self._right_click_cooldown_ms
            ):
                self._last_right_click_time = now
                self._prev_left_pose = current_pose
                return GestureEvent(gesture=GestureType.RIGHT_CLICK)

            if (
                current_pose == "left"
                and now - self._last_click_time >= self._click_cooldown_ms
            ):
                self._last_click_time = now
                self._prev_left_pose = current_pose
                return GestureEvent(gesture=GestureType.LEFT_CLICK)

        self._prev_left_pose = current_pose

        # --- Right hand: cursor + scroll ---
        if right_hand_lm is None:
            return GestureEvent()

        finger_states = get_finger_states(right_hand_lm)
        index_extended = finger_states[1]
        index_tip = right_hand_lm[8]
        coords = (index_tip.x, index_tip.y)

        # Scroll
        scroll_amount = self._scroll.update(right_hand_lm, finger_states)
        if scroll_amount != 0:
            return GestureEvent(
                gesture=GestureType.SCROLL, scroll_amount=scroll_amount
            )

        # Move (index extended)
        if index_extended:
            return GestureEvent(gesture=GestureType.MOVE, coords=coords)

        return GestureEvent()

    def reset(self):
        """Reset all detectors."""
        self._scroll.reset()
        self._prev_left_pose = None
