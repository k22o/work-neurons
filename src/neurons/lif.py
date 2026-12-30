"""LIFモデルのパラメータ。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LIFParams:
    """LIFモデルのパラメータ。"""

    e_l: float = -65.0  # 静止膜電位 [mV]
    v_th: float = -50.0  # しきい値 [mV]
    v_reset: float = -65.0  # リセット電位 [mV]
    r: float = 10.0  # 膜抵抗 [MΩ]
    c: float = 1.0  # 膜容量 [nF]
    t_ref: float = 2.0  # 不応期 [ms]

    @property
    def tau(self) -> float:
        """膜時定数 [ms]。"""
        return self.r * self.c

    @property
    def i_th(self) -> float:
        """発火に必要な最小の定常電流 [nA]。"""
        return (self.v_th - self.e_l) / self.r
