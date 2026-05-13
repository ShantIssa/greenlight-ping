"""Configuration and auto-detection of platform backends."""

from __future__ import annotations

import platform
import sys
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]  # two levels up from src/greenlight
MODEL_DIR = PROJECT_ROOT / "models"
ASSET_DIR = PROJECT_ROOT / "assets"
DEFAULT_MODEL = MODEL_DIR / "yolov8n.pt"
DEFAULT_CHIME = ASSET_DIR / "chime.wav"


def detect_platform() -> str:
    """Return 'mac', 'rpi', or 'unknown'."""
    system = platform.system().lower()
    machine = platform.machine().lower()
    if system == "darwin":
        return "mac"
    if system == "linux" and ("arm" in machine or "aarch64" in machine):
        return "rpi"
    if system == "linux":
        return "linux"
    return "unknown"


@dataclass
class GreenLightConfig:
    """Runtime configuration for the GreenLight pipeline."""

    # Camera
    camera_source: str | int = 0  # 0 = default webcam, or path to video file
    camera_backend: str = "auto"  # "opencv", "picamera2", "mock", or "auto"

    # Detector
    detector_backend: str = "auto"  # "yolo", "hailo", "mock", or "auto"
    model_path: Path = field(default_factory=lambda: DEFAULT_MODEL)
    confidence_threshold: float = 0.35

    # Chime
    chime_backend: str = "auto"  # "pygame", "aplay", "mock", or "auto"
    chime_path: Path = field(default_factory=lambda: DEFAULT_CHIME)

    # Pipeline behaviour
    confirmation_frames: int = 3  # consecutive green detections to confirm
    cooldown_seconds: float = 5.0  # minimum gap between chimes

    # Misc
    debug: bool = False
    log: bool = False
    platform: str = field(default_factory=detect_platform)

    def resolve_backends(self) -> None:
        """Replace 'auto' with concrete backend names based on platform."""
        plat = self.platform

        if self.camera_backend == "auto":
            self.camera_backend = {
                "mac": "opencv",
                "linux": "opencv",
                "rpi": "picamera2",
            }.get(plat, "opencv")

        if self.detector_backend == "auto":
            self.detector_backend = {
                "mac": "yolo",
                "linux": "yolo",
                "rpi": "hailo",
            }.get(plat, "yolo")

        if self.chime_backend == "auto":
            self.chime_backend = {
                "mac": "pygame",
                "linux": "pygame",
                "rpi": "aplay",
            }.get(plat, "pygame")
