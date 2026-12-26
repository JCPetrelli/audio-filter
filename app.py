"""Entry point: route the microphone through a voice filter into BlackHole.

Examples:
  uv run app.py                # start with the clean voice
  uv run app.py --preset 1     # start with Chipmunk loaded
  uv run app.py --list         # show audio devices and exit
"""
import argparse
import sys

import sounddevice as sd

from audio.devices import DeviceError, device_name, find_devices, list_devices
from audio.engine import AudioEngine
from config import Config
from presets import PRESETS, build_chain
from ui.controls import run_controls


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Real-time voice filter for BlackHole.")
    parser.add_argument(
        "--preset",
        "-p",
        metavar="KEY",
        choices=list(PRESETS),
        default="0",
        help="Start with this preset loaded (keys: " + ", ".join(PRESETS) + ").",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available audio devices and exit.",
    )
    return parser.parse_args()


def _run(config: Config, preset: str) -> None:
    input_device, output_device = find_devices(
        config.input_device_name, config.output_device_name
    )
    output_name = device_name(output_device)

    # The preset is loaded before the stream starts, so the unfiltered voice
    # is never sent first.
    chain = build_chain(preset, config.samplerate)
    with AudioEngine(config, input_device, output_device, chain) as engine:
        print(f"Microphone : {device_name(input_device)}")
        print(f"Output     : {output_name}")
        print(f"Latency    : {engine.latency_ms:.0f} ms, plus the effects")
        print(f"Preset     : {chain.name}")
        print(f"\nSelect '{output_name}' as the microphone in your call app.")
        run_controls(engine)


def main() -> int:
    args = _parse_args()
    if args.list:
        print(list_devices())
        return 0
    try:
        _run(Config(), args.preset)
    except (DeviceError, sd.PortAudioError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
