"""Threaded camera capture module."""

import threading
import time
from collections import deque
from queue import Queue

import cv2  # type: ignore
import numpy as np

from gesturex.core.preprocessor import Preprocessor


class CameraModule:
    """Daemon thread that captures frames and pushes to a queue."""

    def __init__(
        self,
        camera_index: int = 0,
        width: int = 640,
        height: int = 480,
        clahe_clip_limit: float = 2.0,
        clahe_tile_grid_size: tuple = (8, 8),
    ):
        self._camera_index = camera_index
        self._width = width
        self._height = height
        self._preprocessor = Preprocessor(clahe_clip_limit, clahe_tile_grid_size)
        self._frame_queue: Queue = Queue(maxsize=1)  # type: ignore
        self._running = False
        self._thread: threading.Thread | None = None
        self._fps_times: deque = deque(maxlen=30)  # type: ignore
        self._fps: float = 0.0

    @property
    def fps(self) -> float:
        return self._fps

    def start(self):
        """Start the capture thread."""
        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the capture thread."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2.0)

    def get_frame(self, timeout: float = 1.0) -> np.ndarray | None:  # type: ignore
        """Get the latest frame, blocking up to timeout seconds."""
        try:
            return self._frame_queue.get(timeout=timeout)
        except Exception:
            return None

    def _capture_loop(self):
        cap = cv2.VideoCapture(self._camera_index, cv2.CAP_DSHOW)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)

        try:
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        except Exception:
            pass

        try:
            while self._running:
                ret, frame = cap.read()
                if not ret:
                    continue

                frame = self._preprocessor.process(frame)
                frame.flags.writeable = False

                # Drop stale frame
                if self._frame_queue.full():
                    try:
                        self._frame_queue.get_nowait()
                    except Exception:
                        pass
                self._frame_queue.put(frame)

                # FPS tracking
                now = time.perf_counter()
                self._fps_times.append(now)
                if len(self._fps_times) >= 2:
                    elapsed = self._fps_times[-1] - self._fps_times[0]
                    if elapsed > 0:
                        self._fps = (len(self._fps_times) - 1) / elapsed
        finally:
            cap.release()
