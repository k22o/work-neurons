import pytest

from neurons.lif import LIFParams


def test_derived_parameters():
    p = LIFParams(e_l=-70.0, v_th=-50.0, r=5.0, c=2.0)
    assert p.tau == pytest.approx(10.0)
    assert p.i_th == pytest.approx(4.0)
