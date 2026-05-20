"""Interactive keyboard controls for switching voice presets."""
from audio.devices import list_devices
from presets import PRESETS, build_chain


def _menu() -> str:
    lines = ["", "Voice presets — type a key then press Enter:"]
    for key, (name, _) in PRESETS.items():
        lines.append(f"  {key}  {name}")
    lines.append("  l  list audio devices")
    lines.append("  q  quit")
    lines.append("")
    return "\n".join(lines)


def run_controls(engine) -> None:
    """Block on stdin, switching the engine's effect chain on each command.

    The audio runs in its own callback thread, so changing presets here takes
    effect immediately without interrupting the stream.
    """
    print(_menu())
    while True:
        try:
            cmd = input("voice> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        if cmd in ("q", "quit", "exit"):
            break
        if cmd == "":
            continue
        if cmd == "l":
            print(list_devices())
            continue
        if cmd in PRESETS:
            chain = build_chain(cmd, engine.config.samplerate)
            engine.set_chain(chain)
            print(f"  -> {chain.name}")
        else:
            print(f"  unknown command: {cmd!r} (type a preset key, l, or q)")
    print("Stopping…")
