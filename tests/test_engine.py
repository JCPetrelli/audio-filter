"""The audio callback, tested without opening an audio device."""
import numpy as np
import pytest

import audio.engine
from audio.engine import AudioEngine
from config import Config
from effects.base import Chain, Effect


class Gain(Effect):
    def process(self, x):
        return x * 10


class Broken(Effect):
    def process(self, x):
        raise ValueError("boom")


@pytest.fixture
def make_engine(monkeypatch):
    monkeypatch.setattr(audio.engine.sd, "Stream", lambda **_kwargs: None)
    return lambda *effects: AudioEngine(Config(), 0, 1, Chain("Test", effects))


def run_callback(engine, level=0.5, status=None):
    outdata = np.zeros((256, 2), dtype=np.float32)
    engine._callback(np.full((256, 1), level, dtype=np.float32), outdata, 256, None, status)
    return outdata


def test_output_is_clipped_on_both_channels(make_engine):
    np.testing.assert_array_equal(run_callback(make_engine(Gain(48000))), 1.0)


def test_new_chain_is_used_on_the_next_block(make_engine):
    engine = make_engine(Gain(48000))
    engine.set_chain(Chain("Clean"))
    np.testing.assert_array_equal(run_callback(engine), 0.5)


def test_broken_effect_passes_the_voice_and_is_reported_once(make_engine):
    engine = make_engine(Broken(48000))
    np.testing.assert_array_equal(run_callback(engine), 0.5)
    assert "boom" in engine.take_problems()[0]
    assert engine.take_problems() == []


def test_dropouts_are_counted(make_engine):
    engine = make_engine()
    run_callback(engine, status="input overflow")
    run_callback(engine, status="input overflow")
    assert engine.take_problems()[0].startswith("2 audio dropouts")
