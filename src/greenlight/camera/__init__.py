"""Camera backends — hardware abstraction for frame capture."""

from __future__ import annotations

from typing import Protocol

import numpy as np


class CameraBackend(Protocol):
    """Interface every camera backend must satisfy."""

    def open(self) -> None: ...
    def read(self) -> np.ndarray | None: ...
    def close(self) -> None: ...
    @property
    def is_open(self) -> bool: ...


def get_camera(backend: str, source: str | int = 0) -> CameraBackend:
    """Factory: return the requested camera backend."""
    if backend == "opencv":
        from .opencv_cam import OpenCVCamera
        return OpenCVCamera(source)
    if backend == "picamera2":
        from .picamera2_cam import PiCamera2Camera
        return PiCamera2Camera()
    if backend == "mock":
        from .mock_cam import MockCamera
        return MockCamera()
    raise ValueError(f"Unknown camera backend: {backend!r}")
