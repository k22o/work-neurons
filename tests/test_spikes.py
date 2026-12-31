import numpy as np
import pytest

from neurons.spikes import count_spikes, cv, fano


def test_cv_of_regular_train_is_zero():
    assert cv(np.arange(0, 100, 10)) == pytest.approx(0)


def test_cv_is_sd_over_mean_of_intervals():
    # ISIは 1, 3, 1, 3（平均 2、標準偏差 1）
    assert cv(np.array([0, 1, 4, 5, 8])) == pytest.approx(0.5)


def test_count_spikes_per_window():
    # 2つ目の窓にはスパイクがなく、duration より後のスパイクは数えない
    spikes = np.array([1.0, 2.0, 25.0, 31.0])
    assert count_spikes(spikes, 10.0, 30.0).tolist() == [2, 0, 1]


def test_fano_is_variance_over_mean():
    # 平均 2、不偏分散 4
    assert fano(np.array([0, 2, 4])) == pytest.approx(2.0)
