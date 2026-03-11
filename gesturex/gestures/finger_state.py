"""Finger state detection using PIP joint angles."""

import math
import numpy as np

# Landmark indices: (MCP, PIP, TIP) for each finger
# Thumb uses CMC(1), MCP(2), TIP(4)
FINGER_LANDMARKS = {
    "thumb": (1, 2, 4),
    "index": (5, 6, 8),
    "middle": (9, 10, 12),
    "ring": (13, 14, 16),
    "pinky": (17, 18, 20),
}

FINGER_ORDER = ["thumb", "index", "middle", "ring", "pinky"]

# Angle thresholds (degrees) — above this means extended
EXTENDED_THRESHOLD = 140.0
THUMB_EXTENDED_THRESHOLD = 130.0


def _angle_between(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """Calculate angle at point b formed by vectors ba and bc, in degrees."""
    ba = a - b
    bc = c - b
    cosine = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-8)
    cosine = np.clip(cosine, -1.0, 1.0)
    return math.degrees(math.acos(cosine))


def get_finger_states(landmarks) -> list[bool]:
    """Determine which fingers are extended using PIP joint angles.

    Args:
        landmarks: MediaPipe hand landmarks (21 landmarks with x, y, z).

    Returns:
        List of 5 bools: [thumb, index, middle, ring, pinky].
        True = extended, False = bent.
    """
    states = []
    for finger_name in FINGER_ORDER:
        mcp_idx, pip_idx, tip_idx = FINGER_LANDMARKS[finger_name]
        mcp = np.array([landmarks[mcp_idx].x, landmarks[mcp_idx].y, landmarks[mcp_idx].z])
        pip = np.array([landmarks[pip_idx].x, landmarks[pip_idx].y, landmarks[pip_idx].z])
        tip = np.array([landmarks[tip_idx].x, landmarks[tip_idx].y, landmarks[tip_idx].z])

        angle = _angle_between(mcp, pip, tip)
        threshold = (
            THUMB_EXTENDED_THRESHOLD if finger_name == "thumb" else EXTENDED_THRESHOLD
        )
        states.append(angle > threshold)
    return states
