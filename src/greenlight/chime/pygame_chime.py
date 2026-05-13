"""Pygame chime backend — works on Mac and desktop Linux."""

from __future__ import annotations


class PygameChime:
    """Play a WAV chime through pygame.mixer."""

    def __init__(self) -> None:
        self._sound = None

    def load(self, path: str) -> None:
        import pygame  # type: ignore[import-untyped]

        pygame.mixer.init()
        self._sound = pygame.mixer.Sound(path)

    def play(self) -> None:
        if self._sound is None:
            raise RuntimeError("No sound loaded — call load() first")
        self._sound.play()
