import numpy as np
import pytest

from neurons.digits import encode, load_digit_split


def test_split_sizes_and_range():
    x_train, x_test, y_train, y_test = load_digit_split()
    assert x_train.shape == (1297, 64) and x_test.shape == (500, 64)
    assert len(y_train) == 1297 and len(y_test) == 500
    assert x_train.min() == 0 and x_train.max() == 1


def test_encode_rate_is_proportional_to_brightness():
    spikes = encode(np.array([0.0, 0.5, 1.0]), np.random.default_rng(0), n_steps=20000)
    assert spikes.shape == (20000, 3)
    assert spikes.mean(axis=0) == pytest.approx([0, 0.2, 0.4], abs=0.02)
