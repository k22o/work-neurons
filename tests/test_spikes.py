import numpy as np
import pytest

from neurons.spikes import cv


def test_cv_of_regular_train_is_zero():
    assert cv(np.arange(0, 100, 10)) == pytest.approx(0)


def test_cv_is_sd_over_mean_of_intervals():
    # ISIは 1, 3, 1, 3（平均 2、標準偏差 1）
    assert cv(np.array([0, 1, 4, 5, 8])) == pytest.approx(0.5)
