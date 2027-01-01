"""8×8の手書き数字を読み込み、スパイクに変える関数。"""

from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split


def load_digit_split(test_size=500):
    """明るさを0から1にした画像とラベルを、学習用とテスト用に分けて返す。

    順番は、学習用の画像、テスト用の画像、学習用のラベル、テスト用のラベル。
    """
    images, labels = load_digits(return_X_y=True)
    return train_test_split(
        images / 16, labels, test_size=test_size, stratify=labels, random_state=0
    )


def encode(x, rng, n_steps=50, p_max=0.4):
    """画素の明るさ x に比例した確率で、スパイクを作る。

    p_max は、最も明るい画素で1ステップの間にスパイクが届く確率。
    返す配列の形は（時刻、画像、画素）。画像が1枚なら（時刻、画素）。
    """
    return rng.random((n_steps, *x.shape)) < p_max * x
