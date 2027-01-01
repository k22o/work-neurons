"""ノートブックで共通に使うグラフの設定。"""

import matplotlib.pyplot as plt

BLUE = "#257de0"
ORANGE = "#f47230"
GRAY = "#666666"
INK = "#191919"


def apply_style() -> None:
    """全ノートブック共通の見た目を matplotlib に設定する。"""
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#c2c2c2",
            "axes.labelcolor": GRAY,
            "axes.titlecolor": INK,
            "axes.titlesize": 11,
            "axes.titlelocation": "left",
            "xtick.color": GRAY,
            "ytick.color": GRAY,
            "text.color": INK,
            "lines.linewidth": 2,
            "legend.frameon": False,
        }
    )
