"""Command-line entry point for GreenLight."""

from __future__ import annotations

import argparse
import logging
import sys

from .camera import get_camera
from .chime import get_chime
from .config import GreenLightConfig
from .detector import get_detector
from .pipeline import Pipeline


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="greenlight",
        description="Detect green traffic lights and play a chime.",
    )
    parser.add_argument(
        "--camera",
        default="0",
        help="Camera source: device index (0) or path to video file",
    )
    parser.add_argument("--camera-backend", default="auto")
    parser.add_argument("--detector-backend", default="auto")
    parser.add_argument("--chime-backend", default="auto")
    parser.add_argument("--model", default=None, help="Path to YOLO model weights")
    parser.add_argument("--chime-file", default=None, help="Path to chime WAV")
    parser.add_argument("--confidence", type=float, default=0.35)
    parser.add_argument("--confirm-frames", type=int, default=3)
    parser.add_argument("--cooldown", type=float, default=5.0)
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--log", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    # Logging setup
    level = logging.DEBUG if args.debug else (logging.INFO if args.log else logging.WARNING)
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    cfg = GreenLightConfig(
        camera_source=args.camera if not args.camera.isdigit() else int(args.camera),
        camera_backend=args.camera_backend,
        detector_backend=args.detector_backend,
        chime_backend=args.chime_backend,
        confidence_threshold=args.confidence,
        confirmation_frames=args.confirm_frames,
        cooldown_seconds=args.cooldown,
        debug=args.debug,
        log=args.log,
    )
    if args.model:
        from pathlib import Path
        cfg.model_path = Path(args.model)
    if args.chime_file:
        from pathlib import Path
        cfg.chime_path = Path(args.chime_file)

    cfg.resolve_backends()

    logger = logging.getLogger("greenlight")
    logger.info("Platform: %s", cfg.platform)
    logger.info("Backends: camera=%s  detector=%s  chime=%s", cfg.camera_backend, cfg.detector_backend, cfg.chime_backend)

    # Build components
    camera = get_camera(cfg.camera_backend, cfg.camera_source)
    detector = get_detector(cfg.detector_backend, str(cfg.model_path), cfg.confidence_threshold)
    chime = get_chime(cfg.chime_backend)

    # Initialise
    camera.open()
    detector.load()
    chime.load(str(cfg.chime_path))

    pipeline = Pipeline(
        camera=camera,
        detector=detector,
        chime=chime,
        confirmation_frames=cfg.confirmation_frames,
        cooldown_seconds=cfg.cooldown_seconds,
        debug=cfg.debug,
    )

    try:
        stats = pipeline.run()
    finally:
        camera.close()

    if cfg.log or cfg.debug:
        logger.info("Stats: %s", stats)


if __name__ == "__main__":
    main()
