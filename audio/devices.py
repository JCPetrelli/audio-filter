"""Discovery of audio input/output devices."""
import sounddevice as sd


def list_devices() -> str:
    """Return a human-readable table of all available audio devices."""
    return str(sd.query_devices())


def find_input(name: str | None) -> int:
    """Return the device index for the microphone.

    Uses the system default input when `name` is None.
    """
    if name is None:
        return int(sd.default.device[0])
    return _find(name, want_input=True)


def find_output(name: str) -> int:
    """Return the device index for the virtual output device (e.g. BlackHole)."""
    return _find(name, want_input=False)


def _find(name: str, want_input: bool) -> int:
    name_lower = name.lower()
    for idx, dev in enumerate(sd.query_devices()):
        channels = dev["max_input_channels"] if want_input else dev["max_output_channels"]
        if name_lower in dev["name"].lower() and channels > 0:
            return idx
    kind = "input" if want_input else "output"
    raise RuntimeError(
        f"No {kind} device matching '{name}' found. "
        f"Run `python app.py --list` to see available devices."
    )
