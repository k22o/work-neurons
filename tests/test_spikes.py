import numpy as np
import pytest

from neurons.spikes import count_spikes, cv, fano, spike_times, steady_rate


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


def test_spike_times_interpolates_upward_crossings():
    # 上向きに0を横切るのは、1と2の間（1/4の位置）と、4と5の間（中央）
    v = np.array([-2.0, -1.0, 3.0, 1.0, -1.0, 1.0])
    assert spike_times(v, 0.1) == pytest.approx([0.125, 0.45])


def test_steady_rate_uses_intervals_after_start():
    # 上向きに0を横切るのは 0.5, 2.5, 6.5, 10.5。start より後のISIは 4
    v = np.array([-1, 1, -1, 1, 1, 1, -1, 1, 1, 1, -1, 1.0])
    assert steady_rate(v, 1.0, start=1.0) == pytest.approx(1 / 4)


def test_steady_rate_is_zero_without_repeated_spikes():
    assert steady_rate(np.array([-1.0, 1.0, 1.0]), 1.0, start=0.0) == 0
