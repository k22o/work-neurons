# %% [markdown]
# # 801 リザバー計算
#
# **問い: 結合を学習しない回路で、時系列を処理できるか**
#
# 702と703では、ニューロン（neuron）が受け取る入力の重みも、活動を読み取る重みも、出力の誤差が減るように少しずつ変えました。
# このノートブックでは、回路の中の結合を乱数で決めたまま変えず、活動を読み取る重みだけを学習します。
# この方法をリザバー計算（reservoir computing）、固定した回路をリザバー（reservoir）と呼びます。
#
# リザバーには、数学的に1つに定まった定義はありません。入力で状態が変わり、その状態から出力を読み取れる固定した回路を、広くこう呼びます。
# ただし、どんな回路でもよいわけではなく、次の2つの性質が求められます。
#
# - **状態が入力で決まる**: 回路の状態が、最初の状態によらず、過去から今までの入力だけで決まる。Jaegerは2001年に、これをエコーステート性（echo state property）として定義した。
# - **違う入力を区別できる**: 違う入力の列に対して、違う状態になる。Maassらは2002年に、これを分離性（separation property）と呼んだ。
#
# ここで使うエコーステートネットワーク（echo state network）は、**活動を連続値で表すニューロンを乱数の重みでつなぎ、その活動の重みつきの和を出力とするモデル**です。
# 時系列（time series）を入力すると、過去の入力の影響が回路の活動に残ります。出力は、この活動から計算します。
#
# 結合の強さを変え、過去の入力をどれだけ覚えていられるか、時系列の先の値をどれだけ正確に予測できるかを調べます。
#
# 1. 主要な用語
# 2. 考え方
# 3. 数式の導出
# 4. 実装
# 5. パラメータを変える実験
# 6. 演習問題、まとめ、参考文献

# %% [markdown]
# ## 1. 主要な用語
#
# 必要になったら戻って確認してください。
#
# **回路**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | リザバー | reservoir | | 結合を乱数で決め、学習で変えない回路 |
# | 状態 | state | $\mathbf{x}(t)$ | 時刻 $t$ の、全ニューロンの活動の並び。各ニューロンの活動は $-1$ から $1$ の値をとる |
# | 再帰結合 | recurrent connection | $W$ | リザバーの中のニューロンどうしのつながり。$W$ はその重みを並べた行列 |
# | 入力の重み | input weight | $\mathbf{w}^{\mathrm{in}}$ | 入力から各ニューロンへの結合の強さ |
# | 出力の重み | output weight | $\mathbf{w}^{\mathrm{out}}$ | 各ニューロンの活動を出力に反映する強さ。この値だけを学習する |
# | スペクトル半径 | spectral radius | $\rho$ | 行列の固有値（eigenvalue）の絶対値の最大値。この回では、再帰結合の強さを表す |
# | エコーステート性 | echo state property | | 状態が、最初の状態によらず、過去から今までの入力だけで決まる性質。定義は3.2節で示す |
#
# **学習と評価**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | リッジ回帰 | ridge regression | | 誤差の2乗の和に、重みの2乗の和を加えた値を最小にする方法 |
# | 正則化の強さ | regularization strength | $\lambda$ | リッジ回帰で、重みが大きくなるのを抑える度合い |
# | 遅れ | delay | $k$ | 何ステップ前の入力を思い出すか |
# | 記憶容量 | memory capacity | $C$ | 遅れごとの思い出せた度合いを合計した値 |
# | 予測誤差 | prediction error | | 予測と正解の差の2乗平均の平方根を、正解の標準偏差で割った値。平均を答え続けると約1になる |

# %% [markdown]
# ## 2. 考え方
#
# 時系列の処理では、今の入力だけでなく、過去の入力も必要です。たとえば、波の今の高さが同じでも、上がる途中か下がる途中かで、次の値は変わります。
#
# 再帰結合のある回路では、ある時刻の活動が次の時刻の活動に影響します。このため、結合を学習しなくても、過去の入力の影響が活動に残ります。
# 結合の重みは乱数なので、影響の残り方はニューロンごとに違います。多数のニューロンの活動をうまく重みづけして足せば、必要な情報を取り出せると期待できます。
#
# ただし、過去の入力がどれだけ残るかは、再帰結合の強さによって変わると予想できます。
#
# | 再帰結合 | 過去の入力の影響 |
# | --- | --- |
# | 弱すぎる | すぐに消える |
# | 適度 | 長く残る |
# | 強すぎる | 回路が自分で作り出す活動に紛れ、読み取れなくなる |
#
# 予想を3.3節で式にし、5節で確かめます。
#
# ### 脳との関係
#
# Nikolićらは2009年に、麻酔したネコに文字を続けて見せ、一次視覚野（primary visual cortex）の多数のニューロンを記録しました。
# 文字の情報は、文字が消えてから数百 ms 後の活動にも残っていました。その多くは、活動の重みつきの和で読み取れました。
# 過去の入力が回路の活動に残り、単純な方法で読み取れる点は、リザバー計算と共通しています。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 リザバーの状態
#
# 時刻を1ステップずつ進めます。リザバーの状態は、1つ前の状態 $\mathbf{x}(t-1)$ と、今の入力 $u(t)$ で決まります。
#
# $$
# \mathbf{x}(t) = \tanh\left( W \mathbf{x}(t-1) + \mathbf{w}^{\mathrm{in}} u(t) \right)
# $$
#
# $\tanh$ は、活動を $-1$ から $1$ に収める関数で、ニューロンごとに計算します。
# 302と303では活動を0から1の値としましたが、ここでは平均的な活動からの増減とみなし、負の値も使います。
#
# $W$ の各要素を正規分布（normal distribution）の乱数で決めてから、全体に同じ数を掛け、スペクトル半径を $\rho$ にします。
#
# ### 3.2 エコーステート性の定義
#
# Jaegerは、入力と状態がとる値の範囲を決めたうえで、エコーステート性を次のように定義しました。
#
# > 範囲内のどの入力の列についても、無限の過去から今までの入力 $\dots, u(t-1), u(t)$ を決めると、3.1節の式を満たす状態 $\mathbf{x}(t)$ がただ1つに決まる。
#
# 状態がただ1つに決まるので、状態を過去から今までの入力の関数 $E$ として書けます。
#
# $$
# \mathbf{x}(t) = E(\dots, u(t-1), u(t))
# $$
#
# この性質があれば、どんな状態から始めても、同じ入力を与え続けると同じ状態に近づきます。つまり、最初の状態の影響は消えます。
# 出力は状態から計算するので、この性質がないと、同じ入力の列に対して同じ出力を返せません。
#
# 3.1節の回路では、次のことが知られています。
#
# - $W$ の特異値（singular value）の最大値が1未満なら、成り立つ。
# - $\rho > 1$ で、入力の範囲に0が含まれるなら、成り立たない。入力が0のままのとき、状態が1つに決まらないためである。
# - $\rho < 1$ だけでは、成り立つとは限らない。
#
# この定義は、範囲内のすべての入力の列について成り立つことを求めます。
# ManjunathとJaegerは2013年に、1つの入力の列ごとに、状態がただ1つに決まるかどうかを問う定義も示しました。これを、**その入力に対するエコーステート性**と呼びます。
# この回の $\rho > 1$ の回路は、元の定義を満たしません。それでも、特定の入力に対しては成り立つことがあります。
#
# ### 3.3 過去の入力が残る長さ
#
# 活動が小さいときは、$\tanh(z) \approx z$ と近似できます。3.1節の式を繰り返し代入すると、状態は過去の入力の和になります。
#
# $$
# \mathbf{x}(t) \approx \sum_{k=0}^{\infty} W^k \mathbf{w}^{\mathrm{in}} u(t-k)
# $$
#
# $k$ ステップ前の入力は、$W$ が $k$ 回掛かった形で残ります。$k$ が大きいとき、$W^k$ の大きさは、およそ $\rho^k$ に比例して変わります。
#
# - **$\rho < 1$**: 過去の入力の影響は、時間とともに消える。$\rho$ が小さいほど早く消える。
# - **$\rho > 1$**: 近似の上では、影響が増え続ける。実際には $\tanh$ が活動を抑えるので、活動は $-1$ から $1$ に収まる。
#
# このため、$\rho$ が1に近いときに、過去の入力の影響が長く残り、しかも最初の状態の影響は消えると予想できます。
#
# ただし、1は目安であり、正確な境目ではありません。活動が大きいと $\tanh$ の傾きは1より小さくなり、再帰結合の働きは弱まります。
# 入力が強いほど活動も大きくなるので、$\rho$ が1を少し超えても、その入力に対するエコーステート性は成り立つことがあります。
#
# ### 3.4 出力の重みの学習
#
# 出力は、活動の重みつきの和です。定数も足せるように、状態の最後に、常に1の成分を加えておきます。
#
# $$
# \hat{y}(t) = \mathbf{w}^{\mathrm{out}} \cdot \mathbf{x}(t)
# $$
#
# 正解 $y(t)$ との誤差を小さくするように、$\mathbf{w}^{\mathrm{out}}$ を決めます。リッジ回帰では、次の値を最小にします。
#
# $$
# \sum_t \left( y(t) - \mathbf{w}^{\mathrm{out}} \cdot \mathbf{x}(t) \right)^2 + \lambda \left\| \mathbf{w}^{\mathrm{out}} \right\|^2
# $$
#
# 2項目は、学習に使ったデータだけに合う極端に大きな重みを避けるためのものです。
# 各時刻の状態を縦に並べた行列を $X$、正解を並べたベクトルを $\mathbf{y}$ とします。上の値を $\mathbf{w}^{\mathrm{out}}$ で微分して0とおくと、次の式が得られます。
#
# $$
# \mathbf{w}^{\mathrm{out}} = (X^\top X + \lambda I)^{-1} X^\top \mathbf{y}
# $$
#
# 702のように勾配（gradient）に沿って何度も更新する必要はなく、連立方程式を1回解けば済みます。

# %% [markdown]
# ## 4. 実装
#
# 200個のニューロンを、すべて互いにつなぎます。構成は次のとおりです。
#
# ```mermaid
# flowchart LR
#     u["入力 u(t)"] -->|"固定"| x(["リザバー<br>（200個のニューロン）"])
#     x -->|"固定（再帰結合）"| x
#     x -->|"学習する"| y["出力"]
# ```
#
# 丸い箱は計算するニューロンの集まり、四角い箱は外から与える入力と、読み取る出力です。矢印は結合を表し、自分に戻る矢印は、リザバーの中のニューロンどうしの再帰結合を表します。
# 「固定」は乱数で決めて変えない重み、「学習する」はリッジ回帰で決める重みです。
#
# 時間の単位はステップで、ms には対応させません。グラフ内の文字は英語にしています。
# 複数の $\rho$ を同時に計算し、どの $\rho$ でも、乱数で決めた同じ結合を定数倍して使います。

# %%
import matplotlib.pyplot as plt
import numpy as np

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()

N = 200  # ニューロンの数
INPUT_SCALE = 0.5  # 入力の重みの範囲（-0.5 から 0.5）
RIDGE = 1e-6  # 正則化の強さ
WASHOUT = 200  # 最初の状態の影響を除くために捨てるステップ数
TRAIN, TEST = 3000, 2000  # 学習と評価に使うステップ数
RHOS = np.array([0, 0.2, 0.4, 0.6, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.5])
SHOWN = {0.6: GRAY, 1.0: BLUE, 1.5: ORANGE}  # 図で比べるスペクトル半径と色


def make_reservoir(seed, n=N, input_scale=INPUT_SCALE):
    """スペクトル半径が1の再帰結合と、入力の重みを乱数で作る。"""
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, n))
    w /= np.abs(np.linalg.eigvals(w)).max()
    return w, input_scale * rng.uniform(-1, 1, n)


def run(reservoir, u, rhos=RHOS, start=0.0):
    """入力 u を与え、状態を返す。形は（スペクトル半径、時刻、ニューロン）。"""
    w, w_in = reservoir
    rhos = np.reshape(rhos, (-1, 1))
    x = np.full((len(rhos), len(w_in)), start)
    states = np.empty((len(rhos), len(u), len(w_in)))
    for t, value in enumerate(u):
        x = np.tanh(rhos * (x @ w.T) + w_in * value)
        states[:, t] = x
    return states


def fit_and_predict(states, target):
    """出力の重みを前半のデータで学習し、残りのデータでの出力を返す。"""
    x = np.column_stack([states, np.ones(len(states))])
    train = slice(WASHOUT, WASHOUT + TRAIN)
    gram = x[train].T @ x[train] + RIDGE * np.eye(x.shape[1])
    w_out = np.linalg.solve(gram, x[train].T @ target[train])
    return x[WASHOUT + TRAIN :] @ w_out


def state_gap(reservoir, u, rhos):
    """最初の状態だけが違う2つの計算で、状態の差の大きさを時刻ごとに求める。"""
    gap = run(reservoir, u, rhos, start=0.5) - run(reservoir, u, rhos, start=-0.5)
    return np.sqrt((gap**2).mean(axis=-1))


# %% [markdown]
# まず、与えた入力に対するエコーステート性を調べます。$-1$ から $1$ の一様な乱数を、ステップごとに選んで入力します。
# 無限の過去からの入力は計算できないので、最初の状態だけを変えて2回計算し、2つの状態の差が消えるかを目安にします。

# %%
reservoir = make_reservoir(0)
u = np.random.default_rng(100).uniform(-1, 1, 200)
states = run(reservoir, u, [1.0])[0]
gaps = state_gap(reservoir, u, list(SHOWN))

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
for i in range(4):
    axes[0].plot(states[100:150, i], lw=1.5, color=BLUE, alpha=1 - 0.2 * i)
axes[0].set_ylim(-1, 1)
axes[0].set_xlabel("Time (steps)")
axes[0].set_ylabel("Activity")
axes[0].set_title("4 of 200 neurons (ρ = 1.0)")
for gap, (rho, color) in zip(gaps, SHOWN.items()):
    axes[1].semilogy(gap, color=color, label=f"ρ = {rho}")
axes[1].set_ylim(1e-8, 10)
axes[1].set_xlabel("Time (steps)")
axes[1].set_ylabel("Difference between states")
axes[1].legend(fontsize=9)
plt.show()

for gap, rho in zip(gaps, SHOWN):
    print(f"ρ = {rho}: 200ステップ後の差 {gap[-1]:.1e}")

assert gaps[0, -1] < 1e-12 and gaps[1, -1] < 1e-6 and gaps[2, -1] > 0.1

# %% [markdown]
# 左の図は、$\rho = 1.0$ での4個のニューロンの活動です。同じ入力を受けても、変化の仕方はニューロンごとに違います。
#
# 右の図は、最初の状態だけが違う2つの計算の差です。
#
# - **$\rho = 0.6$、$1.0$**: 差は0に近づきます。状態は、与えた入力だけで決まるようになります。差が消えるのは、$\rho = 0.6$ のほうが早いです。
# - **$\rho = 1.5$**: 同じ入力を与えても、差は消えません。状態は入力だけでは決まらず、最初の状態によって変わり続けます。
#
# 以降の実験では、最初の200ステップを、学習と評価に使いません。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# 乱数で作ったリザバーを5個使い、結果を平均します。図の薄い帯は、5個の結果の最小から最大までの範囲です。
# 学習に使った3000ステップの後の、2000ステップで評価します。
#
# ### 5.1 過去の入力を覚えていられる長さ
#
# 4節と同じ乱数の入力を与え、$k$ ステップ前の入力 $u(t-k)$ を、今の状態から思い出させます。
# 各時刻の入力は互いに無関係なので、今の入力から過去の入力は推測できません。思い出せれば、過去の入力の情報が状態に残っていたことになります。
#
# 出力の重みを $k$ ごとに学習し、出力と正解の相関係数（correlation coefficient）の2乗 $r_k^2$ を、思い出せた度合いとします。完全に思い出せれば1、まったく思い出せなければ0です。
# 記憶容量 $C$ は、これを $k$ について合計した値です。この回では $k = 60$ まで足します。
#
# $$
# C = \sum_{k=1}^{60} r_k^2
# $$

# %%
DELAYS = np.arange(1, 61)
reservoirs = [make_reservoir(seed) for seed in range(5)]


def recall(reservoir, seed):
    """遅れごとの、思い出せた度合い。形は（スペクトル半径、遅れ）。"""
    u = np.random.default_rng(100 + seed).uniform(-1, 1, WASHOUT + TRAIN + TEST)
    # 先頭には末尾の値が回り込むが、学習と評価に使わない WASHOUT の範囲に収まる
    past = np.column_stack([np.roll(u, k) for k in DELAYS])
    truth = past[-TEST:]
    scores = []
    for states in run(reservoir, u):
        output = fit_and_predict(states, past)
        covariance = ((output - output.mean(0)) * (truth - truth.mean(0))).mean(0)
        scores.append(covariance**2 / (output.var(0) * truth.var(0)))
    return np.array(scores)


scores = np.array([recall(r, seed) for seed, r in enumerate(reservoirs)])
capacity = scores.sum(axis=-1)


def plot_by_rho(ax, values):
    """スペクトル半径ごとの平均と、リザバーによる範囲を描く。"""
    ax.fill_between(RHOS, values.min(0), values.max(0), color=BLUE, alpha=0.2, lw=0)
    ax.plot(RHOS, values.mean(0), "o-", color=BLUE, ms=4)
    ax.set_xlabel("Spectral radius ρ")
    ax.set_ylim(bottom=0)


fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
for rho, color in SHOWN.items():
    score = scores[:, RHOS == rho].mean(axis=(0, 1))
    axes[0].plot(DELAYS, score, color=color, label=f"ρ = {rho}")
axes[0].set_xlabel("Delay k (steps)")
axes[0].set_ylabel("Recall $r_k^2$")
axes[0].legend(fontsize=9)
plot_by_rho(axes[1], capacity)
axes[1].set_ylabel("Memory capacity C")
plt.show()

for rho, c in zip(RHOS, capacity.mean(0)):
    print(f"ρ = {rho:.1f}: 記憶容量 {c:.1f}")

best = RHOS[capacity.mean(0).argmax()]
assert 0.9 <= best <= 1.2
assert capacity.max() <= N

# %% [markdown]
# 左の図は、遅れ $k$ ごとの思い出せた度合い、右の図は記憶容量です。
#
# - **$\rho = 0.6$**: 約10ステップ前まではほぼ完全に思い出せますが、その先は急に思い出せなくなります。
# - **$\rho = 1.0$**: 約20ステップ前の入力も、ある程度思い出せます。
# - **$\rho = 1.5$**: 1ステップ前の入力でも思い出せる度合いは1を下回り、遅れが長いほど下がります。回路が自分で作り出す活動が混ざり、入力の影響を読み取りにくくなるためです。
#
# 記憶容量は、$\rho = 1.1$ で最も大きく、約22です。$\rho$ がそれより小さくても大きくても下がります。
# $\rho = 0$ では再帰結合が働かず、状態は今の入力だけで決まるので、過去の入力は思い出せません。
#
# Jaegerは、入力が互いに無関係なとき、記憶容量がニューロンの数 $N$ を超えないことを示しました。
# ここでの記憶容量は、$N = 200$ の約1割です。$\tanh$ による変形が加わるため、線形な回路の場合より、過去の入力を重みつきの和で取り出しにくくなります。

# %% [markdown]
# ### 5.2 時系列の予測
#
# 次に、規則のある時系列の、30ステップ先の値を予測します。Mackey-Glass方程式（Mackey-Glass equation）の解を使います。
#
# $$
# \frac{ds}{dt} = \frac{0.2\, s(t - 17)}{1 + s(t - 17)^{10}} - 0.1\, s(t)
# $$
#
# MackeyとGlassが1977年に、血液の細胞が作られる量の変化などを調べるために発表した式です。
# 今の変化が17だけ前の値によって決まるので、予測には過去の情報が役立ちます。
# 波に似た変化を繰り返しますが、同じ形には戻りません。時系列の予測の方法を比べるときに、よく使われます。
#
# 式は、101と同じくオイラー法（Euler method）で解きます。リザバーには、各時刻の値から平均を引いたものを1つずつ入力します。過去の値をまとめて与えることはしません。
# 出力の重みは、今の状態から30ステップ先の値を出すように学習します。

# %%
HORIZON = 30  # 何ステップ先を予測するか


def mackey_glass(n):
    """Mackey-Glass方程式をオイラー法で解き、時間1ごとの値から平均を引いて返す。"""
    dt = 0.1
    lag, every, skip = round(17 / dt), round(1 / dt), 500
    s = np.full(lag + (skip + n) * every, 1.2)
    for t in range(lag, len(s) - 1):
        past = s[t - lag]
        s[t + 1] = s[t] + dt * (0.2 * past / (1 + past**10) - 0.1 * s[t])
    s = s[lag::every][skip:]
    return s - s.mean()


series = mackey_glass(WASHOUT + TRAIN + TEST + HORIZON)
u, future = series[:-HORIZON], series[HORIZON:]
truth = future[-TEST:]


def prediction_error(forecasts):
    """予測誤差を、時刻について平均して求める。"""
    return np.sqrt(((forecasts - truth) ** 2).mean(axis=-1)) / truth.std()


# 形は（リザバー、スペクトル半径、時刻）
forecasts = np.array(
    [[fit_and_predict(s, future) for s in run(r, u)] for r in reservoirs]
)
errors = prediction_error(forecasts)

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
axes[0].plot(truth[:200], color="black", lw=1.2, label="Actual value")
for rho, color in {0.0: GRAY, 1.0: BLUE}.items():
    output = forecasts[0, RHOS == rho][0]
    label = f"Prediction (ρ = {rho:.1f})"
    axes[0].plot(output[:200], "--", color=color, lw=1.8, label=label)
axes[0].set_ylim(-0.75, 0.75)
axes[0].set_xlabel("Time (steps)")
axes[0].set_ylabel("Value 30 steps ahead")
axes[0].legend(fontsize=8, ncols=3, loc="upper center", columnspacing=1)
plot_by_rho(axes[1], errors)
axes[1].set_ylabel("Prediction error")
plt.show()

for rho, e in zip(RHOS, errors.mean(0)):
    print(f"ρ = {rho:.1f}: 予測誤差 {e:.3f}")
best = RHOS[errors.mean(0).argmin()]
assert 0.9 <= best <= 1.1
assert errors[:, 0].min() > 5 * errors[:, RHOS == 1.0].max()

# %% [markdown]
# 左の図は、リザバーの1個による30ステップ先の予測です。黒の実線（Actual value）は正解、つまり実際の30ステップ先の値です。破線（Prediction）は予測です。右の図は、予測誤差と $\rho$ の関係です。
#
# - **$\rho = 0$**: 今の値だけから予測するので、誤差は約0.78と大きいです。同じ値でも、上がる途中か下がる途中かを区別できません。
# - **$\rho = 1.0$**: 誤差は約0.04まで下がり、予測は正解とほぼ重なります。過去の値を別に与えなくても、必要な情報が状態に残っています。
# - **$\rho$ が1を超える場合**: 誤差は急に大きくなります。
#
# 5.1節では、$\rho = 1.1$ でも記憶容量が大きいままでした。予測誤差のほうは、$\rho = 1.0$ の約6倍になります。
#
# 2つの入力は、強さも、時間変化の仕方も違います。ここでは、強さの影響を調べます。
# Mackey-Glass方程式の解の標準偏差は約0.23で、5.1節の乱数の約0.58より小さい値です。
# そこで、解を定数倍して標準偏差を乱数とそろえ、$\rho = 1.1$ での状態の差と予測誤差を、元の強さの場合と比べます。

# %%
STRONG = 1 / np.sqrt(3) / u.std()  # -1 から 1 の一様な乱数と、標準偏差をそろえる倍率
results = {}
for name, signal in [("元の強さ", u), ("乱数と同じ強さ", STRONG * u)]:
    gap = [state_gap(r, signal[:1000], [1.1])[0, -200:].mean() for r in reservoirs]
    output = [fit_and_predict(run(r, signal, [1.1])[0], future) for r in reservoirs]
    results[name] = np.median(gap), prediction_error(np.array(output)).mean()
    print(f"{name}: 状態の差 {results[name][0]:.1e}、予測誤差 {results[name][1]:.3f}")

weak, strong = results.values()
assert weak[0] > 0.1 and strong[0] < 1e-2
assert strong[1] < weak[1] / 2

# %% [markdown]
# 状態の差は、4節と同じように、最初の状態だけを変えた2つの計算の差です。800ステップ以降の平均を求め、リザバー5個の中央値を示しました。
#
# 元の強さでは、最初の状態による差が残ります。入力を強めると、差は大きく減り、予測誤差も下がります。
# 3.3節で見たように、入力が強いほど活動が大きくなり、再帰結合の働きが弱まるので、その入力に対するエコーステート性が成り立ちやすくなるためです。
#
# つまり、最初の状態の影響が残り始める $\rho$ は、回路だけでなく入力によっても変わります。$\rho$ は、使う入力に合わせて選ぶ必要があります。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **入力の強さ**: 入力の重みの範囲を、0.5 から 0.05 と 2 に変えてください。`RHOS` の範囲で、記憶容量と、記憶容量が最も大きくなる $\rho$ は、どう変わるでしょうか。
# 2. **ニューロンの数**: ニューロンを50個、100個、400個に変えてください。記憶容量は、ニューロンの数に比例して増えるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `recall(make_reservoir(0, input_scale=0.05), 0).sum(axis=-1)` で、`RHOS` の順に並んだ記憶容量が得られます。
#    入力が弱いと、活動が小さくなり、$\tanh$ は直線に近づきます。3.3節の近似が合いやすいのは、どちらの場合でしょうか。
#    $\rho$ が1を超えたときの下がり方も比べてください。
# 2. `recall(make_reservoir(0, n=400), 0).sum(axis=-1)` で計算します。
#    $N$ は記憶容量の上限です。$\tanh$ による変形があるとき、上限にどれだけ近づけるかを、$N$ ごとに比べてください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **結合を学習しない回路で、時系列を処理できるか。**
# できます。再帰結合によって過去の入力の影響が活動に残るので、出力の重みを学習するだけで、過去の入力を思い出し、時系列の先の値を予測できます。
#
# - 出力の重みは、リッジ回帰で、連立方程式を1回解くだけで求められます。
# - 再帰結合が弱すぎると、過去の入力の影響がすぐに消えます。強すぎると、回路が自分で作り出す活動に紛れます。
# - この回の2つの課題では、スペクトル半径が1に近いときに、記憶容量が最も大きく、予測誤差が最も小さくなりました。
# - リザバーには、状態が過去から今までの入力だけで決まる性質（エコーステート性）が求められます。$\rho$ が1を超えると、この性質が成り立つかどうかは、与える入力によって変わります。
#
# この回のモデルは、活動を連続値で表し、スパイク（spike）を計算しません。
# Maassらは2002年に、スパイクを使う回路で同じ考え方を示し、リキッドステートマシン（liquid state machine）と呼びました。
#
# また、出力の重みの学習には、正解と、すべての時刻の状態をまとめて使いました。脳が読み取り方をどう学ぶかは、このモデルでは説明していません。
#
# ### 参考文献
#
# - Mackey and Glass, "Oscillation and chaos in physiological control systems", *Science*, 197(4300), 1977
# - Jaeger, "The 'echo state' approach to analysing and training recurrent neural networks", GMD Report 148, 2001
# - Jaeger, "Short term memory in echo state networks", GMD Report 152, 2002
# - Maass, Natschläger and Markram, "Real-time computing without stable states: a new framework for neural computation based on perturbations",
#   *Neural Computation*, 14(11), 2002
# - Jaeger and Haas, "Harnessing nonlinearity: predicting chaotic systems and saving energy in wireless communication",
#   *Science*, 304(5667), 2004
# - Nikolić, Häusler, Singer and Maass, "Distributed fading memory for stimulus properties in the primary visual cortex",
#   *PLoS Biology*, 7(12), 2009
# - Yildiz, Jaeger and Kiebel, "Re-visiting the echo state property", *Neural Networks*, 35, 2012
# - Manjunath and Jaeger, "Echo state property linked to an input: exploring a fundamental characteristic of recurrent neural networks",
#   *Neural Computation*, 25(3), 2013
