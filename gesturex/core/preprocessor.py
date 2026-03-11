"""CLAHE preprocessing for lighting robustness."""

import cv2  # type: ignore
import numpy as np


class Preprocessor:
    """Applies CLAHE to the L channel in LAB color space."""

    def __init__(self, clip_limit: float = 2.0, tile_grid_size: tuple = (8, 8)):
        self._clahe = cv2.createCLAHE(
            clipLimit=clip_limit, tileGridSize=tile_grid_size
        )

    def process(self, frame: np.ndarray) -> np.ndarray:
        """Apply CLAHE to a BGR frame and return the enhanced BGR frame."""
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l_channel, a_channel, b_channel = cv2.split(lab)
        l_channel = self._clahe.apply(l_channel)
        enhanced = cv2.merge([l_channel, a_channel, b_channel])
        return cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
