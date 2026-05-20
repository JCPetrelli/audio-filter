"""Real-time pitch shifter using a dual-grain delay line."""
import numpy as np

from effects.base import Effect


class PitchShift(Effect):
    """Shift pitch by a fixed number of semitones without changing tempo.

    Two overlapping grains are read from a delay line at a modulated rate and
    crossfaded with Hann windows (their weights sum to 1, giving a constant
    amplitude). This streams on blocks of any size with low latency.
    """

    def __init__(self, samplerate: int, semitones: float = 0.0, grain_ms: float = 50.0):
        super().__init__(samplerate)
        self.ratio = 2.0 ** (semitones / 12.0)
        self.window = max(1, int(grain_ms / 1000.0 * samplerate))
        # Ring buffer must hold the grain window plus one full block of headroom.
        self.bufsize = self.window + 8192
        self.buf = np.zeros(self.bufsize, dtype=np.float32)
        self.write = 0
        self.phase = 0.0

    def process(self, x: np.ndarray) -> np.ndarray:
        n = len(x)
        if n == 0:
            return x
        window = self.window
        bufsize = self.bufsize
        buf = self.buf

        # Store this block in the ring buffer.
        offsets = np.arange(n)
        buf[(self.write + offsets) % bufsize] = x

        # The read pointer drifts at (1 - ratio) samples per sample; expressing
        # that as a phase in [0, 1) lets two grains stay half a window apart.
        step = -(self.ratio - 1.0) / window
        phase1 = (self.phase + step * offsets) % 1.0
        phase2 = (phase1 + 0.5) % 1.0
        self.phase = float((self.phase + step * n) % 1.0)

        write_pos = self.write + offsets
        grain1 = self._read(buf, write_pos - phase1 * window, bufsize)
        grain2 = self._read(buf, write_pos - phase2 * window, bufsize)

        weight1 = 0.5 - 0.5 * np.cos(2.0 * np.pi * phase1)
        weight2 = 0.5 - 0.5 * np.cos(2.0 * np.pi * phase2)
        out = grain1 * weight1 + grain2 * weight2

        self.write = (self.write + n) % bufsize
        return out.astype(np.float32)

    @staticmethod
    def _read(buf: np.ndarray, idx: np.ndarray, bufsize: int) -> np.ndarray:
        """Read fractional ring-buffer indices with linear interpolation."""
        idx = idx % bufsize
        floor = np.floor(idx)
        frac = idx - floor
        i0 = floor.astype(np.int64) % bufsize
        i1 = (i0 + 1) % bufsize
        return buf[i0] * (1.0 - frac) + buf[i1] * frac
