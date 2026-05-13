"""ALSA aplay chime backend — lightweight audio on Raspberry Pi."""

from __future__ import annotations

import subprocess


class AplayChime:
    """Play a WAV chime using the Linux aplay command."""

    def __init__(self) -> None:
        self._path: str | None = None

    def load(self, path: str) -> None:
        self._path = path

    def play(self) -> None:
        if self._path is None:
            raise RuntimeError("No sound loaded — call load() first")
        subprocess.Popen(
            ["aplay", "-q", self._path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
