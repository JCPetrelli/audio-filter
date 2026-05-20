"""Distortion and old-radio effects."""
import numpy as np
from scipy import signal

from effects.base import Effect


class Distortion(Effect):
    """Soft-clipping overdrive via tanh saturation.

    Output is normalised by tanh(drive) so a higher drive adds grit without
    runaway loudness.
    """

    def __init__(self, samplerate: int, drive: float = 8.0):
        super().__init__(samplerate)
        self.drive = drive
        self._norm = float(np.tanh(drive))

    def process(self, x: np.ndarray) -> np.ndarray:
        return (np.tanh(self.drive * x) / self._norm).astype(np.float32)


class Radio(Effect):
    """Tinny walkie-talkie sound: a band-pass filter plus mild saturation."""

    def __init__(
        self,
        samplerate: int,
        low_hz: float = 400.0,
        high_hz: float = 2800.0,
        drive: float = 6.0,
    ):
        super().__init__(samplerate)
        self.b, self.a = signal.butter(
            4, [low_hz, high_hz], btype="band", fs=samplerate
        )
        # Filter memory carried between blocks so the stream stays continuous.
        self.zi = np.zeros(max(len(self.a), len(self.b)) - 1, dtype=np.float64)
        self.drive = drive

    def process(self, x: np.ndarray) -> np.ndarray:
        filtered, self.zi = signal.lfilter(self.b, self.a, x, zi=self.zi)
        return np.tanh(self.drive * filtered).astype(np.float32)
