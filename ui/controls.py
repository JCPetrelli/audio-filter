"""Interactive keyboard controls for switching voice presets."""
from audio.devices import list_devices
from audio.engine import AudioEngine
from presets import PRESETS, build_chain


def _menu() -> str:
    presets = [f"  {key}  {preset.name}" for key, preset in PRESETS.items()]
    return "\n".join([
        "",
        "Voice presets: type a key, then press Enter.",
        *presets,
        "  l  list audio devices",
        "  q  quit",
        "",
    ])


def run_controls(engine: AudioEngine) -> None:
    """Read commands from stdin until the user quits.

    The audio runs in its own thread, so waiting for input here does not
    interrupt the stream.
    """
    print(_menu())
    while True:
        try:
            command = input("voice> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if command in ("q", "quit", "exit"):
            break
        if command in PRESETS:
            chain = build_chain(command, engine.samplerate)
            engine.set_chain(chain)
            print(f"  -> {chain.name}")
        elif command == "l":
            print(list_devices())
        elif command:
            print(f"  unknown command: {command!r} (type a preset key, l, or q)")
        _print_problems(engine)
    _print_problems(engine)


def _print_problems(engine: AudioEngine) -> None:
    for problem in engine.take_problems():
        print(f"  warning: {problem}")
