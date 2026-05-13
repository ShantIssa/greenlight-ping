"""Mock detector backend for testing — returns canned detections."""

from __future__ import annotations

import numpy as np

from . import Detection


class MockDetector:
    """Returns a pre-programmed sequence of detections for testing."""

    def __init__(self, sequence: list[list[Detection]] | None = None) -> None:
        self._sequence = sequence or []
        self._index = 0
        self._loaded = False

    def load(self) -> None:
        self._loaded = True
        self._index = 0

    def detect(self, frame: np.ndarray) -> list[Detection]:
        if not self._loaded:
            raise RuntimeError("Model not loaded — call load() first")
        if self._index >= len(self._sequence):
            return []
        detections = self._sequence[self._index]
        self._index += 1
        return detections
