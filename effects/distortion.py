"""Distortion and old-radio effects."""
import numpy as np
from scipy import signal

from effects.base import Effect


class Distortion(Effect):
    """Soft-clipping overdrive via tanh saturation.

    Output is normalised by tanh(drive) so a higher drive adds grit without
    exceeding full scale.
    """

    def __init__(self, samplerate: int, drive: float = 8.0):
        super().__init__(samplerate)
        self.drive = drive

    def process(self, x: np.ndarray) -> np.ndarray:
        return (np.tanh(self.drive * x) / np.tanh(self.drive)).astype(np.float32)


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
        self.drive = drive
        self._sos = signal.butter(
            4, [low_hz, high_hz], btype="bandpass", fs=samplerate, output="sos"
        )
        # Filter memory carried between blocks so the stream stays continuous.
        self._state = np.zeros((len(self._sos), 2))

    def process(self, x: np.ndarray) -> np.ndarray:
        filtered, self._state = signal.sosfilt(self._sos, x, zi=self._state)
        return np.tanh(self.drive * filtered).astype(np.float32)
