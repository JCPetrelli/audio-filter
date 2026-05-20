"""Voice presets: named factories that build effect chains on demand.

Each preset is a factory so that selecting it produces effects with fresh
state (empty delay buffers, reset oscillators).
"""
from effects.base import Chain
from effects.distortion import Distortion, Radio
from effects.echo import Echo
from effects.pitch import PitchShift
from effects.robot import Robot

# key -> (display name, factory(samplerate) -> list[Effect])
PRESETS = {
    "0": ("Clean", lambda sr: []),
    "1": ("Chipmunk", lambda sr: [PitchShift(sr, +7.0)]),
    "2": ("Deep Villain", lambda sr: [PitchShift(sr, -6.0)]),
    "3": ("Robot", lambda sr: [PitchShift(sr, -2.0), Robot(sr, 55.0)]),
    "4": ("Radio", lambda sr: [Radio(sr), Distortion(sr, 4.0)]),
    "5": ("Cave", lambda sr: [PitchShift(sr, -2.0), Echo(sr, 320.0, 0.4, 0.45)]),
    "6": (
        "Alien",
        lambda sr: [PitchShift(sr, +4.0), Robot(sr, 90.0), Echo(sr, 160.0, 0.3, 0.35)],
    ),
}


def build_chain(key: str, samplerate: int) -> Chain:
    """Construct the effect chain for a preset key."""
    name, factory = PRESETS[key]
    return Chain(name, factory(samplerate))
