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
        self._step = 2.0 * np.pi * carrier_hz / samplerate
        self._phase = 0.0

    def process(self, x: np.ndarray) -> np.ndarray:
        phase = self._phase + self._step * np.arange(len(x))
        self._phase = (self._phase + self._step * len(x)) % (2.0 * np.pi)
        return (x * np.sin(phase)).astype(np.float32)
