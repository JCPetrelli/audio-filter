"""Real-time audio engine: streams mic input through an effect chain to output."""
import numpy as np
import sounddevice as sd

from effects.base import Chain


class AudioEngine:
    """A duplex audio stream that applies a swappable effect chain in real time.

    The microphone is read as mono and written to both output channels so the
    virtual device (BlackHole) receives a normal stereo signal.
    """

    def __init__(self, config, input_device: int, output_device: int):
        self.config = config
        self.input_device = input_device
        self.output_device = output_device
        self.chain = Chain("Clean", [])
        self._stream = None

    def set_chain(self, chain: Chain) -> None:
        """Swap the active effect chain.

        Reassigning the reference is atomic under the GIL, so the audio
        callback always sees either the old or the new chain, never a mix.
        """
        self.chain = chain

    def _callback(self, indata, outdata, frames, time, status):
        mono = indata[:, 0]
        try:
            processed = self.chain.process(mono)
        except Exception:
            # Never let an effect bug kill the stream mid-call: fall back to dry.
            processed = mono
        processed = np.clip(processed, -1.0, 1.0)
        outdata[:, 0] = processed
        outdata[:, 1] = processed

    def start(self) -> None:
        self._stream = sd.Stream(
            samplerate=self.config.samplerate,
            blocksize=self.config.blocksize,
            dtype="float32",
            device=(self.input_device, self.output_device),
            channels=(1, 2),
            callback=self._callback,
        )
        self._stream.start()

    def stop(self) -> None:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
