"""Voice presets: named recipes that build effect chains on demand."""
from collections.abc import Callable
from dataclasses import dataclass

from effects.base import Chain, Effect
from effects.distortion import Distortion, Radio
from effects.echo import Echo
from effects.pitch import PitchShift
from effects.robot import Robot


@dataclass(frozen=True)
class Preset:
    """A display name and a function that builds the effects for a sample rate.

    The effects are built on each selection, so a preset always starts with
    fresh state (empty delay buffers, reset oscillators).
    """

    name: str
    effects: Callable[[int], list[Effect]]


# The key is what the user types to select the preset.
PRESETS = {
    "0": Preset("Clean", lambda sr: []),
    "1": Preset("Chipmunk", lambda sr: [PitchShift(sr, semitones=+7)]),
    "2": Preset("Deep Villain", lambda sr: [PitchShift(sr, semitones=-6)]),
    "3": Preset("Robot", lambda sr: [
        PitchShift(sr, semitones=-2),
        Robot(sr, carrier_hz=55),
    ]),
    "4": Preset("Radio", lambda sr: [Radio(sr), Distortion(sr, drive=4)]),
    "5": Preset("Cave", lambda sr: [
        PitchShift(sr, semitones=-2),
        Echo(sr, delay_ms=320, feedback=0.4, mix=0.45),
    ]),
    "6": Preset("Alien", lambda sr: [
        PitchShift(sr, semitones=+4),
        Robot(sr, carrier_hz=90),
        Echo(sr, delay_ms=160, feedback=0.3, mix=0.35),
    ]),
}


def build_chain(key: str, samplerate: int) -> Chain:
    """Build the effect chain for a preset key."""
    preset = PRESETS[key]
    return Chain(preset.name, preset.effects(samplerate))
