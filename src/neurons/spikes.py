"""スパイク列を調べる関数。

スパイク列は、発火時刻を早い順に並べた1次元の配列で表す。
ISIは、隣り合うスパイクの間隔を指す。
"""

import numpy as np


def spike_times(v: np.ndarray, dt: float) -> np.ndarray:
    """膜電位の波形から、0 を下から上に横切る時刻を求める。

    横切る時刻は時間刻みの途中にあるので、前後の2点を直線で結んで求める。

    Args:
        v: 時間刻みごとの膜電位。1次元の配列で、v[k] は時刻 k * dt の値。
        dt: 時間刻み。

    Returns:
        横切った時刻の1次元の配列。単位は dt と同じ。一度も横切らなければ空になる。
    """
    # v[k] が負で、次の v[k + 1] が 0 以上になる番号 k をすべて探す
    k = np.flatnonzero((v[:-1] < 0) & (v[1:] >= 0))
    # 2点を結ぶ直線が 0 になる位置を、k から何刻み進んだところか（0 より大きく 1 以下）で表す
    fraction = -v[k] / (v[k + 1] - v[k])
    return (k + fraction) * dt


def steady_rate(v: np.ndarray, dt: float, start: float) -> float:
    """膜電位の波形から、時刻 start より後の発火率を求める。

    発火率は、ISIの平均の逆数とする。始めの部分を除くのは、発火の間隔が落ち着いてから測るため。

    Args:
        v: 時間刻みごとの膜電位。1次元の配列。
        dt: 時間刻み。
        start: この時刻以前のスパイクは使わない。単位は dt と同じ。

    Returns:
        発火率。単位は dt の逆数で、dt が ms なら 1/ms（1000倍すると Hz）。
        start より後のスパイクが2つ未満なら、ISIを求められないので 0 とする。
    """
    spikes = spike_times(v, dt)
    spikes = spikes[spikes > start]
    return 1 / np.diff(spikes).mean() if len(spikes) > 1 else 0.0


def cv(spikes: np.ndarray) -> float:
    """スパイク列のCV（変動係数）を求める。

    CVは、ISIの標準偏差を平均で割った値で、発火の不規則さを表す。
    間隔がすべて等しければ 0、ポアソン過程なら約 1 になる。

    Args:
        spikes: 発火時刻の1次元の配列。早い順に並べておく。単位は問わない。

    Returns:
        CV。単位のない値。
    """
    isi = np.diff(spikes)  # 隣り合うスパイクの時刻の差
    return isi.std() / isi.mean()


def count_spikes(spikes: np.ndarray, window: float, duration: float) -> np.ndarray:
    """時刻 0 から duration までを長さ window の時間窓に区切り、窓ごとのスパイク数を数える。

    Args:
        spikes: 発火時刻の1次元の配列。
        window: 1つの時間窓の長さ。単位は spikes と同じ。
        duration: 記録の長さ。単位は spikes と同じ。

    Returns:
        窓ごとのスパイク数を、時間の順に並べた整数の1次元の配列。
    """
    # 末尾に window より短い時間が余ったら、その部分は数えない
    n_windows = int(duration / window)
    # 窓の境目の時刻。窓の両端が要るので、窓の数より1つ多い
    edges = np.arange(n_windows + 1) * window
    return np.histogram(spikes, bins=edges)[0]


def fano(counts: np.ndarray) -> float:
    """スパイク数のFano因子を求める。

    Fano因子は、スパイク数の分散を平均で割った値で、スパイク数のばらつきを表す。
    毎回同じ数なら 0、ポアソン過程なら約 1 になる。

    Args:
        counts: スパイク数の1次元の配列。count_spikes の戻り値などを渡す。

    Returns:
        Fano因子。単位のない値。
    """
    # ddof=1 は、標本から分散を見積もるときの、n - 1 で割る不偏分散を指定する
    return counts.var(ddof=1) / counts.mean()
