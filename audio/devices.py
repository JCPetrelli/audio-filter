"""Discovery of audio input/output devices."""
import sounddevice as sd


class DeviceError(RuntimeError):
    """The microphone or the virtual output device cannot be used."""


def list_devices() -> str:
    """Return a human-readable table of all available audio devices."""
    return str(sd.query_devices())


def device_name(index: int) -> str:
    return sd.query_devices(index)["name"]


def find_devices(input_name: str | None, output_name: str) -> tuple[int, int]:
    """Return the (microphone, virtual output) device indexes.

    Uses the system default microphone when `input_name` is None.
    """
    output_device = _find(output_name, "output")
    input_device = _default_input() if input_name is None else _find(input_name, "input")
    if input_device == output_device:
        raise DeviceError(
            f"'{device_name(input_device)}' is both the microphone and the output, "
            "so the filter would hear itself. Select your real microphone in "
            "System Settings → Sound → Input."
        )
    return input_device, output_device


def _default_input() -> int:
    index = int(sd.default.device[0])
    if index < 0:
        raise DeviceError("No default microphone. Select one in System Settings → Sound → Input.")
    return index


def _find(name: str, kind: str) -> int:
    """Return the first device whose name contains `name` and has `kind` channels."""
    for index, device in enumerate(sd.query_devices()):
        if name.lower() in device["name"].lower() and device[f"max_{kind}_channels"] > 0:
            return index
    raise DeviceError(
        f"No {kind} device matching '{name}' found. Run `just devices` to see the available devices."
    )
