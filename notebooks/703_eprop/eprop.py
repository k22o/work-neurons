# %% [markdown]
# # 703 生物学的に妥当な学習
#
# **問い: 脳は誤差逆伝播に近いことをできるのか**
#
# 702では、出力の誤差を、時間を遡って隠れ層に伝え、SNN（Spiking Neural Network、スパイキングニューラルネットワーク）を学習させました。
# この計算には、脳では実現しにくい点があります。
# このノートブックでは、時間を遡らない学習則であるe-propを実装します。702とどれだけ同じ方向に重みを変えるか、同じくらい学習できるかを比べます。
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
# | 膜電位 | membrane potential | $v_i(t)$ | 隠れ層のニューロン $i$ の電位。702と同じく、静止時を0、しきい値（threshold）を1とする |
# | 発火 | firing | $z_i(t)$ | ニューロンがスパイク（spike）を出すこと。時刻 $t$ に発火すれば1、しなければ0 |
# | 隠れ層 | hidden layer | | 入力と出力の間にあるニューロンの集まり |
# | 重み | weight | $w_{ji}$、$u_{ik}$ | 結合の強さ。$w$ は入力から隠れ層、$u$ は隠れ層から出力への重み |
# | フィードバックの重み | feedback weight | $b_{ik}$ | 出力 $k$ の誤差を、隠れ層のニューロン $i$ に伝えるときの重み |
#
# **学習**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 損失 | loss | $L$ | 出力と正解のずれを表す値。小さいほどよい |
# | 勾配 | gradient | | 損失を重みで微分した値。重みをどちらに変えると損失が減るかを示す |
# | 誤差逆伝播 | backpropagation | | 出力側から入力側へ順に微分を計算し、すべての重みの勾配を求める方法 |
# | BPTT | Backpropagation Through Time、通時的誤差逆伝播 | | 時間を遡って行う誤差逆伝播。702で使った方法 |
# | 代用の微分 | surrogate derivative | $\psi(v)$ | スパイクの微分の代わりに使う関数。膜電位がしきい値に近いほど大きい |
# | トレース | trace | $s_j(t)$ | 入力 $j$ の最近のスパイクの記録。スパイクのたびに1増え、時間とともに0に戻る |
# | 適格度トレース | eligibility trace | $e_{ji}$ | シナプス（synapse）ごとの記録。後から誤差が届いたときに、その重みをどれだけ変えるかを決める |
# | 学習信号 | learning signal | $\ell_i$ | 隠れ層のニューロン $i$ に届く、出力の誤差の情報 |
# | e-prop | eligibility propagation | | 適格度トレースと学習信号の積で、重みを変える学習則 |

# %% [markdown]
# ## 2. 考え方
#
# ### 2.1 702の方法が脳では難しい理由
#
# 702の方法をそのまま脳で行うには、少なくとも2つの問題があります。
#
# - **時間を遡る**: すべての時刻の膜電位とスパイクを記録しておき、後ろから順に計算する必要がある。
# - **同じ重みを逆向きに使う**: 出力の誤差を隠れ層に伝えるときに、隠れ層から出力への重み $u$ と同じ値を使う。
#   シナプスは一方向に信号を伝えるので、逆向きの経路が同じ重みを持つ仕組みが別に必要になる。
#
# ### 2.2 e-propの考え方
#
# e-propは、Bellecらが2020年に発表した学習則です。記録を時間の進む向きに更新することで、1つ目の問題を避けます。
#
# 1. 画像を見ている間、各シナプスは、「入力が届いた後に、受け取る側の膜電位がしきい値に近づいた」度合いを記録する。これが適格度トレースである。
# 2. 画像を見終わると、出力の誤差が、学習信号として隠れ層の各ニューロンに届く。
# 3. 各シナプスは、自分の適格度トレースと、届いた学習信号の積に応じて重みを変える。
#
# 元の論文では、学習信号は各時刻に届きます。この回では、損失が画像を見終わった後のスパイク数で決まるので、最後に一度だけ届く形にします。
#
# 2つ目の問題には、フィードバックの重みを、$u$ とは無関係な乱数にする方法を使います。
# Lillicrapらが2016年に、スパイクを使わないニューラルネットワークで、この方法でも学習できることを示しました。
# Bellecらも、e-propでこの方法を試しています。
#
# | | BPTT（702） | e-prop | e-prop（乱数のフィードバック） |
# | --- | --- | --- | --- |
# | 計算の向き | 時間を遡る | 時間の進む向き | 時間の進む向き |
# | 誤差を隠れ層に伝える重み | $u$ と同じ | $u$ と同じ | 固定した乱数 |
#
# ### 2.3 実際の脳との関係
#
# 適格度トレースに似た現象は、実験で見つかっています。
# Yagishitaらは2014年に、マウスの線条体（striatum）のシナプスで、グルタミン酸（glutamate）による刺激の後、0.3から2秒の間にドーパミン（dopamine）が届いたときだけ、
# 入力を受け取る突起である樹状突起スパイン（dendritic spine）が大きくなることを報告しました。刺激の記録が、シナプスに短い時間残ることを示しています。
#
# ドーパミンは、602では、多くのニューロンに共通の報酬予測誤差（reward prediction error）として扱いました。
# 一方、e-propの学習信号は、ニューロンごとに異なります。
# Francioniらは2026年に、マウスの大脳皮質（cerebral cortex）で、課題での役割に応じてニューロンごとに異なる信号が、
# 樹状突起（dendrite）に届くことを報告しました。この信号を抑えると、マウスは課題を学習できませんでした。
# ただし、脳がe-propや誤差逆伝播のように学習信号を計算しているかどうかは、分かっていません。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 出発点: 702の勾配
#
# モデルと損失は、702と同じです。入力 $j$ のスパイクを $x_j(t)$、出力の確率を $p_k$、正解なら1、それ以外は0の値を $y_k$ とします。
# 702の3.3節で求めた勾配は、次のとおりです。
#
# $$
# \frac{\partial L}{\partial w_{ji}} = \sum_t g_i(t)\, x_j(t), \qquad
# g_i(t) = \psi(v_i(t))\, \ell_i + \alpha \left[ 1 - z_i(t) - v_i(t)\, \psi(v_i(t)) \right] g_i(t+1)
# $$
#
# $$
# \ell_i = \sum_k (p_k - y_k)\, u_{ik}
# $$
#
# $\alpha$ は、1ステップで膜電位が残る割合です。$g_i(t)$ は次の時刻の $g_i(t+1)$ から決まるので、時間を遡って計算します。
#
# ### 3.2 時間の進む向きに書き直す
#
# 角括弧の中の2つの項は、発火すると膜電位が0に戻ることから生じます。
#
# - $- z_i$: 発火すると、それより前に届いた入力の影響が消える。
# - $- v_i \psi$: 膜電位が上がると発火しやすくなる。発火すれば膜電位は0に戻るので、その後の膜電位への影響は打ち消される。
#
# この2つを無視すると、係数は $\alpha$ だけになります。
#
# $$
# g_i(t) \approx \ell_i \sum_{t' \geq t} \alpha^{t' - t}\, \psi(v_i(t'))
# $$
#
# これを勾配の式に入れ、$t$ と $t'$ の和の順番を入れ替えます。
#
# $$
# \frac{\partial L}{\partial w_{ji}} \approx \ell_i \sum_{t'} \psi(v_i(t')) \underbrace{\sum_{t \leq t'} \alpha^{t' - t}\, x_j(t)}_{s_j(t')}
# $$
#
# 内側の和 $s_j(t')$ は、時刻 $t'$ までに届いたスパイクだけで決まります。これは、701で使ったトレースと同じ形です。
# 時間の進む向きに、$s_j(t) = \alpha\, s_j(t-1) + x_j(t)$ と更新できます。
#
# ### 3.3 e-prop
#
# シナプスごとの記録を、適格度トレースとしてまとめます。
#
# $$
# e_{ji} = \sum_t \psi(v_i(t))\, s_j(t), \qquad
# \frac{\partial L}{\partial w_{ji}} \approx \ell_i\, e_{ji}
# $$
#
# 適格度トレースは、送る側のトレース $s_j$ と、受け取る側の膜電位だけで決まります。学習信号は、正解が分かった後に届きます。
# 重みの変化は、送る側、受け取る側、学習信号の3つの要素で決まります。このような規則を、3要素学習則（three-factor learning rule）と呼びます。
#
# 出力側の重み $u$ の勾配は、702と同じく $(p_k - y_k)\, n_i$ です。$n_i$ は隠れ層のスパイク数です。時間を遡る計算は要りません。
#
# 乱数のフィードバックを使うときは、学習信号の $u_{ik}$ を、学習で変わらない乱数 $b_{ik}$ に置き換えます。
#
# $$
# \ell_i = \sum_k (p_k - y_k)\, b_{ik}
# $$
#
# この回のモデルで無視したのは、発火によるリセットの影響だけです。
# 隠れ層のニューロンどうしに結合があると、ほかのニューロンを経由する影響も無視するので、近似はさらに粗くなります。

# %% [markdown]
# ## 4. 実装
#
# モデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     spikes["入力のスパイク列 64本<br>（乱数で作成）"] -->|"重み w"| hidden(["隠れ層<br>LIF 20個"])
#     hidden -->|"スパイク数 × 重み u"| out(["出力 10個<br>数字ごとの確率"])
#     out --> error["誤差<br>確率と正解の差"]
#     error -.->|"学習信号<br>（u または乱数 b で伝える）"| hidden
# ```
#
# 丸い箱は計算するニューロンと変数、四角い箱は入力と誤差です。
# 実線の矢印は信号の流れ、点線の矢印は学習信号の流れを表します。学習信号は、画像を見終わった後に一度だけ届きます。
# 入力のスパイク列は、乱数で先に作り、ニューロンとしては計算しません。隠れ層は、702と同じLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルです。
#
# 条件は702の5.1節とそろえます。隠れ層は20個です。この数なら、隠れ層が学習できたかどうかが、正答率（accuracy）にはっきり現れます。
# 代用の微分の鋭さは $\beta = 10$ とします。
#
# 下の `eprop` は、適格度トレースを時間の進む向きに更新します。過去の膜電位やスパイクは保存しません。グラフ内の文字は英語にしています。

# %%
import matplotlib.pyplot as plt
import numpy as np
import torch
from torch.nn.functional import cosine_similarity, cross_entropy

from neurons.digits import load_digit_split
from neurons.plotting import BLUE, GRAY, INK, ORANGE, apply_style
from neurons.snn import ALPHA, hidden_spikes, initial_weights, surrogate, to_spikes

apply_style()
torch.set_num_threads(1)  # 行列が小さいので、1スレッドで十分に速い

N_HIDDEN = 20
BETA = 10.0
BATCH = 64
N_EPOCHS = 10

x_train, x_test, y_train, y_test = load_digit_split()


def bptt(x, y, w, u):
    """時間を遡って、w と u の勾配を求める（702の方法）。"""
    w, u = w.clone().requires_grad_(), u.clone().requires_grad_()
    _, z = hidden_spikes(x, w, BETA)
    cross_entropy(z.sum(dim=0) @ u, y).backward()
    return w.grad, u.grad


def eprop(x, y, w, u, feedback):
    """時間の進む向きの計算だけで、w と u の勾配を求める。"""
    v = z = counts = torch.zeros(x.shape[1], w.shape[1])
    trace = torch.zeros(x.shape[1:])
    eligibility = torch.zeros(x.shape[1], *w.shape)  # 画像、入力、隠れ層
    for arrived in x:
        v = ALPHA * v * (1 - z) + arrived @ w
        z = (v >= 1).float()
        counts = counts + z
        trace = ALPHA * trace + arrived
        eligibility += trace[:, :, None] * surrogate(v, BETA)[:, None, :]
    # 画像を見終わってから、誤差が届く
    error = ((counts @ u).softmax(dim=1) - torch.eye(10)[y]) / len(y)
    signal = error @ feedback.T
    return (eligibility * signal[:, None, :]).sum(dim=0), counts.T @ error


def backward_in_time(x, y, w, u, keep_z, keep_psi):
    """3.1節の式で w の勾配を求める。リセットから生じる2つの項を、残すかどうか選べる。"""
    v, z = hidden_spikes(x, w, BETA)
    error = ((z.sum(dim=0) @ u).softmax(dim=1) - torch.eye(10)[y]) / len(y)
    g, grad_w = torch.zeros_like(v[0]), torch.zeros_like(w)
    for t in reversed(range(len(x))):
        psi = surrogate(v[t], BETA)
        factor = ALPHA * (1 - keep_z * z[t] - keep_psi * v[t] * psi)
        g = psi * (error @ u.T) + factor * g
        grad_w += x[t].T @ g
    return grad_w


# e-propが、2つの項を無視して時間を遡る計算と一致することを確かめる
rng = np.random.default_rng(0)
w, u = initial_weights(N_HIDDEN, rng)
x, y = to_spikes(x_train[:200], rng), torch.as_tensor(y_train[:200])
grad_eprop, grad_bptt = eprop(x, y, w, u, feedback=u), bptt(x, y, w, u)
for grad, keep in [(grad_eprop[0], False), (grad_bptt[0], True)]:
    expected = backward_in_time(x, y, w, u, keep_z=keep, keep_psi=keep)
    np.testing.assert_allclose(grad, expected, rtol=1e-3, atol=1e-6)

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 時間を遡らなくても、ほぼ同じ向きに重みを変える
#
# 学習の前の重みで、e-propの勾配と、BPTTの勾配を比べます。
# 2つの勾配の向きの近さは、なす角の余弦（cosine）で表します。1なら同じ向き、0なら直角で、関係がありません。


# %%
def similarity(a, b):
    """2つの勾配の向きがなす角の余弦を求める。"""
    return cosine_similarity(a.flatten(), b.flatten(), dim=0).item()


closeness = similarity(grad_eprop[0], grad_bptt[0])

fig, ax = plt.subplots(figsize=(4.6, 4.2), layout="constrained")
limit = 1.05e3 * max(grad_eprop[0].abs().max(), grad_bptt[0].abs().max()).item()
ax.plot([-limit, limit], [-limit, limit], color=GRAY, lw=1, ls=":")
ax.plot(
    1e3 * grad_bptt[0].flatten(), 1e3 * grad_eprop[0].flatten(), ".", color=BLUE, ms=3
)
ax.set_xlim(-limit, limit)
ax.set_ylim(-limit, limit)
ax.set_xlabel("BPTT gradient (×10⁻³)")
ax.set_ylabel("e-prop gradient (×10⁻³)")
ax.set_aspect("equal")
plt.show()

print(f"w の勾配の向きの近さ（余弦）: {closeness:.2f}")
ratios = {}
for name, keep in [("両方", (0, 0)), ("-z だけ", (0, 1)), ("-vψ だけ", (1, 0))]:
    ratios[name] = (
        backward_in_time(x, y, w, u, *keep).norm() / grad_bptt[0].norm()
    ).item()
    print(f"{name}を無視したときの、BPTTに対する勾配の大きさ: {ratios[name]:.2f} 倍")
np.testing.assert_allclose(grad_eprop[1], grad_bptt[1], atol=1e-6)
assert closeness > 0.9 and 1.5 < ratios["両方"] < 2.5
assert ratios["-vψ だけ"] > ratios["-z だけ"] + 0.2

# %% [markdown]
# 1つの点が、$w$ の1つの重みです。点線は、2つの勾配が等しくなる線です。
#
# 点は、原点を通る1本の直線の近くに並びます。そのため、2つの勾配の向きはほぼ同じです。
# ただし、直線の傾きは点線より急で、e-propの勾配のほうが約2倍大きくなっています。
#
# 大きさが違うのは、3.2節で、過去の入力の影響を小さくする2つの項を無視したためです。
# 片方ずつ無視した結果を見ると、この重みでは、主な原因は $- v_i \psi$ です。学習の前は発火が少ないので、$- z_i$ を無視した影響は小さくなります。
#
# 重みをどちらに変えるかは、リセットの影響を無視しても、あまり変わらないことが分かります。
# 出力側の重み $u$ の勾配は、2つの方法で同じです。

# %% [markdown]
# ### 5.2 フィードバックの重みが乱数でも、学習できる
#
# 次の4つの方法で学習させ、正答率を比べます。最初の重みと画像の順番を変えて3回ずつ行い、平均します。
#
# - BPTT: 702の方法
# - e-prop: 学習信号を、$u$ と同じ重みで伝える
# - e-prop（乱数）: 学習信号を、固定した乱数で伝える
# - 出力側だけ: $w$ を変えず、$u$ だけを学習する
#
# 更新の方法は、どれも702と同じAdamです。勾配の求め方だけが違います。
# 1エポック（epoch）ごとに、それぞれの方法の勾配とBPTTの勾配の向きの近さも調べます。


# %%
def gradients(method, x, y, w, u, feedback):
    """method で指定した方法で、w と u の勾配を求める。"""
    if method == "BPTT":
        return bptt(x, y, w, u)
    grad_w, grad_u = eprop(x, y, w, u, feedback if method == "e-prop, random" else u)
    return (torch.zeros_like(w) if method == "Output only" else grad_w), grad_u


def train(method, seed):
    """重みを学習し、エポックごとの正答率、w の勾配とBPTTの向きの近さ、u と b の近さを返す。"""
    rng = np.random.default_rng(seed)
    w, u = initial_weights(N_HIDDEN, rng)
    feedback = torch.tensor(rng.normal(0, 1, u.shape), dtype=torch.float32)
    optimizer = torch.optim.Adam([w, u], lr=0.005)
    accuracy, closeness, alignment = [], [], []
    for epoch in range(N_EPOCHS + 1):
        if epoch > 0:
            order = rng.permutation(len(x_train))
            for batch in np.split(order, range(BATCH, len(order), BATCH)):
                x, y = to_spikes(x_train[batch], rng), torch.as_tensor(y_train[batch])
                w.grad, u.grad = gradients(method, x, y, w, u, feedback)
                optimizer.step()
        _, z = hidden_spikes(to_spikes(x_test, rng), w, BETA)
        guess = (z.sum(dim=0) @ u).argmax(dim=1).numpy()
        accuracy.append((guess == y_test).mean())
        x, y = to_spikes(x_train[:200], rng), torch.as_tensor(y_train[:200])
        grad_w = gradients(method, x, y, w, u, feedback)[0]
        closeness.append(similarity(grad_w, bptt(x, y, w, u)[0]))
        alignment.append(similarity(u, feedback))
    return accuracy, closeness, alignment


styles = {
    "BPTT": (INK, "--"),
    "e-prop": (BLUE, "-"),
    "e-prop, random": (ORANGE, "-"),
    "Output only": (GRAY, ":"),
}
results = {
    method: np.array([train(method, seed) for seed in range(3)]) for method in styles
}

fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
for method, (color, ls) in styles.items():
    accuracy, closeness, _ = results[method].mean(axis=0)
    axes[0].plot(accuracy, color=color, ls=ls, label=method)
    if method.startswith("e-prop"):
        axes[1].plot(closeness, color=color, ls=ls, label=method)
    final = results[method][:, 0, -1]
    print(
        f"{method}: 正答率の平均 {final.mean():.1%}（{final.min():.1%}〜{final.max():.1%}）"
    )
axes[0].set_ylabel("Test accuracy")
axes[0].set_ylim(0, 1)
axes[1].set_ylabel("Cosine similarity to BPTT")
axes[1].set_ylim(-0.5, 1.05)
axes[1].axhline(0, color=GRAY, lw=1, ls=":")
for ax in axes:
    ax.set_xlabel("Epoch")
    ax.legend(fontsize=9, loc="lower right")
plt.show()

random_closeness = results["e-prop, random"][:, 1].mean(axis=0)
alignment = results["e-prop, random"][:, 2].mean(axis=0)
print(
    f"乱数のフィードバックの、BPTTとの向きの近さ: "
    f"学習の前 {random_closeness[0]:.2f}、学習の後 {random_closeness[-1]:.2f}"
)
print(f"u と b の向きの近さ: 学習の前 {alignment[0]:.2f}、学習の後 {alignment[-1]:.2f}")
final = {method: result[:, 0, -1].mean() for method, result in results.items()}
assert abs(final["e-prop"] - final["BPTT"]) < 0.03
assert final["e-prop, random"] > 0.85
assert final["Output only"] < 0.6
assert abs(random_closeness[0]) < 0.3
assert random_closeness[-1] > 0.6

# %% [markdown]
# 左の図は正答率、右の図は、$w$ の勾配がBPTTとどれだけ同じ向きかを表します。
#
# - **e-prop（青）**: BPTTとほぼ同じ正答率になります。勾配の向きも、学習の間ずっとBPTTに近いままです。
# - **乱数のフィードバック（オレンジ）**: 正答率の上がり方は遅くなりますが、最後は90%を超えます。
#   学習の前は、BPTTの向きとほぼ無関係です。学習が進むと、向きがBPTTに近づきます。
# - **出力側だけ（灰色の点線）**: 正答率は低いままです。上の2つの正答率は、隠れ層が学習したことによるものです。
#
# 乱数のフィードバックでも学習できるのは、出力側の重み $u$ が、フィードバックの重み $b$ に似た向きに変わっていくためです。
# 出力の最後の行は、$u$ と $b$ を並べた値の向きの近さが、学習によって高まったことを示しています。
# $w$ は、$b$ で伝わった誤差に従って変わります。$b_{ik}$ が正なら、ニューロン $i$ は、数字 $k$ のときに多く発火するようになります。
# $u_{ik}$ の勾配は $(p_k - y_k)\, n_i$ なので、正解が $k$ の画像で多く発火するほど、$u_{ik}$ は増えます。$b_{ik}$ が負なら、逆に減ります。
# Lillicrapらも、正しい向きの重みが学習によって自然に近づくことを報告しています。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **全員に同じ学習信号**: フィードバックの重みを、どのニューロンでも同じ値にしてください。
#    ドーパミンのように、多くのニューロンに共通の信号だけで、隠れ層は学習できるでしょうか。
# 2. **トレースの長さ**: `eprop` の中のトレースを、その時刻に届いたスパイクだけにし、過去の分を残さないようにしてください。
#    BPTTの勾配との向きの近さと、正答率はどう変わるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `train` の中の `feedback` を、`feedback = feedback[:1].expand(N_HIDDEN, -1)` と変え、`train("e-prop, random", 0)` を計算します。
#    学習信号が同じとき、ニューロンごとの違いは何から生じるでしょうか。
# 2. `trace = ALPHA * trace + arrived` を `trace = arrived` に変え、`train("e-prop", 0)` を計算します。
#    この課題では、画素の明るさは50 msの間変わりません。過去のスパイクの情報がなくても困らない理由を考えてください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **脳は誤差逆伝播に近いことをできるのか。**
# 時間を遡らず、同じ重みを逆向きに使わなくても、誤差逆伝播に近い学習はできます。ただし、脳が実際にそうしているかどうかは、まだ分かっていません。
#
# - 時間を遡る計算は、シナプスごとの適格度トレースと、後から届く学習信号の積で近似できます。
# - この回の課題では、e-propの重みを変える向きはBPTTに近く、正答率もほぼ同じでした。
# - 学習信号を伝える重みが乱数でも、学習が進むと、重みを変える向きがBPTTに近づきます。
#
# e-propにも、脳との対応が確かめられていない点が残ります。
#
# - 学習信号は、ニューロンごとに違う値である。それを計算し、正しいニューロンに届ける経路が必要になる。
# - 正解との誤差を使う。脳が正解に当たる情報をどこから得るかは、説明していない。
#
# また、この回で調べたのは、隠れ層が1つで、隠れ層のニューロンどうしに結合がなく、短い時間で終わる課題です。
# 画像を見せている間、画素の明るさは変わらないので、過去の入力を記録するトレースの働きも、十分には試していません（演習2）。
# ニューロンどうしが結合した回路や、長い時間を扱う課題では、近似の粗さが結果に影響することがあります。
#
# 次の801からは第8部に入ります。回路の中の結合を学習せず、活動を読み取る重みだけを学習して、時系列を処理できるかを調べます。
#
# ### 参考文献
#
# - Yagishita et al., "A critical time window for dopamine actions on the structural plasticity of dendritic spines",
#   *Science*, 345(6204), 2014
# - Lillicrap, Cownden, Tweed and Akerman, "Random synaptic feedback weights support error backpropagation for deep learning",
#   *Nature Communications*, 7, 13276, 2016
# - Gerstner, Lehmann, Liakoni, Corneil and Brea, "Eligibility traces and plasticity on behavioral time scales:
#   experimental support of neoHebbian three-factor learning rules", *Frontiers in Neural Circuits*, 12, 53, 2018
# - Bellec et al., "A solution to the learning dilemma for recurrent networks of spiking neurons",
#   *Nature Communications*, 11, 3625, 2020
# - Francioni et al., "Vectorized instructive signals in cortical dendrites during a brain-computer interface task", *Nature*, 2026
