"""手書き数字を見分ける、隠れ層が1つのSNN（PyTorchを使う）。

膜電位は、静止膜電位が 0、しきい値が 1 になるように表す。
"""

import numpy as np
import torch
from torch.autograd.function import FunctionCtx

from neurons.digits import encode

# 1ステップで膜電位が残る割合（1ステップ 1 ms、膜時定数 10 ms）
ALPHA = float(np.exp(-1 / 10))


def surrogate(v: torch.Tensor, beta: float | None) -> torch.Tensor:
    """発火するかどうかを膜電位で微分した値の代わりに使う、代用の微分を求める。

    しきい値 1 で最大値 1 をとり、しきい値から離れるほど小さくなる。

    Args:
        v: 膜電位。形は問わない。
        beta: 山の鋭さ。大きいほど、しきい値の近くだけで値が大きくなる。
            None なら、本当の微分と同じ 0 を返す。

    Returns:
        代用の微分。形は v と同じ。
    """
    if beta is None:
        return torch.zeros_like(v)
    return 1 / (1 + beta * (v - 1).abs()) ** 2


class Spike(torch.autograd.Function):
    """発火は階段関数で計算し、勾配の計算には代用の微分を使う。

    Spike.apply(v, beta) の形で呼び出す。forward と backward は、PyTorchが呼び出す。
    """

    @staticmethod
    def forward(ctx: FunctionCtx, v: torch.Tensor, beta: float | None) -> torch.Tensor:
        """膜電位 v がしきい値 1 以上なら 1、そうでなければ 0 を返す。

        ctx は、backward で使う値を残しておく入れ物。
        """
        ctx.save_for_backward(v)
        ctx.beta = beta
        return (v >= 1).float()

    @staticmethod
    def backward(ctx: FunctionCtx, grad: torch.Tensor) -> tuple[torch.Tensor, None]:
        """スパイクについての損失の勾配 grad から、v についての勾配を求める。

        beta は学習しないので、2つ目の勾配は None とする。
        """
        (v,) = ctx.saved_tensors
        return grad * surrogate(v, ctx.beta), None


def hidden_spikes(
    x: torch.Tensor, w: torch.Tensor, beta: float | None
) -> tuple[torch.Tensor, torch.Tensor]:
    """入力のスパイクから、隠れ層の膜電位とスパイクを求める。

    Args:
        x: 入力のスパイク（0 か 1）。形は（時刻、画像、画素）。
        w: 入力から隠れ層への重み。形は（画素、ニューロン）。
        beta: 代用の微分の鋭さ。surrogate に渡す。

    Returns:
        膜電位と、スパイク（0 か 1）の組。形はどちらも（時刻、画像、ニューロン）。
    """
    drive = x @ w  # 各時刻に届いたスパイクによる、膜電位の変化
    v = z = torch.zeros_like(drive[0])
    vs, zs = [], []
    for current in drive:
        # 直前に発火したニューロン（z = 1）は、0 にリセットしてから入力を足す
        v = ALPHA * v * (1 - z) + current
        z = Spike.apply(v, beta)
        vs.append(v)
        zs.append(z)
    return torch.stack(vs), torch.stack(zs)


def to_spikes(images: np.ndarray, rng: np.random.Generator) -> torch.Tensor:
    """画像を、PyTorchで扱うスパイク列に変える。

    Args:
        images: 画素の明るさ（0 から 1）。形は（画像、画素）。
        rng: 乱数生成器。

    Returns:
        スパイク（0 か 1）。形は（時刻、画像、画素）。
    """
    return torch.as_tensor(encode(images, rng), dtype=torch.float32)


def initial_weights(n_hidden: int, rng: np.random.Generator) -> list[torch.Tensor]:
    """学習を始める前の2つの重みを、平均 0 の正規分布の乱数で作る。

    Args:
        n_hidden: 隠れ層のニューロンの数。
        rng: 乱数生成器。

    Returns:
        入力から隠れ層への重み w と、隠れ層から出力への重み u を並べたリスト。
        形は、w が（画素、ニューロン）、u が（ニューロン、数字）。画素は64個、数字は10種類。
    """
    w = rng.normal(0, 0.05, (64, n_hidden))
    u = rng.normal(0, 0.01, (n_hidden, 10))
    return [torch.tensor(a, dtype=torch.float32) for a in (w, u)]
