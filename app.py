"""Entry point: route the microphone through a voice filter into BlackHole.

Examples:
  uv run app.py                # interactive menu
  uv run app.py --preset 1     # start with Chipmunk loaded
  uv run app.py --list         # show audio devices and exit
"""
import argparse

import sounddevice as sd

from audio.devices import find_input, find_output, list_devices
from audio.engine import AudioEngine
from config import Config
from presets import PRESETS, build_chain
from ui.controls import run_controls


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Real-time fun voice filter for BlackHole.")
    parser.add_argument(
        "--preset",
        "-p",
        metavar="KEY",
        choices=list(PRESETS),
        help="Start with this preset loaded (keys: " + ", ".join(PRESETS) + ").",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available audio devices and exit.",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    config = Config()

    if args.list:
        print(list_devices())
        return 0

    try:
        input_device = find_input(config.input_device_name)
        output_device = find_output(config.output_device_name)
    except RuntimeError as error:
        print(f"Error: {error}")
        return 1

    print(f"Microphone : {sd.query_devices(input_device)['name']}")
    print(f"Output     : {sd.query_devices(output_device)['name']}")
    print()
    print("Point your call app's microphone at 'BlackHole 2ch'.")

    engine = AudioEngine(config, input_device, output_device)
    engine.start()
    try:
        if args.preset:
            chain = build_chain(args.preset, config.samplerate)
            engine.set_chain(chain)
            print(f"Starting preset: {chain.name}\n")
        run_controls(engine)
    finally:
        engine.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
