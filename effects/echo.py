"""Echo / reverb-style effect using a feedback delay line."""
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
        self.size = max(1, int(delay_ms / 1000.0 * samplerate))
        self.buf = np.zeros(self.size, dtype=np.float32)
        self.pos = 0
        self.feedback = feedback
        self.mix = mix

    def process(self, x: np.ndarray) -> np.ndarray:
        out = np.empty(len(x), dtype=np.float32)
        buf, pos, size = self.buf, self.pos, self.size
        feedback, mix = self.feedback, self.mix
        # The feedback term is recursive, so this runs sample by sample.
        for i in range(len(x)):
            delayed = buf[pos]
            out[i] = x[i] * (1.0 - mix) + delayed * mix
            buf[pos] = x[i] + delayed * feedback
            pos = (pos + 1) % size
        self.pos = pos
        return out
