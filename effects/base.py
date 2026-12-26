"""Base classes for audio effects and effect chains."""
from abc import ABC, abstractmethod
from collections.abc import Sequence

import numpy as np


class Effect(ABC):
    """A single mono audio effect.

    Subclasses implement `process` to transform a block of float32 samples.
    Effects may hold state (delay buffers, oscillator phase) between blocks,
    so a fresh instance is built each time a preset is selected.
    """

    def __init__(self, samplerate: int):
        self.samplerate = samplerate

    @abstractmethod
    def process(self, x: np.ndarray) -> np.ndarray:
        """Return a new block of the same length; never modify `x` in place."""


class Chain:
    """An ordered list of effects applied one after another."""

    def __init__(self, name: str, effects: Sequence[Effect] = ()):
        self.name = name
        self.effects = tuple(effects)

    def process(self, x: np.ndarray) -> np.ndarray:
        for effect in self.effects:
            x = effect.process(x)
        return x
