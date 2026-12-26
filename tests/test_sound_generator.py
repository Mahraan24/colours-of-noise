import numpy as np
import pytest
from unittest.mock import MagicMock, patch

import sound_engine.sound_generator as sg


@patch("sound_engine.sound_generator.sd.OutputStream")
def test_play_and_stop_toggle(mock_output_stream):
    mock_cm = MagicMock()
    mock_output_stream.return_value.__enter__.return_value = mock_cm
    mock_output_stream.return_value.__exit__.return_value = False

    player = sg.NoisePlayer()
    assert player._playing is False
    assert player._thread is None

    player.play()
    assert player._playing is True
    assert player._thread is not None

    # OutputStream is opened inside the daemon thread; poll briefly for it.
    import time as _time
    for _ in range(50):
        if mock_output_stream.called:
            break
        _time.sleep(0.05)
    mock_output_stream.assert_called_once()

    player.stop()
    assert player._playing is False


@patch("sound_engine.sound_generator.sd.OutputStream")
def test_double_play_is_ignored(mock_output_stream):
    mock_cm = MagicMock()
    mock_output_stream.return_value.__enter__.return_value = mock_cm
    mock_output_stream.return_value.__exit__.return_value = False

    player = sg.NoisePlayer()
    player.play()
    first_thread = player._thread
    player.play()
    # Second play() is ignored synchronously; same thread object reused.
    assert player._thread is first_thread
    # The first daemon thread should open OutputStream once.
    import time as _time
    for _ in range(50):
        if mock_output_stream.called:
            break
        _time.sleep(0.05)
    mock_output_stream.assert_called_once()


def test_set_blend_normalizes_weights_to_sum_one():
    player = sg.NoisePlayer()
    player.set_blend(1, 1, 1)
    total = player._white_weight + player._pink_weight + player._brown_weight
    assert abs(total - 1.0) < 1e-6
    assert abs(player._white_weight - 1 / 3) < 1e-6
    assert abs(player._pink_weight - 1 / 3) < 1e-6
    assert abs(player._brown_weight - 1 / 3) < 1e-6


def test_set_blend_single_noise_weights():
    player = sg.NoisePlayer()
    player.set_blend(1, 0, 0)
    assert player._white_weight == 1.0
    assert player._pink_weight == 0.0
    assert player._brown_weight == 0.0

    player.set_blend(0, 1, 0)
    assert player._white_weight == 0.0
    assert player._pink_weight == 1.0
    assert player._brown_weight == 0.0

    player.set_blend(0, 0, 1)
    assert player._white_weight == 0.0
    assert player._pink_weight == 0.0
    assert player._brown_weight == 1.0


def test_set_blend_all_zero_silences_all():
    player = sg.NoisePlayer()
    player.set_blend(0, 0, 0)
    assert player._white_weight == 0.0
    assert player._pink_weight == 0.0
    assert player._brown_weight == 0.0


def test_set_volume():
    player = sg.NoisePlayer()
    player.set_volume(0.0)
    assert player._volume == 0.0
    player.set_volume(0.5)
    assert player._volume == 0.5
    player.set_volume(1.0)
    assert player._volume == 1.0


def test_set_timer():
    player = sg.NoisePlayer()
    player.set_timer(None)
    assert player._timer is None
    player.set_timer(10)
    assert player._timer == 10
    player.set_timer(0)
    assert player._timer == 0


def test_default_blend_is_brown():
    player = sg.NoisePlayer()
    assert player._brown_weight == 1.0
    assert player._white_weight == 0.0
    assert player._pink_weight == 0.0
