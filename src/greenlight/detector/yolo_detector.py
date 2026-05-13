"""YOLOv8 detector backend — runs on CPU (Mac) or CUDA."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import Detection


# COCO class index → traffic light label mapping
# The standard COCO dataset has class 9 = "traffic light"
TRAFFIC_LIGHT_CLASS = 9

# When using a traffic-light-specific model the class names include colours:
GREEN_KEYWORDS = {"green", "go", "green light"}
RED_KEYWORDS = {"red", "stop", "red light"}
YELLOW_KEYWORDS = {"yellow", "amber", "yellow light"}


def _classify_by_colour(frame: np.ndarray, box: tuple[int, int, int, int]) -> str:
    """Simple HSV heuristic to classify the dominant colour inside a bbox."""
    import cv2

    x1, y1, x2, y2 = box
    roi = frame[y1:y2, x1:x2]
    if roi.size == 0:
        return "unknown"

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)

    # Only consider bright, saturated pixels
    mask = (s > 60) & (v > 60)
    if mask.sum() == 0:
        return "unknown"

    hue_vals = h[mask]

    # Count pixels in hue ranges (OpenCV hue is 0-179)
    green_count = int(((hue_vals >= 35) & (hue_vals <= 85)).sum())
    red_count = int(((hue_vals <= 10) | (hue_vals >= 170)).sum())
    yellow_count = int(((hue_vals > 10) & (hue_vals < 35)).sum())

    counts = {"green": green_count, "red": red_count, "yellow": yellow_count}
    best = max(counts, key=counts.get)  # type: ignore[arg-type]
    return best if counts[best] > 0 else "unknown"


class YOLODetector:
    """Detect traffic lights using Ultralytics YOLOv8."""

    def __init__(self, model_path: str | None = None, confidence: float = 0.35) -> None:
        self._model_path = model_path
        self._confidence = confidence
        self._model = None

    def load(self) -> None:
        from ultralytics import YOLO  # type: ignore[import-untyped]

        self._model = YOLO(self._model_path)

    def detect(self, frame: np.ndarray) -> list[Detection]:
        if self._model is None:
            raise RuntimeError("Model not loaded — call load() first")

        results = self._model(frame, conf=self._confidence, verbose=False)
        detections: list[Detection] = []

        for result in results:
            names = result.names  # {0: 'person', 9: 'traffic light', ...}
            for box in result.boxes:
                cls_id = int(box.cls[0])
                cls_name = names.get(cls_id, "").lower()
                conf = float(box.conf[0])
                coords = tuple(int(v) for v in box.xyxy[0].tolist())

                # Check if this is a traffic light
                is_traffic_light = (
                    cls_id == TRAFFIC_LIGHT_CLASS
                    or "traffic" in cls_name
                    or cls_name in GREEN_KEYWORDS | RED_KEYWORDS | YELLOW_KEYWORDS
                )
                if not is_traffic_light:
                    continue

                # Determine colour
                if cls_name in GREEN_KEYWORDS:
                    label = "green"
                elif cls_name in RED_KEYWORDS:
                    label = "red"
                elif cls_name in YELLOW_KEYWORDS:
                    label = "yellow"
                else:
                    # Generic "traffic light" — use colour heuristic
                    label = _classify_by_colour(frame, coords)

                detections.append(Detection(label=label, confidence=conf, box=coords))

        return detections
