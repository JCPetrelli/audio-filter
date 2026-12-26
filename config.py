"""Configuration for the audio filter."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    """Runtime settings for the audio engine.

    A smaller blocksize lowers latency but raises CPU load; 256 samples at
    48 kHz is about 5 ms per block. The devices add their own buffers on top:
    `latency` asks for the smallest ("low") or the safest ("high") ones.
    """

    samplerate: int = 48000
    blocksize: int = 256
    latency: str = "low"
    # Substring used to locate the virtual device for output.
    output_device_name: str = "BlackHole"
    # None -> use the system default input (your real microphone).
    input_device_name: str | None = None
