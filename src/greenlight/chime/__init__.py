"""Chime backends — hardware abstraction for audio playback."""

from __future__ import annotations

from typing import Protocol


class ChimeBackend(Protocol):
    """Interface every chime backend must satisfy."""

    def load(self, path: str) -> None: ...
    def play(self) -> None: ...


def get_chime(backend: str) -> ChimeBackend:
    """Factory: return the requested chime backend."""
    if backend == "pygame":
        from .pygame_chime import PygameChime
        return PygameChime()
    if backend == "aplay":
        from .aplay_chime import AplayChime
        return AplayChime()
    if backend == "mock":
        from .mock_chime import MockChime
        return MockChime()
    raise ValueError(f"Unknown chime backend: {backend!r}")
