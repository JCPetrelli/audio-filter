"""Real-time audio engine: streams mic input through an effect chain to output."""
import numpy as np
import sounddevice as sd

from config import Config
from effects.base import Chain


class AudioEngine:
    """A duplex audio stream that applies a swappable effect chain in real time.

    The microphone is read as mono and written to both output channels so the
    virtual device (BlackHole) receives a normal stereo signal. Use it as a
    context manager: the stream runs inside the `with` block.
    """

    def __init__(self, config: Config, input_device: int, output_device: int, chain: Chain):
        self.samplerate = config.samplerate
        self._chain = chain
        self._dropouts = 0
        self._error: Exception | None = None
        self._stream = sd.Stream(
            samplerate=config.samplerate,
            blocksize=config.blocksize,
            latency=config.latency,
            dtype="float32",
            device=(input_device, output_device),
            channels=(1, 2),
            callback=self._callback,
        )

    def __enter__(self) -> "AudioEngine":
        self._stream.start()
        return self

    def __exit__(self, *_exc_info) -> None:
        self._stream.close()

    @property
    def latency_ms(self) -> float:
        """Input plus output latency reported by the stream, without the effects."""
        return sum(self._stream.latency) * 1000.0

    def set_chain(self, chain: Chain) -> None:
        """Swap the active effect chain; the next audio block uses it."""
        self._chain = chain

    def take_problems(self) -> list[str]:
        """Describe what went wrong in the audio thread since the last call."""
        problems = []
        dropouts, self._dropouts = self._dropouts, 0
        error, self._error = self._error, None
        if dropouts:
            problems.append(f"{dropouts} audio dropouts (raise `blocksize` in config.py)")
        if error is not None:
            problems.append(f"effect failed, your unfiltered voice went out: {error!r}")
        return problems

    def _callback(self, indata, outdata, _frames, _time, status) -> None:
        # Printing here could stall the audio, so problems are only recorded.
        if status:
            self._dropouts += 1
        dry = indata[:, 0]
        try:
            wet = self._chain.process(dry)
        except Exception as error:
            # An effect bug must not end the stream in the middle of a call.
            self._error = error
            wet = dry
        outdata[:] = np.clip(wet, -1.0, 1.0)[:, np.newaxis]
