# %% [markdown]
# # 702 サロゲート勾配法
#
# **問い: 微分できないスパイクをどう学習させるのか**
#
# 701では、正解を使わずに、手書き数字の形を学びました。正解との誤差を減らす学習ではないので、正答率には限界がありました。
# このノートブックでは、正解との誤差が減るように、SNN（Spiking Neural Network、スパイキングニューラルネットワーク）の重みを変えます。
# 妨げになるのは、スパイク（spike）が微分できないことです。これを避けるサロゲート勾配法を実装し、701と正答率、スパイク数を比べます。
#
# 1. 主要な用語
# 2. 直感的な説明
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
# | 膜電位 | membrane potential | $v_i(t)$ | 隠れ層のニューロン $i$ の電位。この回では、静止時を0、しきい値（threshold）を1とする |
# | 発火 | firing | $z_i(t)$ | ニューロンがスパイクを出すこと。記号は、時刻 $t$ に発火すれば1、しなければ0になる値 |
# | 重み | weight | $w_{ji}$、$u_{ik}$ | 結合の強さ。$w$ は入力から隠れ層、$u$ は隠れ層から出力への重み |
# | 隠れ層 | hidden layer | | 入力と出力の間にあるニューロンの集まり |
#
# **学習**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 教師あり学習 | supervised learning | | 正解を与え、出力が正解に近づくように学ぶこと |
# | 損失 | loss | $L$ | 出力と正解のずれを表す値。小さいほどよい |
# | 勾配 | gradient | | 損失を重みで微分した値。重みをどちらに変えると損失が減るかを示す |
# | 誤差逆伝播 | backpropagation | | 出力側から入力側へ順に微分を計算し、すべての重みの勾配を求める方法 |
# | サロゲート勾配法 | surrogate gradient method | | 勾配を計算するときだけ、スパイクの微分を滑らかな関数で代用する方法 |
# | 代用の微分 | surrogate derivative | $\psi(v)$ | スパイクの微分の代わりに使う関数 |
# | 正答率 | accuracy | | 数字を正しく当てた画像の割合 |

# %% [markdown]
# ## 2. 直感的な説明
#
# ### 2.1 スパイクが学習を妨げる理由
#
# 誤差逆伝播は、「重みを少し増やすと、損失はどれだけ変わるか」を調べ、損失が減る向きに重みを変えます。
#
# 隠れ層のニューロンが発火するかどうかは、膜電位がしきい値を超えたかどうかだけで決まります。
# 重みを少し変えても、膜電位がしきい値をまたがなければ、スパイクは変わりません。このとき、損失も変わらず、勾配は0です。
# 重みがちょうど境目にあると、スパイクが突然現れたり消えたりするので、勾配を決められません。
#
# このため、そのままでは、隠れ層の重みをどちらに変えればよいかが分かりません。
#
# ### 2.2 微分だけを代用する
#
# 発火しなかったニューロンでも、膜電位がしきい値に近ければ、重みを少し増やすだけで発火します。
# 0という微分には、この「あとどれくらいで発火するか」という情報がありません。
#
# サロゲート勾配法は、膜電位がしきい値に近いほど大きくなる関数を、微分の代わりに使います。
#
# - **発火の計算**: 変えない。スパイクは0か1のままである。
# - **勾配の計算**: スパイクの微分が出てくる箇所だけを、代用の微分に置き換える。
#
# 得られる値は、本当の勾配ではありません。それでも損失を減らせるかどうかを、5.1節で確かめます。
#
# ### 2.3 701との違い
#
# 701と702は、次の点が違います。
#
# | | 701 | 702 |
# | --- | --- | --- |
# | 学習の種類 | 教師なし学習（unsupervised learning） | 教師あり学習 |
# | 正解の使い方 | 学習の後に、担当の数字を決めるときだけ | 重みを変えるとき |
# | 重みの変え方 | STDP（Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性） | サロゲート勾配法 |
# | 重みの変化を決めるもの | そのニューロンの発火と、届いた入力 | 出力の誤差を、時間を遡って伝えた値 |
# | ニューロンどうしの関係 | 側抑制（lateral inhibition）で抑え合う | 隠れ層のニューロンどうしは結合しない |
#
# 学習の種類と重みの変え方は、別々に選べます。この表の組み合わせは、決まったものではありません。
# サロゲート勾配法に必要なのは、減らしたい損失です。この回では正解とのずれを損失にするので、教師あり学習になります。
# たとえば、入力をどれだけ復元できないかを損失にすれば、正解を使わない教師なし学習になります。
# STDPも、報酬（reward）の信号と組み合わせれば、報酬からの学習に使えます。
#
# この回で使う、時間を遡って誤差を伝える方法は、脳の仕組みを再現するものではなく、SNNを学習させるための計算方法です。
# 脳が誤差逆伝播に近いことをできるかどうかは、703で扱います。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 モデル
#
# 隠れ層のニューロンは、101のLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルです。
# 入力 $j$ から時刻 $t$ にスパイクが届けば $x_j(t) = 1$、届かなければ0とします。
#
# $$
# v_i(t) = \alpha\, v_i(t-1)\, [1 - z_i(t-1)] + \sum_j w_{ji}\, x_j(t), \qquad
# z_i(t) = \Theta\left( v_i(t) - 1 \right)
# $$
#
# $\Delta t$ は1ステップの時間、$\tau$ は膜時定数（membrane time constant）で、$\alpha = e^{-\Delta t / \tau}$ は、1ステップで膜電位が残る割合です。
# 発火すると $1 - z_i = 0$ になり、膜電位は0に戻ります。
# $\Theta$ は、0以上なら1、負なら0になる階段関数（step function）です。式を簡単にするため、不応期（refractory period）は省きます。
#
# 出力は、隠れ層のスパイク数 $n_i = \sum_t z_i(t)$ を、重みをつけて足した値です。数字 $k$ の確率を、次の式で求めます。
#
# $$
# o_k = \sum_i u_{ik}\, n_i, \qquad p_k = \frac{e^{o_k}}{\sum_m e^{o_m}}
# $$
#
# 正解の数字を $c$ とし、損失を $L = -\log p_c$ とします。この損失を、交差エントロピー（cross entropy）と呼びます。
#
# ### 3.2 スパイクの微分
#
# 出力側の重み $u$ の勾配は、問題なく求められます。$y_k$ は、$k$ が正解なら1、それ以外は0です。
#
# $$
# \frac{\partial L}{\partial u_{ik}} = (p_k - y_k)\, n_i
# $$
#
# 入力側の重み $w$ の勾配を求めるには、膜電位からスパイクへの微分が必要です。
#
# $$
# \frac{\partial z_i(t)}{\partial v_i(t)} = \Theta'(v_i(t) - 1) = \begin{cases} 0 & (v_i(t) \neq 1) \\ \text{定まらない} & (v_i(t) = 1) \end{cases}
# $$
#
# ほぼすべての場合に0なので、$w$ の勾配も0になり、学習が進みません。そこで、次の関数で代用します。
#
# $$
# \frac{\partial z_i(t)}{\partial v_i(t)} \approx \psi(v_i(t)) = \frac{1}{\left( 1 + \beta\, |v_i(t) - 1| \right)^2}
# $$
#
# しきい値で最大の1になり、離れるほど小さくなります。$\beta$ が大きいほど、しきい値の近くだけで大きくなります。
# ZenkeとGanguliが2018年の論文で使った形です。
#
# ### 3.3 時間を遡る計算
#
# ある時刻の膜電位は、次の時刻の膜電位にも影響します。そこで、損失を膜電位で微分した値 $g_i(t) = \partial L / \partial v_i(t)$ を、
# 最後の時刻から順に求めます。
#
# $$
# g_i(t) = \psi(v_i(t)) \sum_k (p_k - y_k)\, u_{ik}
# + \alpha \left[ 1 - z_i(t) - v_i(t)\, \psi(v_i(t)) \right] g_i(t+1)
# $$
#
# 1項目は、時刻 $t$ のスパイクが出力に与える影響です。2項目は、膜電位が次の時刻に残ることによる影響です。
# 2項目の中の $\psi$ は、発火によって膜電位が0に戻ることから生じます。
#
# 最後の時刻より後の $g_i$ は0とします。入力側の重みの勾配は、次のとおりです。
#
# $$
# \frac{\partial L}{\partial w_{ji}} = \sum_t g_i(t)\, x_j(t)
# $$
#
# このように時間を遡る誤差逆伝播を、BPTT（Backpropagation Through Time、通時的誤差逆伝播）と呼びます。
# 実際の計算は、PyTorchの自動微分（automatic differentiation）に任せます。4節で、上の式と結果が一致することを確かめます。

# %% [markdown]
# ## 4. 実装
#
# モデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     spikes["入力のスパイク列 64本<br>（乱数で作成）"] -->|"重み w"| hidden(["隠れ層<br>LIF 100個"])
#     hidden -->|"スパイク数 × 重み u"| out(["出力 10個<br>数字ごとの確率"])
#     out --> loss["損失"]
#     label["正解"] --> loss
#     loss -.->|"勾配（代用の微分を使う）"| hidden
# ```
#
# 丸い箱は計算するニューロンと変数、四角い箱は入力、正解、損失です。
# 実線の矢印は信号の流れです。点線の矢印は、時間を遡って勾配を伝える流れを表します。勾配は、$w$ と $u$ の両方の更新に使います。
# 入力のスパイク列は、乱数で先に作り、ニューロンとしては計算しません。出力は発火せず、確率だけを計算します。
#
# 701と条件をそろえます。画像とその分け方、入力の発火率（firing rate）、画像を見せる時間（50 ms）、膜時定数（10 ms）は同じです。
# 701の出力ニューロンと同じ100個を、隠れ層に置きます。
#
# 重みは、64枚の画像ごとに勾配を平均し、Adamという方法で更新します。1297枚を1回ずつ見せることを、1エポック（epoch）と数えます。
# グラフ内の文字は英語にしています。

# %%
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch.nn.functional import cross_entropy

from neurons.digits import encode, load_digit_split
from neurons.plotting import BLUE, GRAY, INK, ORANGE, apply_style

apply_style()
torch.set_num_threads(1)  # 行列が小さいので、1スレッドで十分に速い

ALPHA = float(np.exp(-1 / 10))  # 1ステップ 1 ms、膜時定数 10 ms
BATCH = 64
N_EPOCHS = 10

x_train, x_test, y_train, y_test = load_digit_split()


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
    w = rng.normal(0, 0.05, (x_train.shape[1], n_hidden))
    u = rng.normal(0, 0.01, (n_hidden, 10))
    return [torch.tensor(a, dtype=torch.float32, requires_grad=True) for a in (w, u)]


# 自動微分の勾配が、3.3節の式と一致することを確かめる
rng = np.random.default_rng(0)
w, u = initial_weights(100, rng)
x, y = to_spikes(x_train[:20], rng), torch.as_tensor(y_train[:20])
v, z = hidden_spikes(x, w, beta=10.0)
output = z.sum(dim=0) @ u
cross_entropy(output, y, reduction="sum").backward()
with torch.no_grad():
    error = output.softmax(dim=1) - torch.eye(10)[y]
    psi = surrogate(v, 10.0)
    g, grad_w = torch.zeros_like(v[0]), torch.zeros_like(w)
    for t in reversed(range(len(x))):
        g = psi[t] * (error @ u.T) + ALPHA * (1 - z[t] - v[t] * psi[t]) * g
        grad_w += x[t].T @ g
np.testing.assert_allclose(w.grad, grad_w, rtol=1e-3, atol=1e-5)
assert w.grad.abs().max() > 1e-3

line = torch.linspace(-0.5, 2.5, 601)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.3), layout="constrained")
axes[0].plot(line, (line >= 1).float(), color=INK)
axes[0].set_ylabel("Spike z")
axes[0].set_title("Used to compute spikes")
BETA_STYLES = {
    0.1: (GRAY, "-"),
    1.0: (BLUE, "--"),
    10.0: (BLUE, "-"),
    100.0: (ORANGE, "-"),
}
for beta, (color, ls) in BETA_STYLES.items():
    axes[1].plot(line, surrogate(line, beta), color=color, ls=ls, label=f"β = {beta:g}")
axes[1].set_ylabel("Surrogate derivative ψ")
axes[1].set_title("Used to compute gradients")
axes[1].legend(fontsize=9, loc="center left", bbox_to_anchor=(1, 0.5))
for ax in axes:
    ax.set_xlabel("Membrane potential v")
plt.show()

# %% [markdown]
# 左の図は、発火の計算に使う階段関数です。しきい値の1より下では0、上では1で、どちらも平らなので、本当の微分は0です。
#
# 右の図は、勾配の計算に使う代用の微分です。しきい値から離れていても、0より大きい値になります。
# そのため、発火しなかった時刻にも、重みをどちらに変えればよいかが伝わります。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 代用の微分を使うと、隠れ層も学習できる
#
# 本当の微分（0）を使う場合と、代用の微分を使う場合を比べます。
# 代用の微分は $\beta$ を0.1から100まで変え、どれくらいの広がりが必要かを調べます。最初の重みと画像の順番は、すべて同じです。
#
# この節だけは、隠れ層を20個に減らします。100個あると、乱数のままの $w$ でも、出力側の重み $u$ の学習だけで約90%まで見分けられ、
# 隠れ層を学習した効果が見えにくいためです。


# %%
def evaluate(w, u, rng):
    """テスト用の画像での正答率と、画像1枚あたりの隠れ層のスパイク数を返す。"""
    with torch.no_grad():
        counts = hidden_spikes(to_spikes(x_test, rng), w, None)[1].sum(dim=0)
        correct = (counts @ u).argmax(dim=1).numpy() == y_test
    return correct.mean(), counts.sum(dim=1).mean().item()


def train(n_hidden=100, beta=10.0, penalty=0.0, warmup=4, seed=0):
    """重みを学習し、エポックごとの正答率とスパイク数、学習の前後の w を返す。

    penalty は、スパイク1回あたりの損失。warmup エポックの後から加える。
    """
    rng = np.random.default_rng(seed)
    w, u = initial_weights(n_hidden, rng)
    w_start = w.detach().clone()
    optimizer = torch.optim.Adam([w, u], lr=0.005)
    history = [evaluate(w, u, rng)]
    for epoch in range(N_EPOCHS):
        order = rng.permutation(len(x_train))
        for batch in np.split(order, range(BATCH, len(order), BATCH)):
            _, z = hidden_spikes(to_spikes(x_train[batch], rng), w, beta)
            counts = z.sum(dim=0)
            loss = cross_entropy(counts @ u, torch.as_tensor(y_train[batch]))
            if epoch >= warmup:
                loss = loss + penalty * counts.sum(dim=1).mean()
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        history.append(evaluate(w, u, rng))
    accuracy, spikes = np.array(history).T
    return {"accuracy": accuracy, "spikes": spikes, "w": [w_start, w.detach()]}


def gradient_size(beta):
    """学習の前の重みで、w の勾配の絶対値の平均を求める。"""
    rng = np.random.default_rng(0)
    w, u = initial_weights(20, rng)
    _, z = hidden_spikes(to_spikes(x_train, rng), w, beta)
    cross_entropy(z.sum(dim=0) @ u, torch.as_tensor(y_train)).backward()
    return w.grad.abs().mean().item()


styles = {None: (GRAY, ":"), **BETA_STYLES}
by_beta = {beta: train(n_hidden=20, beta=beta) for beta in styles}

fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
for beta, (color, ls) in styles.items():
    result = by_beta[beta]
    name = "True derivative (0)" if beta is None else f"Surrogate, β = {beta:g}"
    ax.plot(result["accuracy"], color=color, ls=ls, label=name)
    change = (result["w"][1] - result["w"][0]).abs().mean()
    print(
        f"{name}: 正答率 {result['accuracy'][-1]:.1%}、w の変化の平均 {change:.3f}、"
        f"学習の前の勾配の大きさ {gradient_size(beta):.1e}"
    )
ax.set_xlabel("Epoch")
ax.set_ylabel("Test accuracy")
ax.set_ylim(0, 1)
ax.legend(fontsize=9, loc="center left", bbox_to_anchor=(1, 0.5))
plt.show()

final = {beta: result["accuracy"][-1] for beta, result in by_beta.items()}
assert torch.equal(*by_beta[None]["w"])
assert min(final[1.0], final[10.0], final[100.0]) > 0.85
assert max(final[None], final[0.1]) < 0.65
assert gradient_size(0.1) > 1e6 * gradient_size(1.0)

# %% [markdown]
# 横軸の0は、学習の前を表します。
#
# - **本当の微分（灰色の点線）**: $w$ がまったく変わりません。学習できるのは出力側の $u$ だけなので、正答率は低いままです。
# - **$\beta$ が1から100（青とオレンジ）**: $w$ も学習でき、正答率は90%を超えます。
#   この範囲では $\psi$ の広がりが大きく違いますが、最後の正答率の差はわずかです。
# - **$\beta = 0.1$（灰色の実線）**: $w$ は変わりますが、正答率は低いままです。学習の前から、勾配がほかの場合より桁違いに大きくなっています。
#
# $\beta = 0.1$ で勾配が大きくなる原因は、3.3節の $g_i(t)$ の2項目にあります。
# $g_i(t+1)$ に掛かる係数は $\alpha [1 - z_i(t) - v_i(t)\, \psi(v_i(t))]$ です。$\psi$ が広いと、膜電位が大きく負のときにも $\psi$ が0に近づかず、
# 係数が1を超えます。このため、時刻を遡るたびに勾配が大きくなります。
#
# 代用の微分は、本当の微分に近い必要も、特定の広がりである必要もありません。ただし、このモデルでは、広すぎると勾配が大きくなりすぎて学習できません。
# ZenkeとVogelsも2021年に、関数の形を変えても学習できる一方、広がりの選び方は結果に大きく影響しうることを報告しています。

# %% [markdown]
# ### 5.2 701より正答率が高く、多いスパイクは罰則で減らせる
#
# 隠れ層を100個に戻し、701と比べます。701は、正答率84.6%、画像1枚あたりのスパイク数6.5でした。
# どちらも、100個のLIFニューロンが、50 msの間に出したスパイクを数えます。
#
# 損失には、スパイク数を減らす項がありません。そこで、次の罰則（penalty）を加えた学習も行います。
# $\lambda$ は罰則の強さです。
#
# $$
# L = -\log p_c + \lambda \sum_i n_i
# $$
#
# 強い罰則を最初から加えると、数字を見分けられるようになる前に発火がほとんどなくなり、学習が進みません。
# そこで、どの $\lambda$ でも、4エポックの後から加えます。

# %%
penalties = [0.0, 0.001, 0.003, 0.01, 0.02]
by_penalty = {penalty: train(penalty=penalty) for penalty in penalties}
accuracy = [by_penalty[penalty]["accuracy"][-1] for penalty in penalties]
spikes = [by_penalty[penalty]["spikes"][-1] for penalty in penalties]
STDP_ACCURACY, STDP_SPIKES = 0.846, 6.5  # 701の5.1節の結果

fig, ax = plt.subplots(figsize=(6.5, 3.8), layout="constrained")
ax.semilogx(
    spikes, accuracy, "o-", color=BLUE, label="702: surrogate gradient (numbers: λ)"
)
for penalty, n, a in zip(penalties, spikes, accuracy, strict=True):
    ax.annotate(
        f"{penalty:g}",
        (n, a),
        xytext=(0, -16),
        textcoords="offset points",
        ha="center",
        fontsize=8,
        color=GRAY,
    )
ax.plot(STDP_SPIKES, STDP_ACCURACY, "s", color=ORANGE, label="701: STDP")
ax.set_xlim(4, 500)
ax.set_xticks(
    [5, 10, 20, 50, 100, 200, 500], ["5", "10", "20", "50", "100", "200", "500"]
)
ax.minorticks_off()
ax.set_ylim(0.7, 1)
ax.set_xlabel("Spikes per image")
ax.set_ylabel("Test accuracy")
ax.legend(fontsize=9, loc="lower right")
plt.show()

print(f"701: 正答率 {STDP_ACCURACY:.1%}、スパイク数 {STDP_SPIKES}")
for penalty, n, a in zip(penalties, spikes, accuracy, strict=True):
    print(f"702、λ = {penalty:g}: 正答率 {a:.1%}、スパイク数 {n:.1f}")
assert min(accuracy) > STDP_ACCURACY + 0.04
assert np.all(np.diff(spikes) < 0) and spikes[0] > 10 * spikes[-1]

# %% [markdown]
# 横軸は画像1枚あたりのスパイク数で、対数目盛です。青い点の下の数字は $\lambda$ です。
#
# - **正答率**: どの強さの罰則でも、701より高くなりました。正解との誤差を減らすように、$w$ も変えられるためです。
# - **スパイク数**: 罰則がないと、701よりずっと多くなります。罰則を加えると、正答率をほぼ保ったまま、10分の1以下に減らせます。
#   それでも、701のスパイク数のほうが少なく、約半分です。701では、側抑制によって、1枚の画像で発火するニューロンが少数に絞られます。
#
# 罰則のない学習では、スパイクの多くが、数字を見分けるために必要ではなかったことになります。
#
# ただし、この比較は、STDPとサロゲート勾配法の優劣を決めるものではありません。正解の有無と、重みの変え方が、同時に違うためです。702は、学習用の1297枚すべての正解と、時間を遡る計算を使います。
# 701は、どちらも使わずに重みを変えます。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **代用の微分の形**: `surrogate` を、しきい値から離れると0になる三角形の関数 $\max(0,\ 1 - 2|v - 1|)$ に変えてください。
#    隠れ層が20個のとき、正答率は変わるでしょうか。
# 2. **発火しないニューロン**: 1の三角形の関数と、元の関数のそれぞれで、`w` の最初の値を0.01倍にして学習させてください。
#    学習の前に1回も発火しないとき、`w` の勾配はどうなるでしょうか。
# 3. **罰則を加える時期**: 5.2節の $\lambda = 0.02$ で、`warmup` を0にして、最初から罰則を加えてください。スパイク数と正答率はどうなるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `(1 - 2 * (v - 1).abs()).clamp(min=0)` で計算できます。`train(n_hidden=20)` の結果を、元の関数の場合と比べてください。
# 2. `initial_weights` の中で、`w` の標準偏差0.05を0.0005に変えます。膜電位がほぼ0のとき、2つの関数の値はいくつになるでしょうか。
#    3.3節の式で、$\psi$ がすべて0なら、$g_i(t)$ がどうなるかを考えてください。
# 3. `train(penalty=0.02, warmup=0)` で計算し、`spikes` と `accuracy` の変化をエポックごとに見ます。
#    すべてのスパイクがなくなると、出力側の重みの勾配はどうなるでしょうか。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **微分できないスパイクをどう学習させるのか。**
# 発火の計算は変えず、勾配を計算するときだけ、スパイクの微分を滑らかな関数で代用します。
#
# - スパイクの本当の微分はほぼすべての場合に0なので、そのままでは隠れ層の重みが変わりません。
# - 代用の微分は、膜電位がしきい値に近いほど大きな値になり、重みをどちらに変えればよいかを伝えます。
# - 代用の微分の広がりは、広い範囲から選べます。ただし、大きすぎると、時間を遡るたびに勾配が大きくなり、学習できません。
# - 正答率は701より高くなりました。スパイク数を減らす罰則を加えると、正答率をほぼ保ったまま、スパイクを大きく減らせます。
#
# この方法は、出力の誤差を、時間を遡って各ニューロンに伝えます。そのために、すべての時刻の膜電位とスパイクを記録しておきます。
# シナプス（synapse）の両側の情報だけで重みが変わる701の学習則とは、大きく異なります。
#
# 次の703では、時間を遡らない学習則で、702にどこまで近づけるかを調べます。
#
# ### 参考文献
#
# - Bohte, "Error-backpropagation in networks of fractionally predictive spiking neurons",
#   *Artificial Neural Networks and Machine Learning – ICANN 2011*, 2011
# - Zenke and Ganguli, "SuperSpike: supervised learning in multilayer spiking neural networks", *Neural Computation*, 30(6), 2018
# - Neftci, Mostafa and Zenke, "Surrogate gradient learning in spiking neural networks",
#   *IEEE Signal Processing Magazine*, 36(6), 2019
# - Zenke and Vogels, "The remarkable robustness of surrogate gradient learning for instilling complex function
#   in spiking neural networks", *Neural Computation*, 33(4), 2021
