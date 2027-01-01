"""手書き数字を見分ける、隠れ層が1つのSNN（PyTorchを使う）。"""

import numpy as np
import torch

from neurons.digits import encode

ALPHA = float(np.exp(-1 / 10))  # 1ステップ 1 ms、膜時定数 10 ms


def surrogate(v, beta):
    """代用の微分。beta が None なら、本当の微分と同じ0を返す。"""
    if beta is None:
        return torch.zeros_like(v)
    return 1 / (1 + beta * (v - 1).abs()) ** 2


class Spike(torch.autograd.Function):
    """発火は階段関数で計算し、勾配の計算には代用の微分を使う。"""

    @staticmethod
    def forward(ctx, v, beta):
        ctx.save_for_backward(v)
        ctx.beta = beta
        return (v >= 1).float()

    @staticmethod
    def backward(ctx, grad):
        (v,) = ctx.saved_tensors
        return grad * surrogate(v, ctx.beta), None


def hidden_spikes(x, w, beta):
    """入力のスパイク x から、隠れ層の膜電位とスパイクを求める。形は（時刻、画像、ニューロン）。"""
    drive = x @ w
    v = z = torch.zeros_like(drive[0])
    vs, zs = [], []
    for current in drive:
        v = ALPHA * v * (1 - z) + current
        z = Spike.apply(v, beta)
        vs.append(v)
        zs.append(z)
    return torch.stack(vs), torch.stack(zs)


def to_spikes(images, rng):
    """画像を、PyTorchで扱うスパイク列に変える。"""
    return torch.as_tensor(encode(images, rng), dtype=torch.float32)


def initial_weights(n_hidden, rng):
    """平均0の乱数で、2つの重みを作る。"""
    w = rng.normal(0, 0.05, (64, n_hidden))
    u = rng.normal(0, 0.01, (n_hidden, 10))
    return [torch.tensor(a, dtype=torch.float32) for a in (w, u)]
