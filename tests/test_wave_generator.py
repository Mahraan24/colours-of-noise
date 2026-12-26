import numpy as np
import pytest

from sound_engine.wave_generator import Wave

SAMPLE_RATE = 44100
DURATION_SEC = 1


def _fresh_wave(samples=None):
    if samples is None:
        samples = SAMPLE_RATE * DURATION_SEC
    return Wave(samples=samples)


def test_white_noise_shape_and_dtype():
    out = _fresh_wave().white()
    assert isinstance(out, np.ndarray)
    assert out.dtype == np.float32
    assert out.shape == (SAMPLE_RATE * DURATION_SEC,)


def test_pink_noise_shape_and_dtype():
    out = _fresh_wave().pink()
    assert isinstance(out, np.ndarray)
    assert out.dtype == np.float32
    assert out.shape == (SAMPLE_RATE * DURATION_SEC,)


def test_brown_noise_shape_and_dtype():
    out = _fresh_wave().brown()
    assert isinstance(out, np.ndarray)
    assert out.dtype == np.float32
    assert out.shape == (SAMPLE_RATE * DURATION_SEC,)


def test_white_noise_is_not_clipped():
    out = _fresh_wave().white()
    assert np.max(np.abs(out)) <= 1.0 + 1e-6
    rms = float(np.sqrt(np.mean(out ** 2)))
    assert rms > 0
    assert rms <= 0.15


def test_pink_noise_is_not_clipped():
    out = _fresh_wave().pink()
    assert np.max(np.abs(out)) <= 1.0 + 1e-6
    rms = float(np.sqrt(np.mean(out ** 2)))
    assert rms > 0
    assert rms <= 0.15


def test_brown_noise_is_not_clipped():
    out = _fresh_wave().brown()
    assert np.max(np.abs(out)) <= 1.0 + 1e-6
    rms = float(np.sqrt(np.mean(out ** 2)))
    assert rms > 0
    assert rms <= 1.0


def test_three_noise_types_are_different():
    w = _fresh_wave()
    white = w.white()
    pink = w.pink()
    brown = w.brown()
    assert not np.array_equal(white, pink)
    assert not np.array_equal(pink, brown)
    assert not np.array_equal(white, brown)


def test_white_noise_is_reproducible_with_seed():
    np.random.seed(1234)
    a = _fresh_wave().white()
    np.random.seed(1234)
    b = _fresh_wave().white()
    assert np.array_equal(a, b)


def test_custom_sample_count_respected():
    samples = 8192
    w = Wave(samples=samples)
    assert w.white().shape == (samples,)
    assert w.pink().shape == (samples,)
    assert w.brown().shape == (samples,)
