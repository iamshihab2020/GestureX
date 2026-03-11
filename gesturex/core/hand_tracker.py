"""MediaPipe Hands wrapper for hand landmark detection."""

import os
import sys
from dataclasses import dataclass

import cv2  # type: ignore
import mediapipe as mp  # type: ignore
from mediapipe.tasks.python import BaseOptions  # type: ignore
from mediapipe.tasks.python.vision import (  # type: ignore
    HandLandmarker,
    HandLandmarkerOptions,
    RunningMode,
)


class _LandmarkAdapter:
    """Adapts new-API landmark to match old solutions API (x, y, z attributes)."""

    def __init__(self, x: float, y: float, z: float):
        self.x = x
        self.y = y
        self.z = z


@dataclass
class HandResult:
    """Result for a single detected hand."""
    landmarks: list[_LandmarkAdapter]
    handedness: str  # "Left" or "Right"


def _get_model_path() -> str:
    """Find the hand_landmarker.task model file."""
    if getattr(sys, '_MEIPASS', None):
        return os.path.join(sys._MEIPASS, 'assets', 'models', 'hand_landmarker.task')  # type: ignore
    pkg_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    return os.path.join(pkg_dir, 'assets', 'models', 'hand_landmarker.task')


class HandTracker:
    """Wraps MediaPipe HandLandmarker (tasks API) for multi-hand detection."""

    def __init__(
        self,
        max_num_hands: int = 2,
        model_complexity: int = 0,
        min_detection_confidence: float = 0.7,
        min_tracking_confidence: float = 0.6,
    ):
        model_path = _get_model_path()
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=RunningMode.VIDEO,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_tracking_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self._landmarker = HandLandmarker.create_from_options(options)
        self._frame_timestamp_ms = 0

    def process(self, frame):
        """Process a BGR frame and return landmarks for first detected hand, or None.

        Kept for backward compatibility.
        """
        hands = self.process_multi(frame)
        if hands:
            return hands[0].landmarks
        return None

    def process_multi(self, frame) -> list[HandResult]:
        """Process a BGR frame and return all detected hands with handedness.

        Returns:
            List of HandResult (landmarks + "Left"/"Right" label).
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        self._frame_timestamp_ms += 33
        result = self._landmarker.detect_for_video(mp_image, self._frame_timestamp_ms)

        hands = []
        if result.hand_landmarks and result.handedness:
            for i, hand_lms in enumerate(result.hand_landmarks):
                landmarks = [_LandmarkAdapter(lm.x, lm.y, lm.z) for lm in hand_lms]
                # MediaPipe handedness: result.handedness[i][0].category_name
                label = result.handedness[i][0].category_name  # "Left" or "Right"
                hands.append(HandResult(landmarks=landmarks, handedness=label))
        return hands

    def close(self):
        """Release MediaPipe resources."""
        self._landmarker.close()
