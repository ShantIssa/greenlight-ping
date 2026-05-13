"""Detector backends — hardware abstraction for traffic light detection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np


@dataclass
class Detection:
    """A single detected traffic light."""

    label: str  # "green", "red", "yellow"
    confidence: float
    box: tuple[int, int, int, int]  # x1, y1, x2, y2


class DetectorBackend(Protocol):
    """Interface every detector backend must satisfy."""

    def load(self) -> None: ...
    def detect(self, frame: np.ndarray) -> list[Detection]: ...


def get_detector(backend: str, model_path: str | None = None, confidence: float = 0.35) -> DetectorBackend:
    """Factory: return the requested detector backend."""
    if backend == "yolo":
        from .yolo_detector import YOLODetector
        return YOLODetector(model_path=model_path, confidence=confidence)
    if backend == "hailo":
        from .hailo_detector import HailoDetector
        return HailoDetector(model_path=model_path, confidence=confidence)
    if backend == "mock":
        from .mock_detector import MockDetector
        return MockDetector()
    raise ValueError(f"Unknown detector backend: {backend!r}")
