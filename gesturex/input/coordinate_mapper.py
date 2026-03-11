"""Maps camera coordinates to screen coordinates."""

import ctypes


def get_screen_size() -> tuple[int, int]:
    """Get the primary monitor resolution via ctypes."""
    user32 = ctypes.windll.user32
    return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)


class CoordinateMapper:
    """Maps the central active zone of the camera to the full screen."""

    def __init__(
        self,
        screen_w: int | None = None,
        screen_h: int | None = None,
        active_zone_ratio: float = 0.7,
        dead_zone_px: int = 5,
    ):
        if screen_w is None or screen_h is None:
            screen_w, screen_h = get_screen_size()
        self._screen_w = screen_w
        self._screen_h = screen_h
        self._active_zone_ratio = active_zone_ratio
        self._dead_zone_px = dead_zone_px

        # Active zone boundaries in normalized [0, 1] space
        margin = (1.0 - active_zone_ratio) / 2.0
        self._x_min = margin
        self._x_max = 1.0 - margin
        self._y_min = margin
        self._y_max = 1.0 - margin

        self._prev_sx: float | None = None
        self._prev_sy: float | None = None

    def map(self, norm_x: float, norm_y: float) -> tuple[int, int]:
        """Map normalized camera coords to screen coords.

        Args:
            norm_x: Normalized x from MediaPipe (0-1, left-to-right in camera).
            norm_y: Normalized y from MediaPipe (0-1, top-to-bottom).

        Returns:
            (screen_x, screen_y) clamped to screen bounds.
        """
        # Mirror X (camera is mirrored)
        norm_x = 1.0 - norm_x

        # Remap active zone to [0, 1]
        rx = (norm_x - self._x_min) / (self._x_max - self._x_min)
        ry = (norm_y - self._y_min) / (self._y_max - self._y_min)

        # Clamp to [0, 1]
        rx = max(0.0, min(1.0, rx))
        ry = max(0.0, min(1.0, ry))

        # Scale to screen
        sx = rx * (self._screen_w - 1)
        sy = ry * (self._screen_h - 1)

        # Dead zone: don't move if within dead_zone_px of previous position
        if self._prev_sx is not None and self._prev_sy is not None:
            dx = abs(sx - self._prev_sx)
            dy = abs(sy - self._prev_sy)
            if dx < self._dead_zone_px and dy < self._dead_zone_px:
                return int(self._prev_sx), int(self._prev_sy)

        self._prev_sx = sx
        self._prev_sy = sy
        return int(sx), int(sy)

    def reset(self):
        """Reset dead zone tracking."""
        self._prev_sx = None
        self._prev_sy = None
