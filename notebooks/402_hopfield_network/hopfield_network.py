# %% [markdown]
# # 402 Hopfieldネットワーク
#
# **問い: 記憶を回路の安定状態として表せるか**
#
# 401では、活動に応じて重みが変わる学習則（learning rule）を調べました。
# このノートブックでは、Hebb則（Hebbian rule）で重みを決めたHopfieldネットワーク（Hopfield network）に、複数の記憶を保存します。
#
# Hopfieldネットワークは、**活動が高いか低いかの2つの状態だけをとるニューロンを、互いにつないだ回路のモデル**です。
# 各ニューロンは、ほかのニューロンからの入力に合わせて状態を変えます。どのニューロンも変わらなくなった安定状態（stable state）を、記憶とみなします。
#
# 記憶の一部や、ノイズ（noise）の混じった記憶から元の記憶を取り出せるか、いくつまで保存できるかを確かめます。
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
# **回路と記憶**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 状態 | state | $s_i$ | ニューロン $i$ の活動。活動が高いときを $+1$、低いときを $-1$ とする。全ニューロンの値の並びを、回路の状態と呼ぶ |
# | 重み | weight | $w_{ij}$ | ニューロン $j$ から $i$ への結合の強さ。負の値もとる |
# | パターン | pattern | $\xi_i^\mu$ | 記憶として保存する状態。$\mu$ は記憶の番号で、1から $P$ まで |
# | 連想記憶 | associative memory | | 一部が欠けた情報や、誤りを含む情報から、対応する記憶全体を取り出す仕組み |
# | 想起 | recall | | 手がかりから始めて、保存したパターンを取り出すこと |
#
# **回路の動き**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 安定状態 | stable state | | どのニューロンを更新しても変わらない状態 |
# | アトラクター | attractor | | 近くの状態から始めると、行き着く先になる状態 |
# | 吸引域 | basin of attraction | | あるアトラクターに行き着く、最初の状態の範囲 |
# | エネルギー | energy | $E$ | 回路の状態ごとに決まる値。更新しても増えることがない。物理的なエネルギーや、脳の消費エネルギーではない |
# | 重なり | overlap | $m$ | 2つの状態がどれだけ一致するかを表す値。完全に同じなら1、無関係なら0の近く、すべて逆なら $-1$ になる |
#
# **記憶の限界**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | クロストーク | crosstalk | $c_i$ | ほかの記憶が、想起に与える影響 |
# | 負荷 | load | $\alpha = P / N$ | ニューロン1個あたりの、保存した記憶の数 |
# | 記憶容量 | storage capacity | $\alpha_c$ | 想起できる負荷の上限 |

# %% [markdown]
# ## 2. 考え方
#
# ### 記憶を保存し、取り出す
#
# すべてのニューロンを互いにつないだ回路を考えます。記憶は、どのニューロンの活動が高く、どれが低いかというパターンで表します。
#
# - **保存**: パターンの中で、活動が同じ2つのニューロンの重みを増やし、異なる2つの重みを減らす。
# - **想起**: 手がかりを最初の状態として与える。その後は、各ニューロンが、ほかのニューロンからの入力に合わせて自分の状態を決め直す。
#
# 手がかりの大部分が正しければ、誤っているニューロンにも、正しい状態に向かう入力が多く届きます。
# そのため、誤りが直り、保存したパターンに近づくと予想できます。
# パターンに達すると、どのニューロンも状態を変えなくなります。このとき、記憶は回路の安定状態になっています。
#
# コンピュータのメモリは、番地を指定してデータを読み出します。
# この回路では、記憶の内容の一部を与えると、残りの部分が得られます。
#
# ### 記憶の数に限界がある理由
#
# 記憶ごとに別の重みを用意するわけではありません。すべての記憶を、同じ重みに足し合わせて保存します。
# 記憶が増えると、ほかの記憶の影響が大きくなり、正しい状態に向かう入力を打ち消すことがあります。
# 5.1節で手がかりの誤りの量を、5.2節で記憶の数を変えて調べます。
#
# ### 実際の脳との関係
#
# 海馬（hippocampus）のCA3と呼ばれる領域では、興奮性ニューロン（excitatory neuron）が互いに結合しています。
# この結合が連想記憶に使われるという仮説があり、次のような実験結果が報告されています。
#
# - 2002年に、CA3のNMDA（N-Methyl-D-Aspartate、N-メチル-D-アスパラギン酸）受容体を欠くマウスの実験が報告された。
#   このマウスは、場所の手がかりがそろっていれば目的地を思い出せたが、手がかりを減らすと成績が落ちた。
# - 2016年に、ラットのCA3の結合を調べた研究が報告された。結合の確率は平均で約1%と低かったが、それを取り入れたモデルで、
#   手がかりの一部から記憶全体を取り出せた。
#
# ただし、この回のモデルは、実際の回路を大きく単純化しています。
#
# - 状態は2種類だけで、スパイク（spike）や膜電位（membrane potential）は計算しない。
# - すべてのニューロンを互いにつなぎ、どの組でも両方向の重みを等しくする。
# - 1つのニューロンが、相手によって正の重みも負の重みも持つ。実際には、興奮性ニューロンと抑制性ニューロン（inhibitory neuron）に分かれている。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 状態の更新と重み
#
# $N$ 個のニューロンから1個ずつ選び、次の式で状態を更新します。
#
# $$
# h_i = \sum_{j} w_{ij} s_j, \qquad
# s_i \leftarrow \begin{cases} +1 & (h_i \geq 0) \\ -1 & (h_i < 0) \end{cases}
# $$
#
# $h_i$ は、ニューロン $i$ に届く入力の合計です。
# 重みは、保存する $P$ 個のパターンから、次の式で決めます。
#
# $$
# w_{ij} = \frac{1}{N} \sum_{\mu=1}^{P} \xi_i^\mu \xi_j^\mu \quad (i \neq j), \qquad w_{ii} = 0
# $$
#
# これは、401のHebb則 $\Delta w = \eta y x$ で、$y$ を $\xi_i^\mu$、$x$ を $\xi_j^\mu$、学習率（learning rate）$\eta$ を $1/N$ とし、
# パターンごとに1回ずつ重みを変えた結果と同じです。
# 401の3.1節と同じく活動の増減を正と負で表すので、重みは減ることもあります。
#
# ### 3.2 更新を続けると、必ず安定状態に落ち着く
#
# 回路の状態のエネルギーを、次の式で定めます。
#
# $$
# E = -\frac{1}{2} \sum_{i, j} w_{ij} s_i s_j
# $$
#
# 重みが正の2つのニューロンが同じ状態のとき、または、重みが負の2つが異なる状態のときに、エネルギーは低くなります。
#
# ニューロン $i$ の状態が $s_i$ から $s_i'$ に変わったとします。
# $w_{ij} = w_{ji}$ と $w_{ii} = 0$ を使うと、エネルギーの変化は次のようになります。
#
# $$
# \Delta E = -(s_i' - s_i) h_i \leq 0
# $$
#
# 状態が変わるとき、$s_i' - s_i$ は $h_i$ と同じ符号になるか、$h_i = 0$ です。そのため、エネルギーは増えません。
# 変化が0になるのは、$h_i = 0$ で $-1$ から $+1$ に変わるときだけです。
# とりうる状態の数は有限なので、同じ状態を繰り返し巡ることはなく、いつかは安定状態に落ち着きます。
#
# ただし、この結果は、落ち着く先が保存したパターンであることまでは保証しません。
#
# ### 3.3 記憶が安定状態になる条件
#
# 回路の状態が、パターン $\nu$ と一致しているとします。$h_i$ に $\xi_i^\nu$ を掛けると、次の式になります。
#
# $$
# \xi_i^\nu h_i = \frac{N - 1}{N} + c_i, \qquad
# c_i = \frac{1}{N} \sum_{\mu \neq \nu} \sum_{j \neq i} \xi_i^\nu \xi_i^\mu \xi_j^\mu \xi_j^\nu
# $$
#
# 左辺が正なら、ニューロン $i$ は状態を変えません。
# 第1項は、状態を保つ働きをします。$N$ が大きければ、ほぼ1です。
# 第2項の $c_i$ がクロストークで、$-1$ より小さくなると、ニューロン $i$ の状態が誤って変わります。
#
# どのパターンも $+1$ と $-1$ を半々の確率で選んで作ると、$c_i$ は、約 $NP$ 個の $\pm 1$ の和を $N$ で割ったものになります。
# その分布は、平均0、分散（variance）$P / N = \alpha$ の正規分布（normal distribution）に近づきます。
# したがって、1個のニューロンが誤って変わる確率は、およそ次の値です。
#
# $$
# p_{error} = \frac{1}{2} \, \mathrm{erfc}\left( \frac{1}{\sqrt{2 \alpha}} \right)
# $$
#
# $\mathrm{erfc}$ は相補誤差関数（complementary error function）です。
# この確率は、記憶の数だけではなく、ニューロンの数に対する比 $\alpha$ で決まります。
#
# この式が表すのは、最初の更新での誤りだけです。誤りが生じると、ほかのニューロンへの入力も変わり、さらに誤りが増えることがあります。
# Amit、Gutfreund、Sompolinskyは1985年に、この影響も含めて計算しました。
# $N$ が十分に大きい場合、$\alpha_c \approx 0.138$ を超えると、保存したパターンの近くに安定状態がなくなります。

# %% [markdown]
# ## 4. 実装
#
# モデルの全体は、次のとおりです。図には3個のニューロンだけを描きました。
#
# ```mermaid
# flowchart LR
#     memory["保存するパターン<br>1 から P まで"]
#     cue["手がかり"]
#     subgraph net["回路（すべての組を両方向につなぐ）"]
#         s1(["ニューロン 1"])
#         s2(["ニューロン 2"])
#         sn(["ニューロン N"])
#         s1 <--> s2
#         s2 <--> sn
#         s1 <--> sn
#     end
#     out["落ち着いた状態"]
#
#     memory -.->|"Hebb則で重みを決める"| net
#     cue -->|"最初の状態にする"| net
#     net --> out
# ```
#
# 丸い箱は、状態を計算するニューロンです。四角い箱は、回路に与えるパターンと、得られる結果です。
# パターンと手がかりは先に作り、ニューロンとしては計算しません。
#
# 両向きの矢印は、同じ重みを持つ両方向の結合を表します。点線は重みの決定で、想起を始める前に1回だけ行います。
# 想起の間、重みは変えません。
#
# 時間の単位はなく、更新の回数で数えます。グラフ内の文字は英語にしています。
#
# 100個のニューロンを10×10に並べ、X、L、Zの3つの文字を保存します。

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import erfc

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()


def store(patterns):
    """パターン（記憶、ニューロン）をHebb則で保存した重みを返す。"""
    n = patterns.shape[1]
    w = patterns.T @ patterns / n
    np.fill_diagonal(w, 0)
    return w


def recall(w, start, rng, max_sweeps=200, history=None):
    """最初の状態 start（試行、ニューロン）から更新を続け、最後の状態を返す。

    全ニューロンを無作為な順に1個ずつ更新する。これを、状態が変わらなくなるか、
    max_sweeps 回に達するまで繰り返す。history にリストを渡すと、更新ごとの状態を加える。
    """
    s = np.array(start, dtype=float)
    for _ in range(max_sweeps):
        before = s.copy()
        for i in rng.permutation(len(w)):
            # 合計が0のとき、計算の誤差で負と判定されないようにする
            s[:, i] = np.where(s @ w[i] > -1e-9, 1, -1)
            if history is not None:
                history.append(s.copy())
        if np.array_equal(s, before):
            break
    return s


def overlap(a, b):
    """試行ごとに、2つの状態の重なりを返す。"""
    return (a * b).mean(axis=1)


def energy(w, s):
    """試行ごとに、状態のエネルギーを返す。"""
    return -0.5 * ((s @ w) * s).sum(axis=1)


def error_probability(load):
    """負荷 load のとき、最初の更新で1個のニューロンが誤る確率を返す（3.3節の式）。"""
    return erfc(1 / np.sqrt(2 * load)) / 2


def flip(patterns, fraction, rng):
    """各ニューロンの状態を、確率 fraction で逆にする。"""
    return patterns * np.where(rng.random(patterns.shape) < fraction, -1, 1)


LETTERS = {
    "X": "##......## ###....### .###..###. ..######.. ...####... "
    "...####... ..######.. .###..###. ###....### ##......##",
    "L": "###....... " * 7 + "########## " * 3,
    "Z": "########## ########## .......### ......###. .....###.. "
    "...###.... ..###..... .###...... ########## ##########",
}
letters = np.array(
    [
        [1.0 if c == "#" else -1.0 for c in text.replace(" ", "")]
        for text in LETTERS.values()
    ]
)

rng = np.random.default_rng(0)
w = store(letters)
targets = letters[[0, 2]]
cues = targets.copy()
cues[0] = flip(targets[:1], 0.2, rng)[0]  # Xの状態を20%の確率で逆にする
cues[1, 50:] = -1  # Zの下半分を隠す

history = [cues]
final = recall(w, cues, rng, history=history)
energies = np.array([energy(w, s) for s in history])

# 保存した文字が安定状態で、想起の間にエネルギーが増えないことを確かめる
assert np.array_equal(recall(w, letters, rng), letters)
assert np.array_equal(final, targets)
assert np.diff(energies, axis=0).max() < 1e-9

steps = [0, 30, 60, 100]
fig, axes = plt.subplots(2, 4, figsize=(8, 4.3), layout="constrained")
for row, name in enumerate(["X, 20% flipped", "Z, lower half hidden"]):
    for ax, step in zip(axes[row], steps, strict=True):
        ax.imshow(history[step][row].reshape(10, 10), cmap="Greys", vmin=-1, vmax=1)
        ax.set(xticks=[], yticks=[])
        ax.spines[:].set_visible(True)
        if row == 0:
            ax.set_title(f"{step} updates")
    axes[row, 0].set_ylabel(name)
plt.show()

fig, ax = plt.subplots(figsize=(5.5, 3.2), layout="constrained")
for trial, (name, color) in enumerate([("X", BLUE), ("Z", ORANGE)]):
    ax.plot(energies[:, trial], color=color, label=name)
ax.set_xlabel("Number of updates")
ax.set_ylabel("Energy")
ax.legend()
plt.show()

print("手がかりと文字の重なり:", overlap(cues, targets).round(2))
print("最後の状態と文字の重なり:", overlap(final, targets))

# %% [markdown]
# 黒が $+1$、白が $-1$ です。誤りを混ぜたXからも、下半分を隠したZからも、元の文字が得られました。
#
# 下の図のとおり、エネルギーは更新のたびに下がるか、同じ値にとどまります。
# 下がらなくなった後は、保存した文字の状態が続きます。3つの文字は、どれもこの回路の安定状態です。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ここからは、$+1$ と $-1$ を半々の確率で選んだ、無作為なパターンを保存します。3.3節の式と同じ条件です。
#
# ### 5.1 手がかりの誤りをどこまで直せるか
#
# 500個のニューロンの回路で、手がかりの状態を逆にする割合を変えます。
# 記憶の数は10、25、50の3通りです。負荷 $\alpha$ は、それぞれ0.02、0.05、0.1になります。

# %%
n = 500
flipped = np.arange(0, 0.51, 0.05)
recovered = {}
for n_patterns in [10, 25, 50]:
    patterns = rng.choice([-1.0, 1.0], (n_patterns, n))
    w = store(patterns)
    targets = np.tile(patterns, (100 // n_patterns, 1))  # 100試行
    recovered[n_patterns] = np.array(
        [overlap(recall(w, flip(targets, f, rng), rng), targets) for f in flipped]
    ).mean(axis=1)

fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
for (n_patterns, m), color in zip(recovered.items(), [BLUE, ORANGE, GRAY], strict=True):
    ax.plot(flipped * 100, m, "o-", color=color, ms=4, label=f"{n_patterns} patterns")
ax.plot(flipped * 100, 1 - 2 * flipped, "k:", lw=1, label="Cue")
ax.set_xlabel("Flipped neurons in cue (%)")
ax.set_ylabel("Mean overlap with memory")
ax.legend(fontsize=9)
plt.show()

for n_patterns, m in recovered.items():
    values = "、".join(f"{f:.0%} → {m[round(f / 0.05)]:.2f}" for f in [0.1, 0.3, 0.4])
    print(f"記憶 {n_patterns} 個: {values}")
assert recovered[10][6] > 0.98 and recovered[25][6] > 0.95
assert recovered[50][2] > 0.95 and recovered[50][6] < 0.9
assert all(abs(m[-1]) < 0.2 for m in recovered.values())

# %% [markdown]
# 点線は、手がかりそのものと記憶の重なりです。線が点線より上にあれば、想起によって記憶に近づいたことになります。
#
# 記憶が10個か25個なら、30%を逆にした手がかりからも、ほぼ完全に想起できます。
# 誤りがさらに増えると、別の状態に落ち着く試行が増えます。50%を逆にした手がかりは、元の記憶の情報を含まないので、想起できません。
#
# 記憶が50個になると、30%を逆にした手がかりで、想起に失敗する試行が目立ち始めます。記憶を増やすと、それぞれの記憶の吸引域が狭くなるためです。
#
# ### 5.2 いくつまで保存できるか
#
# 次に、保存したパターンそのものを最初の状態として与えます。
# パターンが安定状態か、その近くに安定状態があれば、重なりは1に近いままです。
# ニューロンの数を変え、負荷 $\alpha$ を横軸にして比べます。

# %%
ALPHA_C = 0.138
loads = np.array([0.05, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20])
networks = {100: 10, 400: 5, 1000: 3}  # ニューロンの数と、作る回路の数

final_overlap, first_error = {}, {}
for n, n_networks in networks.items():
    # 負荷ごとに、記憶20個までの重なりと、最初の更新で誤ったニューロンの割合を記録する
    final_overlap[n] = [[] for _ in loads]
    error = np.zeros((n_networks, len(loads)))
    for trial in range(n_networks):
        for k, load in enumerate(loads):
            patterns = rng.choice([-1.0, 1.0], (round(load * n), n))
            w = store(patterns)
            error[trial, k] = ((patterns @ w) * patterns < 0).mean()
            targets = patterns[:20]
            final_overlap[n][k].extend(overlap(recall(w, targets, rng), targets))
    first_error[n] = error.mean(axis=0)
retained = {n: np.array([np.mean(m) for m in ms]) for n, ms in final_overlap.items()}

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
alpha = np.linspace(0.04, 0.2, 200)
axes[0].plot(alpha, error_probability(alpha) * 100, color=GRAY, label="Theory")
axes[0].plot(loads, first_error[1000] * 100, "o", color=BLUE, label="N = 1000")
axes[0].set_ylabel("Errors at first update (%)")
for (n, m), color in zip(retained.items(), [GRAY, ORANGE, BLUE], strict=True):
    axes[1].plot(loads, m, "o-", color=color, ms=4, label=f"N = {n}")
axes[1].axvline(ALPHA_C, color="k", ls=":", lw=1, label="Theory (large N)")
axes[1].set_ylim(0, 1.05)
axes[1].set_ylabel("Mean final overlap")
for ax in axes:
    ax.set_xlabel("Load P / N")
    ax.legend(fontsize=9)
plt.show()

print(f"α = {ALPHA_C} で最初に誤る確率: {error_probability(ALPHA_C):.2%}")
for n, m in retained.items():
    values = "、".join(f"α = {loads[k]:.2f} で {m[k]:.2f}" for k in [2, 4, 7])
    print(f"N = {n}: {values}")
values = "、".join(
    f"α = {load:.2f} で {np.mean(np.array(m) > 0.9):.0%}"
    for load, m in zip(loads[4:], final_overlap[1000][4:], strict=True)
)
print(f"N = 1000 で重なりが 0.9 を超えた記憶の割合: {values}")
np.testing.assert_allclose(first_error[1000], error_probability(loads), atol=0.003)
assert all(m[2] > 0.97 for m in retained.values())
assert retained[1000][-1] < retained[400][-1] < retained[100][-1]
assert retained[1000][-1] < 0.5

# %% [markdown]
# 左の図は、最初の更新で誤る確率です。3.3節の式とよく合い、負荷とともに滑らかに増えます。
# $\alpha = 0.138$ でも、誤る確率は1%未満です。
#
# 右の図は、更新を続けた後の重なりです。
# $\alpha = 0.1$ までは、どの大きさの回路でも1に近い値を保ちます。
# $N = 1000$ の回路では、0.138を超えると重なりが急に下がり、記憶が失われます。最初の少数の誤りが、更新を続けるうちに増えるためです。
#
# 点線の0.138は、$N$ が十分に大きい場合の理論値です。
# 小さい回路では、パターンの選ばれ方によって結果がばらつくので、落ち込みは緩やかになります。
# $N$ を増やすほど、落ち込みは急になります。
#
# 限界を少し超えた負荷では、想起できる記憶とできない記憶が混在します。
# $N = 1000$ で重なりが0.9を超えた記憶は、$\alpha = 0.16$ では57%ありますが、$\alpha = 0.2$ では5%しかありません。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **結合の欠損**: 500個のニューロンに10個のパターンを保存した後、重みを無作為に選んで0にしてください。
#    割合を50%、80%、95%と変え、20%を逆にした手がかりから想起できるかを調べてください。
#    この回路でも、必ず安定状態に落ち着くと言えるでしょうか。3.2節で使った条件を確かめてください。
# 2. **保存していない安定状態**: 重みを0にする前の1の回路で、パターンの $+1$ と $-1$ をすべて逆にした状態から始めてください。
#    次に、3つのパターンの多数決で決めた状態から始めてください。それぞれ、どの状態に落ち着くでしょうか。
# 3. **似たパターン**: 500個のニューロンに、$+1$ を選ぶ確率を50%、60%、70%と変えて作ったパターンを、25個ずつ保存してください。
#    パターンそのものから始めたとき、重なりはどう変わるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `patterns = rng.choice([-1.0, 1.0], (10, 500))` と `w = store(patterns)` で、回路を作り直します。
#    `w * (rng.random(w.shape) >= 0.5)` で、重みの約50%を0にできます。このとき、$w_{ij}$ と $w_{ji}$ は別々に選ばれます。
#    1つの記憶が、特定の結合だけに保存されているのか、多数の結合に分かれて保存されているのかを考えてください。
# 2. 多数決の状態は `np.sign(patterns[:3].sum(axis=0, keepdims=True))` で作ります。
#    最後の状態と、3つのパターンそれぞれとの重なりを計算してください。
#    すべての状態を逆にしたとき、3.2節のエネルギーがどうなるかにも注目してください。
# 3. `np.where(rng.random((25, 500)) < 0.6, 1.0, -1.0)` で作ります。
#    3.3節のクロストークの平均を、$\xi_i = +1$ のニューロンと $\xi_i = -1$ のニューロンに分けて考えてください。
#    最後の状態で $+1$ が占める割合も調べてください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **記憶を回路の安定状態として表せるか。**
# 表せます。Hebb則で重みを決めると、保存したパターンやそのすぐ近くの状態が、回路の安定状態になります。ただし、記憶の数には限界があります。
#
# - 重みが両方向で等しく、1個ずつ更新するなら、エネルギーは増えず、回路は必ず安定状態に落ち着きます。
# - 記憶がアトラクターになるので、一部が欠けた手がかりや、誤りを含む手がかりから、元の記憶を想起できます。
# - 無作為なパターンでは、保存できる数はニューロンの数に比例し、大きな回路では約 $0.138N$ が上限です。
#
# この回では、手がかりを与えた後に落ち着く状態を、保存した記憶として扱いました。
# 刺激が消えた後も活動を保つワーキングメモリ（working memory）は、601で扱います。
#
# 次の501では、ニューロンの発火が外の世界の情報をどう表すかを調べます。
#
# ### 参考文献
#
# - Hopfield, "Neural networks and physical systems with emergent collective computational abilities",
#   *Proceedings of the National Academy of Sciences*, 79(8), 1982
# - Amit, Gutfreund and Sompolinsky, "Storing infinite numbers of patterns in a spin-glass model of neural networks",
#   *Physical Review Letters*, 55(14), 1985
# - Nakazawa et al., "Requirement for hippocampal CA3 NMDA receptors in associative memory recall",
#   *Science*, 297(5579), 2002
# - Guzman, Schlögl, Frotscher and Jonas, "Synaptic mechanisms of pattern completion in the hippocampal CA3 network",
#   *Science*, 353(6304), 2016
# - Gerstner et al., [Neuronal Dynamics](https://neuronaldynamics.epfl.ch/), 17章
