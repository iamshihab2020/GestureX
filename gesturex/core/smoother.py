"""One Euro Filter implementation for cursor smoothing."""

import math
import time


class OneEuroFilter:
    """One Euro Filter — adaptive low-pass filter for noisy signals."""

    def __init__(
        self, min_cutoff: float = 1.0, beta: float = 0.007, d_cutoff: float = 1.0
    ):
        self._min_cutoff = min_cutoff
        self._beta = beta
        self._d_cutoff = d_cutoff
        self._x_prev = None
        self._dx_prev = 0.0
        self._t_prev = None

    def _smoothing_factor(self, t_e: float, cutoff: float) -> float:
        r = 2.0 * math.pi * cutoff * t_e
        return r / (r + 1.0)

    def __call__(self, x: float, t: float | None = None) -> float:
        if t is None:
            t = time.perf_counter()

        if self._x_prev is None:
            self._x_prev = x
            self._t_prev = t
            return x

        t_e = t - self._t_prev  # type: ignore[operator]
        if t_e <= 0:
            t_e = 1e-6

        # Derivative estimation
        a_d = self._smoothing_factor(t_e, self._d_cutoff)
        dx = (x - self._x_prev) / t_e
        dx_hat = a_d * dx + (1.0 - a_d) * self._dx_prev

        # Adaptive cutoff
        cutoff = self._min_cutoff + self._beta * abs(dx_hat)
        a = self._smoothing_factor(t_e, cutoff)
        x_hat = a * x + (1.0 - a) * self._x_prev

        self._x_prev = x_hat
        self._dx_prev = dx_hat
        self._t_prev = t
        return x_hat

    def reset(self):
        """Reset the filter state."""
        self._x_prev = None
        self._dx_prev = 0.0
        self._t_prev = None


class Smoother:
    """Wraps two One Euro Filters for X and Y coordinates."""

    def __init__(
        self, min_cutoff: float = 1.0, beta: float = 0.007, d_cutoff: float = 1.0
    ):
        self._filter_x = OneEuroFilter(min_cutoff, beta, d_cutoff)
        self._filter_y = OneEuroFilter(min_cutoff, beta, d_cutoff)

    def smooth(self, x: float, y: float) -> tuple[float, float]:
        """Smooth a coordinate pair and return the filtered values."""
        t = time.perf_counter()
        return self._filter_x(x, t), self._filter_y(y, t)

    def reset(self):
        """Reset both filters."""
        self._filter_x.reset()
        self._filter_y.reset()
