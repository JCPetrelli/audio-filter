"""Echo effect using a feedback delay line."""
import numpy as np

from effects.base import Effect


class Echo(Effect):
    """A delay line with feedback, blended with the dry signal.

    The feedback path makes each repeat decay; a short delay with low feedback
    reads as room ambience, a longer delay as a distinct echo. `mix` is a
    dry/wet balance in [0, 1], so the output stays near the input's level.
    """

    def __init__(
        self,
        samplerate: int,
        delay_ms: float = 280.0,
        feedback: float = 0.45,
        mix: float = 0.5,
    ):
        super().__init__(samplerate)
        self.feedback = feedback
        self.mix = mix
        self._line = np.zeros(max(1, int(delay_ms / 1000.0 * samplerate)), dtype=np.float32)
        self._pos = 0

    def process(self, x: np.ndarray) -> np.ndarray:
        out = np.empty(len(x), dtype=np.float32)
        done = 0
        # A run that stops at the end of the delay line never reads a sample
        # it has just written, so each run can be computed as one array.
        while done < len(x):
            count = min(len(x) - done, len(self._line) - self._pos)
            dry = x[done : done + count]
            slot = self._line[self._pos : self._pos + count]
            out[done : done + count] = dry * (1.0 - self.mix) + slot * self.mix
            slot[:] = dry + slot * self.feedback
            self._pos = (self._pos + count) % len(self._line)
            done += count
        return out
