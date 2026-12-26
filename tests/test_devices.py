"""Device selection, tested against a fake device list."""
from types import SimpleNamespace

import pytest

import audio.devices
from audio.devices import DeviceError, find_devices

DEVICES = [
    {"name": "Built-in Microphone", "max_input_channels": 1, "max_output_channels": 0},
    {"name": "Speakers", "max_input_channels": 0, "max_output_channels": 2},
    {"name": "BlackHole 2ch", "max_input_channels": 2, "max_output_channels": 2},
]


@pytest.fixture
def default_input(monkeypatch):
    def query_devices(index=None):
        return DEVICES if index is None else DEVICES[index]

    def set_default(index):
        fake = SimpleNamespace(
            query_devices=query_devices, default=SimpleNamespace(device=(index, 1))
        )
        monkeypatch.setattr(audio.devices, "sd", fake)

    return set_default


def test_default_microphone_and_blackhole(default_input):
    default_input(0)
    assert find_devices(None, "blackhole") == (0, 2)


def test_blackhole_as_microphone_is_refused(default_input):
    default_input(2)
    with pytest.raises(DeviceError, match="hear itself"):
        find_devices(None, "BlackHole")


def test_missing_devices_are_reported(default_input):
    default_input(-1)
    with pytest.raises(DeviceError, match="No default microphone"):
        find_devices(None, "BlackHole")
    with pytest.raises(DeviceError, match="No output device matching 'Loopback'"):
        find_devices(None, "Loopback")
