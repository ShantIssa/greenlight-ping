"""Mock camera backend for testing — returns synthetic frames."""

from __future__ import annotations

import numpy as np


class MockCamera:
    """Produces a fixed sequence of blank frames for unit tests."""

    def __init__(self, num_frames: int = 30, shape: tuple[int, ...] = (480, 640, 3)) -> None:
        self._num_frames = num_frames
        self._shape = shape
        self._index = 0
        self._open = False

    def open(self) -> None:
        self._open = True
        self._index = 0

    def read(self) -> np.ndarray | None:
        if not self._open or self._index >= self._num_frames:
            return None
        self._index += 1
        return np.zeros(self._shape, dtype=np.uint8)

    def close(self) -> None:
        self._open = False

    @property
    def is_open(self) -> bool:
        return self._open
