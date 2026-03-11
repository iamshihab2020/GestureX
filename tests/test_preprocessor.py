"""Tests for CLAHE preprocessor."""

import numpy as np
import pytest

from gesturex.core.preprocessor import Preprocessor


@pytest.fixture
def preprocessor():
    return Preprocessor()


def test_output_shape_preserved(preprocessor):
    frame = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
    result = preprocessor.process(frame)
    assert result.shape == frame.shape


def test_output_dtype_uint8(preprocessor):
    frame = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
    result = preprocessor.process(frame)
    assert result.dtype == np.uint8


def test_handles_dark_frame(preprocessor):
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    result = preprocessor.process(frame)
    assert result.shape == (480, 640, 3)


def test_handles_bright_frame(preprocessor):
    frame = np.full((480, 640, 3), 255, dtype=np.uint8)
    result = preprocessor.process(frame)
    assert result.shape == (480, 640, 3)


def test_different_sizes(preprocessor):
    for h, w in [(240, 320), (720, 1280)]:
        frame = np.random.randint(0, 256, (h, w, 3), dtype=np.uint8)
        result = preprocessor.process(frame)
        assert result.shape == (h, w, 3)
