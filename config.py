"""Configuration for the audio filter."""
from dataclasses import dataclass


@dataclass
class Config:
    """Runtime settings for the audio engine.

    A smaller blocksize lowers latency but raises CPU load; 256 samples at
    48 kHz is roughly 5 ms per block, comfortable for live calls.
    """

    samplerate: int = 48000
    blocksize: int = 256
    # Substring used to locate the BlackHole virtual device for output.
    output_device_name: str = "BlackHole"
    # None -> use the system default input (your real microphone).
    input_device_name: str | None = None
