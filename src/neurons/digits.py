"""8×8の手書き数字を読み込み、スパイクに変える関数。"""

import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split


def load_digit_split(test_size: int = 500) -> list[np.ndarray]:
    """手書き数字の画像とラベルを読み込み、学習用とテスト用に分ける。

    分け方は毎回同じで、各数字の割合は学習用とテスト用でそろえる。

    Args:
        test_size: テスト用にする画像の枚数。

    Returns:
        学習用の画像、テスト用の画像、学習用のラベル、テスト用のラベルの順に並べたリスト。
        画像の形は（画像、画素）で、画素は64個、明るさは 0 から 1。
        ラベルは 0 から 9 の整数の1次元の配列。
    """
    images, labels = load_digits(return_X_y=True)
    # 元の明るさは 0 から 16 なので、16 で割って 0 から 1 にする
    return train_test_split(
        images / 16, labels, test_size=test_size, stratify=labels, random_state=0
    )


def encode(
    x: np.ndarray, rng: np.random.Generator, n_steps: int = 50, p_max: float = 0.4
) -> np.ndarray:
    """画素の明るさに比例した確率で、スパイクを作る。

    Args:
        x: 画素の明るさ（0 から 1）。形は（画像、画素）。画像が1枚なら（画素）。
        rng: 乱数生成器。
        n_steps: 画像を見せる時間のステップ数。
        p_max: 最も明るい画素で、1ステップの間にスパイクが届く確率。

    Returns:
        スパイクがあれば True の配列。形は、x の形の先頭に時刻を加えたもの。
        （時刻、画像、画素）か、画像が1枚なら（時刻、画素）になる。
    """
    # 0 から 1 の一様な乱数が p_max * x を下回る確率は、ちょうど p_max * x になる
    return rng.random((n_steps, *x.shape)) < p_max * x
