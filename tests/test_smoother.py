"""Tests for One Euro Filter smoother."""

import pytest

from gesturex.core.smoother import OneEuroFilter, Smoother


class TestOneEuroFilter:
    def test_first_call_passthrough(self):
        f = OneEuroFilter()
        result = f(100.0, t=0.0)
        assert result == 100.0

    def test_convergence(self):
        f = OneEuroFilter(min_cutoff=1.0, beta=0.0)
        f(0.0, t=0.0)
        # Feed constant value, should converge
        for i in range(1, 100):
            result = f(50.0, t=i * 0.033)
        assert abs(result - 50.0) < 1.0

    def test_noise_reduction(self):
        f = OneEuroFilter(min_cutoff=1.0, beta=0.0)
        import random
        random.seed(42)
        base = 100.0
        results = []
        for i in range(200):
            noisy = base + random.gauss(0, 5)
            results.append(f(noisy, t=i * 0.033))
        # Last values should be closer to base than raw noise
        last_10 = results[-10:]
        avg_error = sum(abs(v - base) for v in last_10) / 10
        assert avg_error < 5.0

    def test_reset(self):
        f = OneEuroFilter()
        f(50.0, t=0.0)
        f(60.0, t=0.033)
        f.reset()
        result = f(100.0, t=1.0)
        assert result == 100.0  # First call after reset = passthrough


class TestSmoother:
    def test_smooth_returns_tuple(self):
        s = Smoother()
        result = s.smooth(100.0, 200.0)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_first_call_passthrough(self):
        s = Smoother()
        x, y = s.smooth(100.0, 200.0)
        assert x == 100.0
        assert y == 200.0

    def test_reset(self):
        s = Smoother()
        s.smooth(100.0, 200.0)
        s.smooth(110.0, 210.0)
        s.reset()
        x, y = s.smooth(500.0, 600.0)
        assert x == 500.0
        assert y == 600.0
