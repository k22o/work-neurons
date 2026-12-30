"""スパイク列を調べる関数。"""

import numpy as np


def cv(spikes):
    """スパイク列のCV（ISIの標準偏差 / 平均）を求める。"""
    isi = np.diff(spikes)
    return isi.std() / isi.mean()
