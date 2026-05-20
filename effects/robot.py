"""Robotic voice via ring modulation."""
import numpy as np

from effects.base import Effect


class Robot(Effect):
    """Multiply the signal by a low-frequency sine carrier (ring modulation).

    A low carrier (~50 Hz) produces a classic metallic robot timbre; higher
    carriers sound more buzzy and alien.
    """

    def __init__(self, samplerate: int, carrier_hz: float = 55.0):
        super().__init__(samplerate)
        self.increment = 2.0 * np.pi * carrier_hz / samplerate
        self.phase = 0.0

    def process(self, x: np.ndarray) -> np.ndarray:
        n = len(x)
        phase = self.phase + self.increment * np.arange(n)
        self.phase = float((self.phase + self.increment * n) % (2.0 * np.pi))
        return (x * np.sin(phase)).astype(np.float32)
