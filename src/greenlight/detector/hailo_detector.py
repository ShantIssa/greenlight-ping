"""Hailo NPU detector backend — Raspberry Pi AI Kit."""

from __future__ import annotations

import numpy as np

from . import Detection


class HailoDetector:
    """Detect traffic lights using a Hailo-8L NPU (stub for future implementation)."""

    def __init__(self, model_path: str | None = None, confidence: float = 0.35) -> None:
        self._model_path = model_path
        self._confidence = confidence

    def load(self) -> None:
        raise NotImplementedError(
            "Hailo NPU backend requires hailort and a compiled .hef model. "
            "Run on a Raspberry Pi with the AI Kit installed."
        )

    def detect(self, frame: np.ndarray) -> list[Detection]:
        raise NotImplementedError("Hailo backend not yet implemented.")
