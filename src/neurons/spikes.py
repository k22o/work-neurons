"""スパイク列を調べる関数。"""

import numpy as np


def spike_times(v, dt):
    """膜電位が 0 を下から横切る時刻を、前後の点を直線で結んで求める。"""
    k = np.flatnonzero((v[:-1] < 0) & (v[1:] >= 0))
    return (k - v[k] / (v[k + 1] - v[k])) * dt


def cv(spikes):
    """スパイク列のCV（ISIの標準偏差 / 平均）を求める。"""
    isi = np.diff(spikes)
    return isi.std() / isi.mean()


def count_spikes(spikes, window, duration):
    """記録を長さ window の時間窓に区切り、窓ごとのスパイク数を返す。"""
    n_windows = int(duration / window)
    edges = np.arange(n_windows + 1) * window
    return np.histogram(spikes, bins=edges)[0]


def fano(counts):
    """スパイク数のFano因子（分散 / 平均）を求める。"""
    return counts.var(ddof=1) / counts.mean()


def intervals(times, ids):
    """ニューロンごとのISIを求め、1つの配列にまとめて返す。"""
    order = np.lexsort((times, ids))
    same_neuron = np.diff(ids[order]) == 0
    return np.diff(times[order])[same_neuron]
