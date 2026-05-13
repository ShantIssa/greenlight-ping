"""Main detection pipeline — wires camera → detector → chime with confirmation logic."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field

from .camera import CameraBackend
from .chime import ChimeBackend
from .detector import DetectorBackend

logger = logging.getLogger("greenlight")


@dataclass
class PipelineStats:
    """Accumulated statistics for a pipeline run."""

    frames_processed: int = 0
    green_detections: int = 0
    chimes_played: int = 0
    detections_log: list[dict] = field(default_factory=list)


class Pipeline:
    """
    Read frames → detect traffic lights → play chime on confirmed green.

    Confirmation logic: the detector must report "green" for
    `confirmation_frames` consecutive frames before a chime fires.
    After a chime, a cooldown period prevents repeated alerts.
    """

    def __init__(
        self,
        camera: CameraBackend,
        detector: DetectorBackend,
        chime: ChimeBackend,
        confirmation_frames: int = 3,
        cooldown_seconds: float = 5.0,
        debug: bool = False,
    ) -> None:
        self.camera = camera
        self.detector = detector
        self.chime = chime
        self.confirmation_frames = confirmation_frames
        self.cooldown_seconds = cooldown_seconds
        self.debug = debug

        self._consecutive_green = 0
        self._last_chime_time: float = 0.0
        self.stats = PipelineStats()

    def run(self) -> PipelineStats:
        """Run the pipeline until the camera is exhausted or interrupted."""
        logger.info("Pipeline starting")
        try:
            while True:
                frame = self.camera.read()
                if frame is None:
                    logger.info("Camera returned None — end of stream")
                    break

                self.stats.frames_processed += 1
                detections = self.detector.detect(frame)

                greens = [d for d in detections if d.label == "green"]

                if greens:
                    self._consecutive_green += 1
                    self.stats.green_detections += 1
                    best = max(greens, key=lambda d: d.confidence)

                    if self.debug:
                        logger.debug(
                            "Frame %d: GREEN (conf=%.2f, streak=%d/%d)",
                            self.stats.frames_processed,
                            best.confidence,
                            self._consecutive_green,
                            self.confirmation_frames,
                        )

                    self.stats.detections_log.append(
                        {
                            "frame": self.stats.frames_processed,
                            "label": "green",
                            "confidence": best.confidence,
                            "box": best.box,
                        }
                    )

                    if self._consecutive_green >= self.confirmation_frames:
                        now = time.monotonic()
                        if now - self._last_chime_time >= self.cooldown_seconds:
                            logger.info(
                                "GREEN CONFIRMED at frame %d — playing chime",
                                self.stats.frames_processed,
                            )
                            self.chime.play()
                            self.stats.chimes_played += 1
                            self._last_chime_time = now
                            self._consecutive_green = 0
                else:
                    self._consecutive_green = 0

        except KeyboardInterrupt:
            logger.info("Interrupted by user")

        logger.info(
            "Pipeline finished — %d frames, %d green detections, %d chimes",
            self.stats.frames_processed,
            self.stats.green_detections,
            self.stats.chimes_played,
        )
        return self.stats
