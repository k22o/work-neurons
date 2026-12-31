# %% [markdown]
# # 401 Hebb則とSTDP
#
# **問い: スパイクのタイミングだけで何を学習できるか**
#
# これまでの回では、ニューロンどうしの結合の強さを固定していました。
# このノートブックでは、活動に応じて結合の強さが変わるようにします。
# まず、発火率（firing rate）で決まる学習則を調べ、次に、スパイク（spike）の時刻の差で決まる学習則に進みます。
# 発火率に違いがない入力から、時刻の情報だけで何を選び出せるかを確かめます。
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
# **ニューロンとシナプス**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | シナプス | synapse | | ニューロンからニューロンへ信号を伝える接合部 |
# | シナプス前ニューロン | presynaptic neuron | 添字 $pre$ | 信号を送るニューロン。以下では「送る側」と書く |
# | シナプス後ニューロン | postsynaptic neuron | 添字 $post$ | 信号を受け取るニューロン。以下では「受け取る側」と書く |
# | 重み | weight | $w$ | シナプスの強さ。この回では、1回のスパイクで膜電位（membrane potential）が上がる量とする |
# | 発火 | firing | | ニューロンがスパイクを出すこと |
#
# **学習**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | シナプス可塑性 | synaptic plasticity | | 活動に応じて重みが変わる性質 |
# | 学習則 | learning rule | | 重みをどう変えるかを決める規則 |
# | Hebb則 | Hebbian rule | | 送る側と受け取る側が一緒に活動すると、重みを増やす学習則 |
# | Oja則 | Oja's rule | | Hebb則に、重みの増えすぎを抑える項を加えた学習則 |
# | STDP | Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性 | | スパイクの時刻の差によって、重みが増えるか減るかが決まる性質。また、それを表す学習則 |
# | 長期増強 | Long-Term Potentiation、LTP | $A_+$ | 重みが増え、その状態が続くこと。記号は1回あたりの増え方 |
# | 長期抑圧 | Long-Term Depression、LTD | $A_-$ | 重みが減り、その状態が続くこと。記号は1回あたりの減り方 |
# | トレース | trace | $s_{pre}$、$s_{post}$ | 最近のスパイクの記録。スパイクのたびに1増え、時間とともに0に戻る |

# %% [markdown]
# ## 2. 直感的な説明
#
# この回では、2種類の学習則を扱います。どちらも、送る側と受け取る側の活動から重みの変化を決めますが、活動の何を見るかが違います。
#
# | | Hebb則 | STDP |
# | --- | --- | --- |
# | 見るもの | 両側の発火率 | 両側のスパイクの時刻の差 |
# | 重みが増える場合 | 両側の発火率がともに高い | 送る側が先、受け取る側が後に発火する |
# | 重みが減る場合 | なし（基本の形では増えるだけ） | 受け取る側が先、送る側が後に発火する |
# | 発火の順番 | 区別しない | 区別する |
#
# ### Hebb則
#
# Hebbは1949年に、あるニューロンが別のニューロンの発火に繰り返し関わると、その間の結合が強まるという仮説を示しました。
# Hebb則は、この仮説を「送る側と受け取る側の発火率がともに高いほど、重みを大きく増やす」という規則にしたものです。
#
# 重みが増えると、受け取る側の発火率が上がり、重みはさらに増えます。
# 基本の形には重みを減らす働きがないので、重みは増え続けます。これを抑えるように直したものがOja則です。
#
# また、発火率は、ある時間の中での発火の回数です。その時間の中で、どちらが先に発火したかは分かりません。
#
# ### STDP
#
# STDPは、1組のスパイクごとに、発火の順番と時刻の差から重みの変化を決めます。
#
# - **送る側が先、受け取る側が後**: 送る側のスパイクは、受け取る側の発火の原因になりえます。重みを増やします（長期増強）。
# - **受け取る側が先、送る側が後**: 送る側のスパイクは、その発火の原因ではありえません。重みを減らします（長期抑圧）。
#
# どちらの場合も、時刻の差が小さいほど変化は大きく、差が数十 ms を超えるとほとんど変化しません。
#
# この規則なら、同じ発火率の入力の中からも、受け取る側の発火を引き起こした入力を選べると予想できます。
# 5.1節でHebb則とOja則を、5.2節と5.3節でSTDPを調べます。
#
# ### 実際の脳との関係
#
# Hebb則とSTDPには、対応する現象が実験で見つかっています。
#
# - **Hebb則**: 1973年に、ウサギの海馬（hippocampus）で、短い時間に繰り返し刺激すると、信号が伝わりやすい状態が長く続くことが報告された。長期増強の代表的な研究である。
# - **STDP**: 1997年に大脳皮質（cerebral cortex）、1998年に海馬のニューロンで、発火の前後関係によって変化の向きが変わることが報告された。
# - **Oja則**: 数学的に考えられた式で、実験から得たものではない。ただし、活動に応じてシナプスの強さ全体を調整する働きは、実際のニューロンにもある。
#
# 両側の活動が重なったことを検出する分子も知られています。代表例は、NMDA（N-Methyl-D-Aspartate、N-メチル-D-アスパラギン酸）受容体です。
# この受容体のチャネルは、送る側から伝達物質が届き、かつ受け取る側の膜電位が上がっているときによく開きます。
# このとき流れ込むカルシウムが、重みの変化を引き起こします。
#
# ただし、この回の式は、実際の仕組みを大きく単純化しています。
#
# - 重みの変化は時刻の差だけでは決まらず、発火率、膜電位、シナプスの位置などにも左右される。
# - STDPの形はシナプスによって異なり、増減の向きが逆になるものもある。
# - 海馬では、数秒離れた活動の間でも重みが変わる現象が見つかっている。数十 ms の範囲で働くSTDPでは、これを説明できない。
#
# この回で分かるのは、この学習則があれば何を学習できるかです。脳が実際にこの方法で学習していることの証明ではありません。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 Hebb則とOja則
#
# 入力 $\mathbf{x}$ を重み $\mathbf{w}$ で足し合わせた値を、出力 $y = \mathbf{w} \cdot \mathbf{x}$ とします。Hebb則は次の式です。
#
# $$
# \Delta \mathbf{w} = \eta y \mathbf{x}
# $$
#
# 2節では、0以上の値をとる発火率で説明しました。ここでは、発火率の平均からの増減を $\mathbf{x}$ とするので、負の値もとります。
# そのため、個々の重みは減ることもありますが、$\mathbf{w}$ の長さは伸び続けます。
#
# $\eta$ は学習率（learning rate）です。多数の入力で平均すると、変化は $\eta C \mathbf{w}$ になります。
# $C = \langle \mathbf{x} \mathbf{x}^\top \rangle$ は、入力どうしが一緒に変動する度合いを表す行列です。
#
# $C$ の固有ベクトル（eigenvector）のうち、固有値（eigenvalue）が最大のものの向きが、最も速く伸びます。
# 入力の平均が0なら、これは入力が最も大きくばらつく向きで、第1主成分（first principal component）と呼ばれます。
# ただし、伸びを止める項がないので、重みは際限なく増えます。
#
# Oja則は、重みを減らす項を加えます。
#
# $$
# \Delta \mathbf{w} = \eta y (\mathbf{x} - y \mathbf{w})
# $$
#
# 平均の変化が0になるのは $C \mathbf{w} = (\mathbf{w}^\top C \mathbf{w}) \mathbf{w}$ のときです。
# $\mathbf{w} = 0$ も当てはまりますが、少しでもずれると離れていきます。
# それ以外では、$\mathbf{w}$ は $C$ の固有ベクトルで、両辺に左から $\mathbf{w}^\top$ を掛けると、長さは1だと分かります。
# このうち安定（stable）なのは、第1主成分の向きと、その逆向きだけです。
#
# ### 3.2 STDP
#
# 受け取る側と送る側のスパイクの時刻の差を $\Delta t = t_{post} - t_{pre}$ とします。1組のスパイクによる重みの変化は、次の式で表します。
#
# $$
# \Delta w = \begin{cases}
# A_+ \, e^{-\Delta t / \tau_s} & (\Delta t \geq 0) \\
# -A_- \, e^{\Delta t / \tau_s} & (\Delta t < 0)
# \end{cases}
# $$
#
# $\tau_s$ は、影響が及ぶ時間の目安です。
# 重みは0から上限 $w_{max}$ までに制限します。この制限がないと、Hebb則と同じように重みが増え続けることがあります。
#
# $A_-$ を $A_+$ より少し大きくします。こうすると、時刻に関係がない入力では、減る量が増える量を平均で上回ります。
#
# すべてのスパイクの組を調べなくても、トレースを使えば同じ計算ができます。
# 送る側のトレース $s_{pre}$ と、受け取る側のトレース $s_{post}$ は、どちらも時定数（time constant）$\tau_s$ で0に戻ります。
#
# - 送る側が発火したとき: $w$ を $A_- s_{post}$ だけ減らし、$s_{pre}$ を1増やす。
# - 受け取る側が発火したとき: $w$ を $A_+ s_{pre}$ だけ増やし、$s_{post}$ を1増やす。
#
# どちらの規則も、そのシナプスの両側の活動だけで決まります。この性質を局所的（local）と呼びます。

# %% [markdown]
# ## 4. 実装
#
# 受け取る側のニューロンには、LIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルを使います。
# 送る側がスパイクを出すと、膜電位が重みの分だけすぐに上がるという、簡単なシナプスにします。
#
# 5.2節と5.3節で使うモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     subgraph pre["送る側（乱数で作成）"]
#         p1["スパイク列 1"]
#         p2["スパイク列 2"]
#         pn["…スパイク列 200"]
#     end
#     subgraph weights["重み（0 から上限まで）"]
#         w1["w1"]
#         w2["w2"]
#         wn["…w200"]
#     end
#     post(["受け取る側<br>LIFニューロン 1個"])
#     stdp{{"STDP<br>時刻の差から重みの変化を決める"}}
#
#     p1 --> w1 --> post
#     p2 --> w2 --> post
#     pn --> wn --> post
#     post --> out["出力のスパイク"]
#     pre -.->|"スパイクの時刻"| stdp
#     post -.->|"スパイクの時刻"| stdp
#     stdp ==>|"更新"| weights
# ```
#
# 膜電位を計算するのは、受け取る側の1個だけです。
# 送る側はニューロンとして計算せず、スパイクの時刻を乱数で先に作ります。発火率とタイミングを、実験に合わせて決めるためです。
#
# 実線は信号の流れ、点線はSTDPが使う時刻の情報、太い矢印は重みの更新です。
# STDPは200個の重みを1つずつ更新します。入力の発火の仕方と、受け取る側のニューロンの性質は変えません。
#
# 単位は、時間が ms、電位と重みが mV です。グラフ内の文字は英語にしています。
# STDPの値は、結果が見やすいように選びました。特定のシナプスの実測値ではありません。

# %%
import matplotlib.pyplot as plt
import numpy as np

from neurons.lif import LIFParams
from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()

LIF = LIFParams()
N = 200  # 入力の数
W_MAX = 1.2  # 重みの上限 [mV]
A_PLUS = 0.01 * W_MAX
A_MINUS = 1.2 * A_PLUS
TAU_S = 20.0  # [ms]
dt = 0.5


def stdp_window(delta_t, a_plus=A_PLUS, a_minus=A_MINUS):
    """1組のスパイクによる重みの変化を返す。delta_t は t_post - t_pre。"""
    size = np.exp(-np.abs(delta_t) / TAU_S)
    return np.where(delta_t >= 0, a_plus * size, -a_minus * size)


def simulate(pre, w0, a_plus=A_PLUS, a_minus=A_MINUS, record_every=1000):
    """入力 pre（時刻、ニューロン）を与え、重みをSTDPで変える。

    受け取る側のスパイクの時刻と、record_every ステップごとの重みを返す。
    """
    w = np.array(w0, dtype=float)
    s_pre, s_post = np.zeros(len(w)), 0.0
    v, last_spike = LIF.e_l, -np.inf
    spikes, history = [], []
    trace_decay, leak = np.exp(-dt / TAU_S), np.exp(-dt / LIF.tau)
    for k, arrived in enumerate(pre):
        if k % record_every == 0:
            history.append(w.copy())
        s_pre *= trace_decay
        s_post *= trace_decay
        v = LIF.e_l + (v - LIF.e_l) * leak + w[arrived].sum()
        w[arrived] = np.maximum(w[arrived] - a_minus * s_post, 0)
        s_pre[arrived] += 1
        if k * dt - last_spike < LIF.t_ref:
            v = LIF.v_reset
        if v >= LIF.v_th:
            v, last_spike = LIF.v_reset, k * dt
            spikes.append(last_spike)
            w = np.minimum(w + a_plus * s_pre, W_MAX)
            s_post += 1
    history.append(w)
    return np.array(spikes), np.array(history)


# トレースによる計算が、すべてのスパイクの組の合計と一致することを確かめる
rng = np.random.default_rng(0)
pre = rng.random((10000, N)) < 0.01
start = np.full(N, W_MAX / 2)
spikes, history = simulate(pre, start, a_plus=1e-5, a_minus=1.2e-5)
pairs = [
    stdp_window(spikes[:, None] - np.flatnonzero(pre[:, j]) * dt, 1e-5, 1.2e-5).sum()
    for j in range(N)
]
assert len(spikes) > 10
np.testing.assert_allclose(history[-1] - start, pairs, atol=1e-12)

delta_t = np.linspace(-80, 80, 400)
fig, ax = plt.subplots(figsize=(5.5, 3.2), layout="constrained")
for side, color in [(delta_t < 0, ORANGE), (delta_t >= 0, BLUE)]:
    ax.plot(delta_t[side], stdp_window(delta_t[side]) / W_MAX * 100, color=color)
ax.axhline(0, color=GRAY, lw=1)
ax.set_xlabel("t_post − t_pre (ms)")
ax.set_ylabel("Weight change (% of max)")
plt.show()

# %% [markdown]
# 青が長期増強、オレンジが長期抑圧です。時刻の差が小さいほど、変化は大きくなります。
#
# BiとPooは1998年に、ラットの海馬の培養したニューロンで、スパイクの前後関係によって変化の向きが入れ替わることを示しました。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 Hebb則は増え続け、Oja則は第1主成分を見つける
#
# 一緒に変動しやすい2つの入力を用意し、Hebb則とOja則を同じ初期値から比べます。
# 入力は、平均からの増減で表します。

# %%
cov = np.array([[1.0, 0.6], [0.6, 0.7]])
inputs = rng.multivariate_normal([0, 0], cov, 1500)
principal = np.linalg.eigh(cov)[1][:, -1]

eta = 0.01
paths = {"Hebb": [np.array([0.2, -0.4])], "Oja": [np.array([0.2, -0.4])]}
for x in inputs:
    for name, path in paths.items():
        w = path[-1]
        y = w @ x
        decay = y * w if name == "Oja" else 0
        path.append(w + eta * y * (x - decay))
paths = {name: np.array(path) for name, path in paths.items()}

fig, ax = plt.subplots(figsize=(5.5, 3.5), layout="constrained")
for name, color in [("Hebb", ORANGE), ("Oja", BLUE)]:
    ax.semilogy(np.linalg.norm(paths[name], axis=1), color=color, label=name)
ax.set_xlabel("Number of inputs")
ax.set_ylabel("Length of weight vector")
ax.legend()
plt.show()

w_oja = paths["Oja"][-1]
cosine = abs(w_oja @ principal) / np.linalg.norm(w_oja)
print(f"Oja則: 長さ {np.linalg.norm(w_oja):.2f}、第1主成分との角度の余弦 {cosine:.3f}")
print(f"Hebb則: 長さ {np.linalg.norm(paths['Hebb'][-1]):.1e}")
assert abs(np.linalg.norm(w_oja) - 1) < 0.1 and cosine > 0.98
assert np.linalg.norm(paths["Hebb"][-1]) > 1e4

# %% [markdown]
# Hebb則の重みが増え続けるのに対し、Oja則の重みの長さは1の近くにとどまります。
# Oja則の重みの向きは、第1主成分とほぼ平行になりました。角度の余弦（cosine）が1に近いことから分かります。
#
# 正解を与えなくても、一緒に変動する入力の組み合わせを見つけられることが分かります。
# ただし、入力の順番を入れ替えても、平均の変化 $\eta C \mathbf{w}$ は変わりません。どちらの入力が先に来たかは、学習に影響しません。
#
# ### 5.2 STDPは、同時に届く入力を選ぶ
#
# 200個の入力を、すべて平均 10 Hz で不規則に発火させます。
# 始めの40個だけは、発火の一部を共有し、同時にスパイクを出すことがあります。違いはタイミングだけです。


# %%
def grouped_input(duration, n_group, share, rng, rate=10, jitter=0.0):
    """始めの n_group 個が、割合 share のスパイクを共有する入力を作る。

    jitter は、共有するスパイクの時刻をずらす幅（標準偏差） [ms]。
    """
    n_steps = round(duration / dt)
    p = rate * dt / 1000
    pre = rng.random((n_steps, N)) < p
    pre[:, :n_group] = rng.random((n_steps, n_group)) < p * (1 - share)
    for k in np.flatnonzero(rng.random(n_steps) < p):
        members = np.flatnonzero(rng.random(n_group) < share)
        shift = np.round(rng.normal(0, jitter, len(members)) / dt).astype(int)
        pre[np.clip(k + shift, 0, n_steps - 1), members] = True
    return pre


n_group = 40
pre = grouped_input(60_000, n_group, 0.5, rng)
spikes, history = simulate(pre, start)
input_rate = pre.mean(axis=0) / dt * 1000

fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), layout="constrained")
seconds = np.linspace(0, 60, len(history))
for part, color, name in [
    (slice(n_group), BLUE, "Synchronous"),
    (slice(n_group, None), GRAY, "Independent"),
]:
    axes[0].plot(seconds, history[:, part].mean(axis=1), color=color, label=name)
    axes[1].plot(np.arange(N)[part], history[-1, part], ".", color=color)
    print(
        f"{name}: 発火率 {input_rate[part].mean():.1f} Hz、"
        f"最後の重みの平均 {history[-1, part].mean():.2f} mV"
    )
axes[0].set_xlabel("Time (s)")
axes[0].set_ylabel("Mean weight (mV)")
axes[0].set_ylim(0, W_MAX * 1.05)
axes[0].legend()
axes[1].set_xlabel("Input index")
axes[1].set_ylabel("Final weight (mV)")
plt.show()

assert abs(input_rate[:n_group].mean() / input_rate[n_group:].mean() - 1) < 0.1
assert history[-1, :n_group].mean() > 0.9 * W_MAX
assert history[-1, n_group:].mean() < 0.5 * W_MAX

# %% [markdown]
# 発火率は同じなのに、同時に届く入力の重みだけが上限近くまで増えます。
#
# - **同時に届く入力**: まとまって膜電位を上げるので、直後に受け取る側が発火しやすい。長期増強が多く起こる。
# - **独立な入力**: 発火との前後関係がほぼ偶然で決まる。長期抑圧のほうが少し強いので、重みは平均で減る。
#
# ### 5.3 STDPは、早く届く入力を選ぶ
#
# 次に、決まった順番で届く入力を繰り返し与えます。
# 200 ms ごとに1回、200個の入力が、それぞれ決まった遅れ（0から50 ms）で1発ずつスパイクを出します。
# 時刻には標準偏差 1 ms のばらつきを加え、2 Hz の不規則なスパイクも混ぜます。


# %%
def sequence_input(latency, n_trials, rng, period=200.0, onset=50.0):
    """各入力が、試行ごとに決まった遅れ latency [ms] で1発ずつ発火する入力を作る。"""
    steps = round(period / dt)
    pre = rng.random((n_trials * steps, N)) < 2 * dt / 1000
    for trial in range(n_trials):
        times = trial * period + onset + latency + rng.normal(0, 1, N)
        pre[np.round(times / dt).astype(int), np.arange(N)] = True
    return pre


def responses(spikes, n_trials, period=200.0, onset=50.0):
    """試行ごとに、入力が始まってから最初の発火までの時間と、発火の回数を返す。"""
    first, count = np.full(n_trials, np.nan), np.zeros(n_trials)
    for trial in range(n_trials):
        t = spikes - trial * period - onset
        t = t[(t >= -5) & (t < 100)]
        count[trial] = len(t)
        if len(t):
            first[trial] = t[0]
    return first, count


n_trials = 300
latency = np.linspace(0, 50, N)
pre = sequence_input(latency, n_trials, rng)
spikes, history = simulate(pre, start)
first, count = responses(spikes, n_trials)

fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), layout="constrained")
axes[0].plot(latency, history[0], color=GRAY, label="Before")
axes[0].plot(latency, history[-1], ".", color=BLUE, label="After")
axes[0].set_xlabel("Input latency (ms)")
axes[0].set_ylabel("Weight (mV)")
axes[0].legend(fontsize=9)
axes[1].plot(first, ".", color=BLUE, ms=4)
axes[1].set_ylim(0, None)
axes[1].set_xlabel("Trial")
axes[1].set_ylabel("First spike (ms)")
axes[2].plot(count, ".", color=BLUE, ms=4)
axes[2].set_xlabel("Trial")
axes[2].set_ylabel("Spikes per trial")
plt.show()

early = latency < 5
print(f"重みの平均: 遅れ 5 ms 未満 {history[-1, early].mean():.2f} mV、", end="")
print(f"5 ms 以上 {history[-1, ~early].mean():.2f} mV")
for name, part in [("始め", slice(10)), ("最後", slice(-50, None))]:
    print(
        f"{name}の試行: 最初の発火 {np.nanmean(first[part]):.1f} ms、"
        f"発火の回数 {count[part].mean():.1f}"
    )
assert (
    history[-1, early].mean() > 0.5 * W_MAX > 0.05 * W_MAX > history[-1, ~early].mean()
)
assert np.nanmean(first[-50:]) < np.nanmean(first[:10])
assert count[-50:].mean() < count[:10].mean() / 2

# %% [markdown]
# 左の図のとおり、早く届く入力の重みだけが残り、ほかはほぼ0になります。中央の図では、最初の発火が早まります。
#
# 発火より前に届いた入力は強まり、後に届いた入力は弱まります。
# 早い入力が強まると、発火がさらに早まるので、それまで発火の前にあった入力の一部が後に回り、弱まります。
# これを繰り返すうちに、最も早い入力だけが残ります。発火の回数も、右の図のように1回程度まで減ります。
#
# どの入力も、1回の試行で同じ回数だけスパイクを出しています。
# 試行ごとの発火率だけを見る学習則では、入力の間に差がなく、早い入力を選べません。
#
# この結果から、受け取る側は、決まった順番の入力が始まったことを、早い段階で知らせるようになったと解釈できます。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **増やす量と減らす量の釣り合い**: 5.2節で、$A_-$ を $A_+$ の 0.8 倍にしてください。同時に届く入力だけが選ばれるでしょうか。
# 2. **タイミングの精度**: 5.2節で、共有するスパイクの時刻に、標準偏差 2 ms と 5 ms のばらつきを加えてください。
#    学習の時間が60秒の場合と180秒の場合を比べてください。
#    ばらつきは、選ばれるかどうかと、選ばれるまでの時間の、どちらに影響するでしょうか。
# 3. **学び直し**: 5.3節の学習が終わった後の重みから始め、入力の届く順番を逆にして、もう一度学習させてください。
#    新しい順番を学べるでしょうか。最初の発火の時刻は、どう変わるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `simulate(pre, start, a_minus=0.8 * A_PLUS)` で計算します。`pre` は5.2節のものを作り直してください。
#    時刻に関係がない入力では、増える量と減る量のどちらが平均で大きくなるかを考えてください。
# 2. `grouped_input` の引数 `jitter` を変えます。180秒の入力は、`duration` を `180_000` にして作ります。
#    受け取る側が発火した後に届いたスパイクは、重みをどちらに変えるでしょうか。
# 3. `sequence_input(latency[::-1], n_trials, rng)` で入力を作り、`history[-1]` を最初の重みとして `simulate` に渡します。
#    始めは、強い重みを持つ入力が最後に届きます。その直前に届く入力の重みがどう変わるかに注目してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **スパイクのタイミングだけで何を学習できるか。**
# 発火率に違いがなくても、受け取る側の発火を引き起こしやすい入力を選び出せます。
#
# - 発火率で決まるHebb則とOja則は、一緒に変動する入力の組み合わせを見つけます。Hebb則だけでは重みが増え続け、Oja則はそれを抑えます。
# - STDPは、同時に届く入力の重みを増やします。
# - 決まった順番の入力を繰り返すと、STDPは最も早い入力を選び、発火の時刻を早めます。
#
# STDPが使うのは、両側のスパイクの前後関係だけです。
# 選ばれた入力が役に立つかどうかまでは分かりません。報酬（reward）を使って学習する仕組みは602で扱います。
# また、受け取る側のニューロンは1つだけでした。多数のニューロンが異なる特徴を分担して学ぶ仕組みは、701で扱います。
#
# 次の402では、Hebb則で結合を決めた回路に、記憶を安定な状態として保存します。
#
# ### 参考文献
#
# - Hebb, *The Organization of Behavior*, Wiley, 1949
# - Bliss and Lømo, "Long-lasting potentiation of synaptic transmission in the dentate area of the anaesthetized rabbit
#   following stimulation of the perforant path", *The Journal of Physiology*, 232(2), 1973
# - Oja, "Simplified neuron model as a principal component analyzer", *Journal of Mathematical Biology*, 15(3), 1982
# - Markram, Lübke, Frotscher and Sakmann, "Regulation of synaptic efficacy by coincidence of postsynaptic APs and EPSPs",
#   *Science*, 275(5297), 1997
# - Bi and Poo, "Synaptic modifications in cultured hippocampal neurons: dependence on spike timing, synaptic strength,
#   and postsynaptic cell type", *Journal of Neuroscience*, 18(24), 1998
# - Turrigiano, Leslie, Desai, Rutherford and Nelson, "Activity-dependent scaling of quantal amplitude in neocortical neurons",
#   *Nature*, 391(6670), 1998
# - Song, Miller and Abbott, "Competitive Hebbian learning through spike-timing-dependent synaptic plasticity",
#   *Nature Neuroscience*, 3(9), 2000
# - Malenka and Bear, "LTP and LTD: an embarrassment of riches", *Neuron*, 44(1), 2004
# - Feldman, "The spike-timing dependence of plasticity", *Neuron*, 75(4), 2012
# - Bittner, Milstein, Grienberger, Romani and Magee, "Behavioral time scale synaptic plasticity underlies CA1 place fields",
#   *Science*, 357(6355), 2017
