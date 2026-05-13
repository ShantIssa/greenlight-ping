"""Tests for the GreenLight pipeline using mock backends."""

from __future__ import annotations

import time

import numpy as np
import pytest

from greenlight.camera.mock_cam import MockCamera
from greenlight.chime.mock_chime import MockChime
from greenlight.detector import Detection
from greenlight.detector.mock_detector import MockDetector
from greenlight.pipeline import Pipeline


def _green(conf: float = 0.9) -> Detection:
    return Detection(label="green", confidence=conf, box=(100, 100, 200, 200))


def _red(conf: float = 0.9) -> Detection:
    return Detection(label="red", confidence=conf, box=(100, 100, 200, 200))


# ─── Test 1: Chime fires after N consecutive green detections ───


def test_chime_after_confirmation():
    """Chime should play once the confirmation threshold is met."""
    seq = [[_green()]] * 5  # 5 consecutive green frames
    camera = MockCamera(num_frames=5)
    detector = MockDetector(sequence=seq)
    chime = MockChime()

    camera.open()
    detector.load()
    chime.load("dummy.wav")

    pipe = Pipeline(camera, detector, chime, confirmation_frames=3, cooldown_seconds=0)
    stats = pipe.run()

    assert chime.play_count == 1
    assert stats.chimes_played == 1


# ─── Test 2: No chime when green streak is too short ───


def test_no_chime_below_threshold():
    """Chime should NOT play if green streak is below confirmation_frames."""
    seq = [[_green()], [_green()], [_red()], [_green()]]
    camera = MockCamera(num_frames=4)
    detector = MockDetector(sequence=seq)
    chime = MockChime()

    camera.open()
    detector.load()
    chime.load("dummy.wav")

    pipe = Pipeline(camera, detector, chime, confirmation_frames=3, cooldown_seconds=0)
    pipe.run()

    assert chime.play_count == 0


# ─── Test 3: Streak resets on non-green frame ───


def test_streak_resets_on_red():
    """A red frame should reset the green streak counter."""
    seq = [[_green()], [_green()], [_red()], [_green()], [_green()], [_green()]]
    camera = MockCamera(num_frames=6)
    detector = MockDetector(sequence=seq)
    chime = MockChime()

    camera.open()
    detector.load()
    chime.load("dummy.wav")

    pipe = Pipeline(camera, detector, chime, confirmation_frames=3, cooldown_seconds=0)
    pipe.run()

    # The first streak (2) is broken by red; second streak (3) triggers chime
    assert chime.play_count == 1


# ─── Test 4: Cooldown prevents rapid chimes ───


def test_cooldown_prevents_double_chime():
    """After a chime plays, the cooldown should prevent an immediate second chime."""
    seq = [[_green()]] * 10  # 10 consecutive greens
    camera = MockCamera(num_frames=10)
    detector = MockDetector(sequence=seq)
    chime = MockChime()

    camera.open()
    detector.load()
    chime.load("dummy.wav")

    pipe = Pipeline(camera, detector, chime, confirmation_frames=3, cooldown_seconds=999)
    pipe.run()

    # Only one chime despite many greens, because cooldown is very long
    assert chime.play_count == 1


# ─── Test 5: Empty detections don't crash ───


def test_no_detections():
    """Pipeline should handle frames with zero detections gracefully."""
    camera = MockCamera(num_frames=5)
    detector = MockDetector(sequence=[[] for _ in range(5)])
    chime = MockChime()

    camera.open()
    detector.load()
    chime.load("dummy.wav")

    pipe = Pipeline(camera, detector, chime, confirmation_frames=3, cooldown_seconds=0)
    stats = pipe.run()

    assert stats.frames_processed == 5
    assert chime.play_count == 0


# ─── Test 6: Stats are correctly accumulated ───


def test_stats_tracking():
    """Pipeline stats should accurately count frames and green detections."""
    seq = [[_green()], [], [_green()], [_red()], [_green()]]
    camera = MockCamera(num_frames=5)
    detector = MockDetector(sequence=seq)
    chime = MockChime()

    camera.open()
    detector.load()
    chime.load("dummy.wav")

    pipe = Pipeline(camera, detector, chime, confirmation_frames=10, cooldown_seconds=0)
    stats = pipe.run()

    assert stats.frames_processed == 5
    assert stats.green_detections == 3
    assert stats.chimes_played == 0


# ─── Test 7: Mock camera exhaustion ───


def test_camera_exhaustion():
    """Pipeline should stop cleanly when the camera runs out of frames."""
    camera = MockCamera(num_frames=2)
    detector = MockDetector(sequence=[[_green()], [_green()]])
    chime = MockChime()

    camera.open()
    detector.load()
    chime.load("dummy.wav")

    pipe = Pipeline(camera, detector, chime, confirmation_frames=5, cooldown_seconds=0)
    stats = pipe.run()

    assert stats.frames_processed == 2
    assert chime.play_count == 0  # not enough frames to confirm
