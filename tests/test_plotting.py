import matplotlib.pyplot as plt

from neurons.plotting import INK, apply_style


def test_apply_style_updates_rcparams():
    with plt.rc_context():
        apply_style()
        assert plt.rcParams["text.color"] == INK
        assert not plt.rcParams["axes.spines.top"]
