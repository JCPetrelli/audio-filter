"""Effects must be continuous across blocks and do what their names say."""
import numpy as np
import pytest

from effects.echo import Echo
from effects.pitch import PitchShift
from presets import PRESETS, build_chain

SAMPLERATE = 48000


def run_in_blocks(processor, x, blocksize):
    blocks = [processor.process(x[i : i + blocksize]) for i in range(0, len(x), blocksize)]
    return np.concatenate(blocks)


@pytest.fixture
def noise():
    return np.random.default_rng(0).uniform(-0.5, 0.5, SAMPLERATE).astype(np.float32)


@pytest.mark.parametrize("key", PRESETS)
@pytest.mark.parametrize("blocksize", [1000, 20000])
def test_block_size_does_not_change_the_sound(key, blocksize, noise):
    expected = run_in_blocks(build_chain(key, SAMPLERATE), noise, 256)
    actual = run_in_blocks(build_chain(key, SAMPLERATE), noise, blocksize)
    np.testing.assert_allclose(actual, expected, atol=1e-5)


@pytest.mark.parametrize("key", PRESETS)
def test_presets_keep_shape_type_and_input(key, noise):
    block = noise[:256].copy()
    out = build_chain(key, SAMPLERATE).process(block)
    assert out.shape == block.shape
    assert out.dtype == np.float32
    np.testing.assert_array_equal(block, noise[:256])


@pytest.mark.parametrize("semitones", [-6, 7, 12])
def test_pitch_shift_moves_a_tone(semitones):
    tone = np.sin(2 * np.pi * 440 * np.arange(SAMPLERATE * 2) / SAMPLERATE).astype(np.float32)
    out = run_in_blocks(PitchShift(SAMPLERATE, semitones), tone, 256)[SAMPLERATE:]
    spectrum = np.abs(np.fft.rfft(out * np.hanning(len(out)))) ** 2
    centre = (np.arange(len(spectrum)) * spectrum).sum() / spectrum.sum()
    assert centre == pytest.approx(440 * 2 ** (semitones / 12), rel=0.03)


def test_echo_repeats_decay():
    impulse = np.zeros(400, dtype=np.float32)
    impulse[0] = 1.0
    echo = Echo(samplerate=1000, delay_ms=100, feedback=0.5, mix=0.5)
    out = run_in_blocks(echo, impulse, 64)
    assert np.flatnonzero(out).tolist() == [0, 100, 200, 300]
    np.testing.assert_allclose(out[[0, 100, 200, 300]], [0.5, 0.5, 0.25, 0.125])
