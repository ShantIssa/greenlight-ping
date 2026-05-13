"""PiCamera2 backend — Raspberry Pi CSI camera."""

from __future__ import annotations

import numpy as np


class PiCamera2Camera:
    """Capture frames from a Raspberry Pi CSI camera via picamera2."""

    def __init__(self) -> None:
        self._picam = None

    def open(self) -> None:
        from picamera2 import Picamera2  # type: ignore[import-untyped]

        self._picam = Picamera2()
        self._picam.configure(self._picam.create_still_configuration())
        self._picam.start()

    def read(self) -> np.ndarray | None:
        if self._picam is None:
            return None
        return self._picam.capture_array()

    def close(self) -> None:
        if self._picam is not None:
            self._picam.stop()
            self._picam.close()
            self._picam = None

    @property
    def is_open(self) -> bool:
        return self._picam is not None
