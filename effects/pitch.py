"""Real-time pitch shifter using a dual-grain delay line."""
import numpy as np

from effects.base import Effect


class PitchShift(Effect):
    """Shift pitch by a fixed number of semitones without changing tempo.

    The voice is read back from a short history at a different speed, which
    changes its pitch. The read position would soon run out of history, so it
    sweeps the last `grain_ms` and jumps back. Two readers half a sweep apart
    are crossfaded with Hann windows, and each one is silent when it jumps.

    The delay this adds varies between 0 and `grain_ms`, half of it on average.
    """

    def __init__(self, samplerate: int, semitones: float = 0.0, grain_ms: float = 50.0):
        super().__init__(samplerate)
        self.ratio = 2.0 ** (semitones / 12.0)
        self.window = max(1, int(grain_ms / 1000.0 * samplerate))
        self._history = np.zeros(self.window + 1, dtype=np.float32)
        self._phase = 0.0

    def process(self, x: np.ndarray) -> np.ndarray:
        n = len(x)
        samples = np.concatenate((self._history, x))
        now = len(self._history) + np.arange(n)

        # Phase in [0, 1) is how far back in the window a reader is. Moving it
        # by (1 - ratio) / window per sample makes the reader run at `ratio`.
        step = (1.0 - self.ratio) / self.window
        phase = (self._phase + step * np.arange(n)) % 1.0
        out = self._grain(samples, now, phase) + self._grain(samples, now, (phase + 0.5) % 1.0)

        self._phase = (self._phase + step * n) % 1.0
        self._history = samples[-len(self._history):]
        return out.astype(np.float32)

    def _grain(self, samples: np.ndarray, now: np.ndarray, phase: np.ndarray) -> np.ndarray:
        """Read `samples` at a fractional delay, faded by a Hann window."""
        delayed = np.interp(now - phase * self.window, np.arange(len(samples)), samples)
        return delayed * (0.5 - 0.5 * np.cos(2.0 * np.pi * phase))
