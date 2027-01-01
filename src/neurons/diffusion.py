"""白色雑音を受けるLIFモデル（拡散近似）の理論式とシミュレーション。"""

import numpy as np
from scipy.integrate import quad
from scipy.special import erfcx


def scaled(v, mu, sigma):
    """膜電位 [mV] を、しきい値がない場合の平均と標準偏差で規格化する。"""
    return (v - mu) / (np.sqrt(2) * sigma)


def theory_rate(mu, sigma, params):
    """白色雑音を受けるLIFモデルの発火率 [1/ms] を、理論式で求める。"""
    y_r, y_th = scaled(params.v_reset, mu, sigma), scaled(params.v_th, mu, sigma)
    integral = quad(lambda u: erfcx(-u), y_r, y_th)[0]
    return 1 / (params.t_ref + params.tau * np.sqrt(np.pi) * integral)


def theory_cv(mu, sigma, params):
    """白色雑音を受けるLIFモデルのCVを、理論式で求める。"""
    y_r, y_th = scaled(params.v_reset, mu, sigma), scaled(params.v_th, mu, sigma)

    def inner(x):
        return quad(lambda z: np.exp(x**2 - z**2) * erfcx(-z) ** 2, -np.inf, x)[0]

    nu = theory_rate(mu, sigma, params)
    return nu * params.tau * np.sqrt(2 * np.pi * quad(inner, y_r, y_th)[0])


def simulate_white(
    mu, sigma, duration, n, rng, params, every=None, dt=0.1, signal=None
):
    """白色雑音を受けるLIFモデルを、条件ごとに n 個ずつ、duration [ms] だけ計算する。

    mu と sigma は、しきい値がない場合の膜電位の平均と標準偏差 [mV]。条件を並べた配列も渡せる。
    signal には、時刻 [ms] から、mu に加える値 [mV] を返す関数を渡す。

    発火時刻 [ms]、ニューロンの番号、ニューロンごとに計算した時間 [ms]、
    every ステップごとの時刻 [ms] と膜電位 [mV] を返す。
    不応期と、発火した時刻の膜電位は NaN とする。every を省くと、膜電位は記録しない。
    """
    mu, sigma = (np.repeat(x, n) for x in np.broadcast_arrays(mu, sigma))
    decay = np.exp(-dt / params.tau)
    step_sd = sigma * np.sqrt(1 - decay**2)
    n_ref = round(params.t_ref / dt)
    v = np.full(len(mu), params.v_reset)
    refractory = np.zeros(len(mu), dtype=int)
    times, ids, t_record, v_record = [], [], [], []
    for k in range(round(duration / dt)):
        active = refractory == 0
        target = mu if signal is None else mu + signal((k + 0.5) * dt)
        new = target + (v - target) * decay + step_sd * rng.standard_normal(len(mu))
        distance = (params.v_th - v) * np.maximum(params.v_th - new, 0)
        # 刻みの途中でしきい値に届き、次の時刻までに下がる場合も数える。
        # new がしきい値以上なら確率は1、そうでなければ途中で届いた確率
        crossed = rng.random(len(mu)) < np.exp(-2 * distance / step_sd**2)
        fired = np.flatnonzero(active & crossed)
        v = np.where(active, new, params.v_reset)
        refractory[~active] -= 1
        if len(fired):
            times.append(np.full(len(fired), (k + 1) * dt))
            ids.append(fired)
            v[fired] = params.v_reset
            refractory[fired] = n_ref
        if every and k % every == 0:
            t_record.append(np.full(len(mu), (k + 1) * dt))
            v_record.append(np.where(active & ~crossed, v, np.nan))
    return (
        np.concatenate(times) if times else np.array([]),
        np.concatenate(ids) if ids else np.array([], dtype=int),
        np.full(len(mu), duration),
        np.array(t_record),
        np.array(v_record),
    )
