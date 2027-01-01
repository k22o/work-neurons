import numpy as np
import pytest
import torch

from neurons.snn import ALPHA, hidden_spikes, surrogate


def test_hidden_neuron_leaks_and_resets_after_spike():
    # 1本の入力が、重み0.6で3ステップ続けて届く
    v, z = hidden_spikes(torch.ones(3, 1, 1), torch.tensor([[0.6]]), beta=10.0)
    second = 0.6 * ALPHA + 0.6  # しきい値の1を超えるので、次は0から始まる
    assert v.flatten().numpy() == pytest.approx([0.6, second, 0.6])
    assert z.flatten().tolist() == [0, 1, 0]


def test_surrogate_passes_gradient_and_true_derivative_does_not():
    for beta, expected in [(10.0, 1 / 6**2), (None, 0.0)]:
        w = torch.tensor([[0.5]], requires_grad=True)
        _, z = hidden_spikes(torch.ones(1, 1, 1), w, beta)
        z.sum().backward()
        assert w.grad.item() == pytest.approx(expected)
    assert surrogate(torch.tensor(1.0), 10.0) == 1
    assert np.isclose(surrogate(torch.tensor(1.1), 10.0), 0.25)
