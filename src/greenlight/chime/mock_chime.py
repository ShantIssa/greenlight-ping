"""Mock chime backend for testing — records play events."""

from __future__ import annotations


class MockChime:
    """Records how many times the chime was played, for assertions."""

    def __init__(self) -> None:
        self.play_count: int = 0
        self._loaded = False

    def load(self, path: str) -> None:
        self._loaded = True

    def play(self) -> None:
        if not self._loaded:
            raise RuntimeError("No sound loaded — call load() first")
        self.play_count += 1
