import numpy as np
import pytest

from neurons.diffusion import simulate_white, theory_cv, theory_rate
from neurons.lif import LIFParams
from neurons.spikes import intervals

P = LIFParams()


def test_theory_rate_without_noise():
    # 変動がほぼなければ、しきい値まで上がる時間を式で求められる
    mu = -45.0
    rise = P.tau * np.log((mu - P.v_reset) / (mu - P.v_th))
    assert theory_rate(mu, 0.01, P) == pytest.approx(1 / (P.t_ref + rise), rel=1e-3)


def test_theory_cv_approaches_poisson_process():
    # 発火がまれなら、ポアソン過程のCVに近づく
    assert theory_cv(-62.0, 3.0, P) == pytest.approx(1, abs=0.02)


def test_simulation_matches_theory():
    rng = np.random.default_rng(0)
    times, ids, elapsed, *_ = simulate_white(-50.0, 3.0, 1000, 300, rng, P)
    isi = intervals(times, ids)
    assert len(times) / elapsed.sum() == pytest.approx(
        theory_rate(-50.0, 3.0, P), rel=0.05
    )
    assert isi.std() / isi.mean() == pytest.approx(theory_cv(-50.0, 3.0, P), abs=0.04)


def test_signal_is_added_to_mean():
    # 一定の値を signal で加えることは、mu を変えることと同じ
    a = simulate_white(-50.0, 3.0, 100, 20, np.random.default_rng(0), P)
    b = simulate_white(
        -55.0, 3.0, 100, 20, np.random.default_rng(0), P, signal=lambda t: 5.0
    )
    assert np.array_equal(a[0], b[0])


def test_simulation_without_spikes():
    times, ids, *_ = simulate_white(-65.0, 0.1, 10, 2, np.random.default_rng(0), P)
    assert len(times) == len(ids) == 0
