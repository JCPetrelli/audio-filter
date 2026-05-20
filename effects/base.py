"""Base classes for audio effects and effect chains."""
import numpy as np


class Effect:
    """A single mono audio effect.

    Subclasses override `process` to transform a block of float32 samples.
    Effects may hold state (delay buffers, oscillator phase) between blocks,
    so a fresh instance is built each time a preset is selected.
    """

    def __init__(self, samplerate: int):
        self.samplerate = samplerate

    def process(self, x: np.ndarray) -> np.ndarray:
        """Transform one block of samples and return a block of the same length."""
        return x


class Chain:
    """An ordered list of effects applied one after another."""

    def __init__(self, name: str, effects: list[Effect]):
        self.name = name
        self.effects = effects

    def process(self, x: np.ndarray) -> np.ndarray:
        for effect in self.effects:
            x = effect.process(x)
        return x
