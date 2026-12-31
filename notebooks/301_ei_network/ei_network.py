# %% [markdown]
# # 301 興奮・抑制ネットワーク
#
# **問い: 不規則な発火は回路から自然に生じるか**
#
# 202では、興奮（excitation）と抑制（inhibition）が釣り合うと、ニューロンが不規則に発火（firing）することを確かめました。
# ただし、入力の不規則さは、ポアソン過程（Poisson process）として外から与えたものでした。
# このノートブックでは、ニューロンを互いにつなぎ、外からランダムさを与えなくても不規則な発火が生じるかを調べます。
#
# ### なぜ外からのランダムさをなくすのか
#
# ランダムな入力を与えたまま不規則な発火が出ても、原因は2通り考えられます。
#
# - 外から与えたランダムさが、そのまま発火に現れた。
# - 回路そのものが、不規則な発火を作り出した。
#
# 外からの入力を一定にすれば、1つ目の可能性を除けます。それでも発火が不規則なら、回路が作り出したと言えます。
#
# この区別が大切な理由は2つあります。
#
# - 不規則さの説明が先送りにならない。入力元が不規則だからだと考えると、その入力元はなぜ不規則なのかという問いが残り続ける。
# - 不規則な発火を、単なる雑音とみなさずに済む。回路が作ったものなら、結合の強さや、興奮と抑制の釣り合いから調べられる。
#
# ### 実際の脳での変動の源
#
# 実際の脳では、複数の源からの変動が同時に働いていると考えられています。
#
# | 変動の源 | 例 | 扱う回 |
# | --- | --- | --- |
# | 回路の外 | 感覚の入力、ほかの脳領域からの信号 | 202（ポアソン過程で代用） |
# | 回路自身 | 興奮と抑制のやり取りから生まれる不規則さ | 301 |
# | ニューロンの部品 | シナプス（synapse）での伝達の失敗、イオンチャネル（ion channel）の開閉のゆらぎ | 扱わない |
#
# 外と回路自身の境目は、どこまでを1つの回路と見るかで変わります。
# 202では1つのニューロンだけを見たので、ほかのニューロンはすべて外にありました。この回では、その一部を回路の中に取り込みます。
#
# この回で確かめるのは、回路だけでも不規則な発火が生じうることです。
# 実際の脳で、どの源がどれだけ影響しているかまでは分かりません。
#
# ### 目次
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
# **ニューロンの状態と活動**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 膜電位 | membrane potential | $V$ | 細胞膜の外側を基準にした、内側の電位 |
# | 静止膜電位 | resting membrane potential | $E_L$ | 入力がないときに落ち着く膜電位 |
# | スパイク | spike | | 膜電位が十分に上がったときに生じる、約1 msの鋭いパルス |
# | しきい値 | threshold | $V_{th}$ | 発火が起こる目安となる膜電位 |
# | 膜時定数 | membrane time constant | $\tau$ | 膜電位が変化する速さの目安 |
# | 発火率 | firing rate | $\nu$ | 1秒あたりの発火の回数。単位は Hz |
# | CV | Coefficient of Variation、変動係数 | $C_V$ | スパイクの間隔の標準偏差を平均で割った値。規則的なら0、ポアソン過程なら1 |
#
# **ネットワークのつながり**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 興奮性ニューロン | excitatory neuron | 添字 $E$ | 送り先の膜電位を上げるニューロン |
# | 抑制性ニューロン | inhibitory neuron | 添字 $I$ | 送り先の膜電位を下げるニューロン |
# | 再帰結合 | recurrent connection | | 同じネットワークの中のニューロンどうしのつながり |
# | シナプス強度 | synaptic weight | $J$ | 興奮性のスパイクが1つ届いたときの、膜電位の変化量 |
# | 抑制の相対強度 | relative strength of inhibition | $g$ | 抑制性のシナプス強度が、興奮性の何倍かを表す値 |
# | 外部入力 | external input | $\nu_{ext}$ | ネットワークの外の興奮性ニューロンから届くスパイク。記号は、1個あたりの発火率 |
# | 伝達遅延 | synaptic delay | $D$ | 発火してから、送り先の膜電位が変わるまでの時間 |
#
# **集団の活動**
#
# | 用語 | 英語 | 説明 |
# | --- | --- | --- |
# | 集団活動 | population activity | 短い時間窓ごとに数えた、全ニューロンのスパイク数 |
# | 同期 | synchrony | 多数のニューロンが、そろって発火したり休んだりすること |
# | Fano因子 | Fano factor | スパイク数の分散を平均で割った値。この回では集団活動に使い、同期の強さを測る |

# %% [markdown]
# ## 2. 直感的な説明
#
# ニューロンをつなぐと、発火は次の発火を引き起こす入力になります。
# この循環の行き先は、興奮と抑制のどちらが勝つかで変わります。
#
# - **興奮が勝つ場合**: 発火が増えると興奮がさらに増え、発火率は数百 Hz に達する。
# - **抑制が勝つ場合**: 発火が増えると抑制がそれ以上に増え、発火を抑える。発火率は中程度の値に落ち着く。
#
# 抑制が勝つネットワークでは、膜電位の平均がしきい値より少し低い位置に保たれます。
# 202のゆらぎ駆動（fluctuation-driven）の状態が、回路の働きだけで作られるわけです。
#
# 残る疑問は、変動がどこから来るかです。
# 各ニューロンは、ネットワークの中の異なる相手から入力を受けます。
# 相手の発火がばらばらなら、届く入力は時間とともに変動し、受け手の発火もばらばらになります。
# 受け手の発火は、また別のニューロンへの変動する入力になります。
# こうして、**不規則な発火が不規則な発火を支え続ける**可能性があります。
#
# 1つのニューロンの不規則さと、集団の同期は別の性質です。
# 前者はCVで、後者は集団活動のFano因子で測ります。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 Brunelモデル
#
# Brunelが2000年に発表した、LIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルのネットワークを使います。
# 202ではスパイクが届くとコンダクタンス（conductance）が増えましたが、ここでは膜電位が直接 $J$ だけ跳ぶと単純化します。
#
# $$
# \tau \frac{dV_i}{dt} = -(V_i - E_L) + \tau \sum_j J_{ij} \sum_k \delta(t - t_j^k - D) + \text{外部入力}
# $$
#
# $t_j^k$ は、ニューロン $j$ の $k$ 番目の発火時刻です。
# $\delta$ はデルタ関数（delta function）で、時刻 $t_j^k + D$ に膜電位が $J_{ij}$ だけ跳ぶことを表します。
# $J_{ij}$ は、入力元が興奮性なら $J$、抑制性なら $-gJ$ です。
#
# 各ニューロンは、ランダムに選んだ興奮性ニューロン $C_E$ 個と、抑制性ニューロン $C_I = \gamma C_E$ 個から入力を受けます。
# 大脳皮質（cerebral cortex）では興奮性ニューロンが約8割を占めるので、$\gamma = 0.25$ とします。
# さらに、ネットワークの外にある $C_E$ 個の興奮性ニューロンからも、発火率 $\nu_{ext}$ のスパイクが届きます。
#
# ### 3.2 膜電位の平均と変動
#
# どのニューロンも発火率 $\nu$ で、互いに独立に発火しているとします。
# しきい値がないとして202と同じように足し合わせると、膜電位の平均 $\mu$ と分散 $\sigma^2$ は次のようになります。
#
# $$
# \mu = E_L + C_E J \tau \left[ \nu_{ext} + (1 - g\gamma)\, \nu \right], \qquad
# \sigma^2 = \frac{C_E J^2 \tau}{2} \left[ \nu_{ext} + (1 + g^2 \gamma)\, \nu \right]
# $$
#
# 平均の式では、$g\gamma = 1$、つまり $g = 4$ で、ネットワークの中の興奮と抑制が打ち消し合います。
# $g > 4$ なら抑制が勝ちます。一方、分散の式では、抑制は常に変動を増やします。
#
# ### 3.3 発火率の見積もり
#
# 外部入力だけで膜電位の平均がしきい値に届くときの発火率を $\nu_{thr}$ とします。
# 上の式で $\nu = 0$、$\mu = V_{th}$ とすると、次の式になります。
#
# $$
# \nu_{thr} = \frac{V_{th} - E_L}{C_E J \tau}
# $$
#
# 外部入力の強さは、$\eta = \nu_{ext} / \nu_{thr}$ で表します。
# $\eta > 1$ なら、再帰結合がなくてもニューロンは発火し続けます。
#
# $g > 4$ のネットワークでは、発火が増えると $\mu$ が下がり、発火が減ると $\mu$ が上がります。
# その結果、$\mu$ はしきい値の近くに保たれます。
# $\mu \approx V_{th}$ とおいて $\nu$ について解くと、発火率を見積もれます。
#
# $$
# \nu \approx \frac{\nu_{ext} - \nu_{thr}}{g\gamma - 1}
# $$
#
# この式には、しきい値の近くに保たれるという仮定だけを使いました。発火率は、外部入力に対して直線的に増えます。

# %% [markdown]
# ## 4. 実装
#
# この回で使うモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     ext["外部入力"]
#     subgraph net["ネットワーク（LIFニューロン 5000個）"]
#         e(["興奮性 4000個"])
#         i(["抑制性 1000個"])
#     end
#     ext --> e
#     ext --> i
#     e -->|"+J"| e
#     e -->|"+J"| i
#     i -->|"−gJ"| e
#     i -->|"−gJ"| i
# ```
#
# 丸い箱は膜電位を1個ずつ計算するニューロン、四角い箱は外から与える入力です。
# 矢印のラベルは、スパイクが1つ届いたときの膜電位の変化です。ネットワークの中のスパイクは、伝達遅延の後に届きます。
# どのニューロンも、ランダムに選んだ興奮性400個と抑制性100個から入力を受けます。
# 外部入力の元になるニューロンは計算しません。乱数で作ったスパイクか、同じ平均の一定の値を与えます。
#
# 単位は ms と mV です。発火率は、計算の中では 1/ms、表示では Hz を使います。
# グラフ内の文字は英語にしています。ノートブック全体の実行には、2〜3分かかります。
#
# ニューロンの数は、興奮性4000個、抑制性1000個とします。Brunelの論文の4割の規模です。
# 結合の数もその分だけ少ないので、シナプス強度は論文の2倍の 0.2 mV とします。
# LIFモデルのパラメータは、しきい値までの差、リセット電位（reset potential）、膜時定数、不応期（refractory period）を論文に合わせます。

# %%
from dataclasses import dataclass, replace

import brian2 as b2
import matplotlib.pyplot as plt
import numpy as np

from neurons.lif import LIFParams
from neurons.plotting import BLUE, GRAY, ORANGE, apply_style
from neurons.spikes import count_spikes, cv, fano

apply_style()


# %%
@dataclass(frozen=True)
class Network:
    """Brunelモデルのパラメータ。"""

    n_e: int = 4000  # 興奮性ニューロンの数
    n_i: int = 1000  # 抑制性ニューロンの数
    c_e: int = 400  # 1つのニューロンに入力する興奮性ニューロンの数
    c_i: int = 100  # 1つのニューロンに入力する抑制性ニューロンの数
    j: float = 0.2  # シナプス強度 [mV]
    g: float = 6.0  # 抑制の相対強度
    eta: float = 2.0  # 外部入力の強さ（nu_ext / nu_thr）
    delay: tuple[float, float] = (1.5, 1.5)  # 伝達遅延の最小値と最大値 [ms]

    @property
    def n(self):
        """ニューロンの総数。"""
        return self.n_e + self.n_i

    @property
    def gamma(self):
        """興奮性に対する、抑制性の入力元の数の比。"""
        return self.c_i / self.c_e


p = LIFParams(e_l=-65.0, v_th=-45.0, v_reset=-55.0, r=20.0, c=1.0, t_ref=2.0)
base = Network()
dt = 0.1  # [ms]


def threshold_rate(net):
    """外部入力だけでしきい値に届く発火率 nu_thr [1/ms] を求める。"""
    return (p.v_th - p.e_l) / (net.c_e * net.j * p.tau)


def connect(net, rng):
    """入力元の番号を、(ニューロンの数, 入力元の数) の配列で返す。

    番号は、0 から n_e - 1 までが興奮性、n_e 以降が抑制性。
    """
    return np.array(
        [
            np.concatenate(
                [
                    rng.choice(net.n_e, net.c_e, replace=False),
                    net.n_e + rng.choice(net.n_i, net.c_i, replace=False),
                ]
            )
            for _ in range(net.n)
        ]
    )


# %% [markdown]
# 発火したニューロンの送り先には、伝達遅延の後に膜電位の変化が届きます。
# そこで、これから届く変化を時刻ごとにためておく配列 `arriving` を用意します。
# 行は時刻、列はニューロンに対応し、使い終わった行は後の時刻のために再利用します。
#
# 膜電位の初期値は、静止膜電位からしきい値までの間で、ニューロンごとにランダムに決めます。
# 全員を同じ値から始めると、最初の発火がそろい、回路の性質とは関係のない同期が生じるためです。


# %%
def simulate(net, sources, duration, rng, recurrent=True, poisson=True):
    """ネットワークをオイラー法で解き、発火時刻 [ms] とニューロンの番号を返す。

    recurrent=False なら、再帰結合をなくす。
    poisson=False なら、外部入力を同じ平均の一定の値にする。
    """
    n = net.n
    first, last = (round(d / dt) for d in net.delay)
    n_rows = last + 1

    # 入力元ごとに、送り先と遅延を arriving の中の位置（遅延 × n + 送り先）で表す
    source = sources.ravel()
    target = np.repeat(np.arange(n), sources.shape[1])
    order = np.argsort(source, kind="stable")
    position = rng.integers(first, last + 1, len(source)) * n + target[order]
    outgoing = np.split(position, np.cumsum(np.bincount(source, minlength=n))[:-1])

    weight = np.where(np.arange(n) < net.n_e, net.j, -net.g * net.j)
    arriving = np.zeros(n_rows * n)
    ext_count = net.eta * threshold_rate(net) * net.c_e * dt  # 1ステップの平均
    n_ref = round(p.t_ref / dt)
    v = rng.uniform(p.e_l, p.v_th, n)
    last_spike = np.full(n, -n_ref - 1)
    times, ids = [], []

    for k in range(round(duration / dt)):
        row = k % n_rows * n
        ext = rng.poisson(ext_count, n) if poisson else ext_count
        v += dt / p.tau * (p.e_l - v) + arriving[row : row + n] + net.j * ext
        arriving[row : row + n] = 0
        v[k - last_spike <= n_ref] = p.v_reset

        fired = np.flatnonzero(v >= p.v_th)
        if len(fired) == 0:
            continue
        v[fired] = p.v_reset
        last_spike[fired] = k
        times.append(np.full(len(fired), (k + 1) * dt))
        ids.append(fired)
        if recurrent:
            for i in fired:
                # 同じ送り先は重複しないので、まとめて足せる
                arriving[(row + outgoing[i]) % len(arriving)] += weight[i]

    if not times:
        return np.array([]), np.array([], dtype=int)
    return np.concatenate(times), np.concatenate(ids)


# %% [markdown]
# 活動は、次の3つの値で要約します。始めの 200 ms は、初期値の影響が残るので除きます。
#
# - **発火率**: 全ニューロンの平均。
# - **CV**: ニューロンごとに求めた値の平均。スパイクが5回以上のニューロンだけを使う。
# - **Fano因子**: 1 ms の時間窓ごとに数えた集団活動の、分散と平均の比。
#
# ニューロンが互いに独立に発火していれば、集団活動のFano因子はほぼ1です。
# そろって発火すると、集団活動が大きく波打つので、1より大きくなります。
# 値はニューロンの数にも左右されるため、同じ大きさのネットワークどうしで比べます。

# %%
settle = 200.0  # 除く期間 [ms]


def population_activity(times, duration):
    """始めの settle を除き、1 ms ごとに全ニューロンのスパイク数を数える。"""
    return count_spikes(times - settle, 1.0, duration - settle)


def summarize(times, ids, net, duration):
    """平均の発火率 [Hz]、CVの平均、集団活動のFano因子を返す。"""
    kept = times > settle
    rate = kept.sum() / net.n / (duration - settle) * 1000
    order = np.argsort(ids[kept], kind="stable")  # 時刻の順は保たれる
    ends = np.cumsum(np.bincount(ids[kept], minlength=net.n))[:-1]
    trains = np.split(times[kept][order], ends)
    mean_cv = np.mean([cv(s) for s in trains if len(s) >= 5])
    return rate, mean_cv, fano(population_activity(times, duration))


def plot_activity(axes, times, ids, net, duration, title):
    """最後の 200 ms のラスタープロットと集団活動を、上下に描く。"""
    start = duration - 200
    # 興奮性80個と抑制性20個を表示する
    for lo, n_shown, offset, color in [(0, 80, 20, ORANGE), (net.n_e, 20, 0, BLUE)]:
        shown = (ids >= lo) & (ids < lo + n_shown) & (times > start)
        y = ids[shown] - lo + offset
        axes[0].plot(times[shown] - start, y, ".", ms=2.5, color=color)
    axes[0].set_title(title)
    axes[0].set_yticks([])
    activity = population_activity(times, duration)[-200:]
    # 1 ms あたりのスパイク数を、1ニューロンあたりの発火率 [Hz] に直す
    axes[1].plot(np.arange(200), activity / net.n * 1000, color=GRAY, lw=1)
    axes[1].set_xlabel("Time (ms)")
    axes[1].set_ylim(bottom=0)


# %% [markdown]
# 標準の条件（$g = 6$、$\eta = 2$）で動かします。

# %%
duration = 1000.0  # [ms]
rng = np.random.default_rng(0)
sources = connect(base, rng)
base_spikes = simulate(base, sources, duration, rng)
base_summary = summarize(*base_spikes, base, duration)

fig, axes = plt.subplots(
    2, 1, figsize=(7, 4), sharex=True, height_ratios=[2, 1], layout="constrained"
)
plot_activity(axes, *base_spikes, base, duration, "g = 6, η = 2")
axes[0].set_ylabel("Neurons\n(blue: inhibitory)")
axes[1].set_ylabel("Rate (Hz)")
plt.show()


def predicted_rate(net):
    """3.3節の式で、発火率 [Hz] を見積もる。"""
    return (net.eta - 1) * threshold_rate(net) / (net.g * net.gamma - 1) * 1000


print("発火率 {:.1f} Hz、CV {:.2f}、Fano因子 {:.0f}".format(*base_summary))
print(f"3.3節の見積もり {predicted_rate(base):.1f} Hz")
assert abs(base_summary[0] / predicted_rate(base) - 1) < 0.2

# %% [markdown]
# 上の図の点は、1つのスパイクを表します。各ニューロンの発火の間隔はばらついています。
# 発火率は、3.3節の見積もりに近い値です。
#
# ### Brian2との比較
#
# [Brian2](https://brian2.readthedocs.io/)は、スパイキングニューラルネットワーク（spiking neural network）を数式で記述して計算するライブラリです。
# 同じ結合を使って同じモデルを書き、自作の結果と比べます。
# 微分方程式の解き方と乱数が違うため、スパイクの時刻は一致しません。比べるのは、活動を要約した3つの値です。


# %%
def simulate_brian2(net, sources, duration, seed):
    """simulate と同じモデルをBrian2で解く。伝達遅延は一定とする。"""
    b2.prefs.codegen.target = "numpy"  # Cコンパイラがなくても動くようにする
    b2.start_scope()
    b2.seed(seed)
    b2.defaultclock.dt = dt * b2.ms

    neurons = b2.NeuronGroup(
        net.n,
        "dv/dt = (e_l - v) / tau : 1 (unless refractory)",
        threshold="v >= v_th",
        reset="v = v_reset",
        refractory=p.t_ref * b2.ms,
        method="exact",
        namespace={
            "e_l": p.e_l,
            "v_th": p.v_th,
            "v_reset": p.v_reset,
            "tau": p.tau * b2.ms,
        },
    )
    neurons.v = np.random.default_rng(seed).uniform(p.e_l, p.v_th, net.n)

    source = sources.ravel()
    synapses = b2.Synapses(
        neurons, neurons, "w : 1", on_pre="v_post += w", delay=net.delay[0] * b2.ms
    )
    synapses.connect(i=source, j=np.repeat(np.arange(net.n), sources.shape[1]))
    synapses.w = np.where(source < net.n_e, net.j, -net.g * net.j)

    external = b2.PoissonInput(
        neurons, "v", net.c_e, net.eta * threshold_rate(net) / b2.ms, net.j
    )
    monitor = b2.SpikeMonitor(neurons)
    b2.Network(neurons, synapses, external, monitor).run(duration * b2.ms)
    return np.asarray(monitor.t / b2.ms), np.asarray(monitor.i)


brian_spikes = simulate_brian2(base, sources, duration, seed=1)
brian_summary = summarize(*brian_spikes, base, duration)

for name, values in [("自作", base_summary), ("Brian2", brian_summary)]:
    print("{}: 発火率 {:.1f} Hz、CV {:.2f}、Fano因子 {:.0f}".format(name, *values))
assert abs(brian_summary[0] / base_summary[0] - 1) < 0.05
assert abs(brian_summary[1] - base_summary[1]) < 0.05
assert abs(brian_summary[2] / base_summary[2] - 1) < 0.4

# %% [markdown]
# 3つの値は、どれも近くなりました。
#
# 自作版では、遅れて届く変化の管理や不応期の処理を自分で書きました。
# Brian2では、膜電位の式と、スパイクが届いたときの変化を書くだけで済みます。
# 仕組みを学ぶには自作が、複雑なモデルを試すにはBrian2が向いています。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 不規則さはどこから生まれるか
#
# 標準の条件では、外部入力がポアソン過程でした。
# 発火が不規則なのは、外部入力がランダムだからかもしれません。そこで、次の3つを比べます。
#
# | 条件 | 再帰結合 | 外部入力 |
# | --- | --- | --- |
# | Isolated, Poisson | なし | ポアソン過程 |
# | Network, constant | あり | 一定 |
# | Network, Poisson | あり | ポアソン過程（標準の条件） |
#
# 2つ目の条件では、結合と膜電位の初期値を決めた後に、ランダムな要素は何もありません。

# %%
origins = {
    "Isolated, Poisson": simulate(base, sources, duration, rng, recurrent=False),
    "Network, constant": simulate(base, sources, duration, rng, poisson=False),
    "Network, Poisson": base_spikes,
}

fig, axes = plt.subplots(3, 1, figsize=(7, 4.5), sharex=True, layout="constrained")
origin_cv = {}
for ax, (name, (times, ids)) in zip(axes, origins.items()):
    rate, origin_cv[name], _ = summarize(times, ids, base, duration)
    trains = [times[(ids == i) & (times > 500)] - 500 for i in range(8)]
    ax.eventplot(trains, colors=ORANGE, linelengths=0.7, linewidths=1.2)
    ax.set_title(f"{name}: {rate:.0f} Hz, CV = {origin_cv[name]:.2f}")
    ax.set_yticks([])
    ax.set_ylabel("Neurons")
axes[-1].set_xlabel("Time (ms)")
axes[-1].set_xlim(0, 500)
plt.show()

assert origin_cv["Network, constant"] > origin_cv["Isolated, Poisson"] + 0.3

# %% [markdown]
# 再帰結合がないと、外部入力がランダムでも発火は規則的です。
# 逆に、外部入力が一定でも、再帰結合があれば発火は不規則になります。
# **不規則さの主な源は、外部入力ではなく回路の中にあります。**
#
# 3.2節の式に、測った発火率を入れて確かめます。

# %%
nu_ext = base.eta * threshold_rate(base)
scale = base.c_e * base.j * p.tau
for name, nu in [("再帰結合なし", 0.0), ("再帰結合あり", base_summary[0] / 1000)]:
    mu = p.e_l + scale * (nu_ext + (1 - base.g * base.gamma) * nu)
    var = scale * base.j / 2 * (nu_ext + (1 + base.g**2 * base.gamma) * nu)
    print(f"{name}: 膜電位の平均 {mu:.1f} mV、標準偏差 {np.sqrt(var):.1f} mV")

# %% [markdown]
# 再帰結合がないと、膜電位の平均はしきい値の −45 mV を大きく上回ります。これは202の平均駆動（mean-driven）の状態です。
# 再帰結合があると、平均はしきい値より低くなり、標準偏差は3倍以上になります。
# 抑制が平均を下げ、ネットワークの中の発火が変動を増やすため、ゆらぎ駆動の状態になります。
#
# ### 5.2 抑制を強めると発火はどう変わるか
#
# 外部入力を変えずに、抑制の相対強度 $g$ を3から8まで変えます。
# 発火率が低いと、短い記録では長い間隔を取りこぼし、CVが小さめに出ます。そこで、$g \geq 6$ では記録を長くします。

# %%
gs = np.array([3, 3.5, 4, 4.5, 5, 6, 7, 8])
sweep = []
for g in gs:
    net = replace(base, g=g)
    recorded = 2200.0 if g >= 6 else 700.0  # [ms]
    spikes = simulate(net, sources, recorded, rng)
    sweep.append(summarize(*spikes, net, recorded))
rates, cvs, _ = np.array(sweep).T

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharex=True, layout="constrained")
axes[0].plot(gs, rates, "o-", color=BLUE, mec="white", ms=7, label="Simulation")
g_line = np.linspace(4.3, 8, 100)
estimate = [predicted_rate(replace(base, g=g)) for g in g_line]
axes[0].plot(g_line, estimate, color=ORANGE, lw=1.5, label="Estimate (section 3.3)")
axes[0].set_ylabel("Firing rate (Hz)")
axes[0].legend()
axes[1].plot(gs, cvs, "o-", color=BLUE, mec="white", ms=7)
axes[1].set_ylabel("CV")
axes[1].set_ylim(0, 1)
for ax in axes:
    ax.axvline(4, color=GRAY, lw=1, ls="--")
    ax.set_xlabel("Relative strength of inhibition g")
plt.show()

for g, r, c in zip(gs, rates, cvs):
    print(f"g = {g:.1f}: 発火率 {r:5.1f} Hz、CV = {c:.2f}")

# %% [markdown]
# 破線の $g = 4$ は、興奮と抑制が打ち消し合う境目です。
#
# - **$g < 4$**: 興奮が勝ち、発火率は数百 Hz まで上がり、発火は規則的です。
# - **$g > 4$**: 抑制が勝ち、発火率は大きく下がります。$g$ を大きくするほど、発火は不規則になります。
#
# $g \geq 5$ では、発火率は3.3節の見積もりとおおむね合います。
# $g = 4$ の近くでは見積もりが無限大に向かうため、一致しません。
# $g$ が大きいと、発火率は見積もりより少し高くなります。変動が大きく、膜電位の平均がしきい値より低くても発火できるためです。
#
# ### 5.3 同期状態と非同期状態
#
# 各ニューロンが不規則に発火していても、集団としては同期していることがあります。
# Brunelは、$g$ と $\eta$ の組み合わせによって4つの状態が現れることを示しました。代表的な条件で再現します。
#
# | 状態 | 略称 | $g$ | $\eta$ |
# | --- | --- | --- | --- |
# | 同期・規則的 | SR（Synchronous Regular） | 3 | 2 |
# | 非同期・不規則 | AI（Asynchronous Irregular） | 6 | 2 |
# | 同期・不規則（速い振動） | SI（Synchronous Irregular） fast | 6 | 4 |
# | 同期・不規則（遅い振動） | SI slow | 4.5 | 0.9 |

# %%
states = {
    "SR": replace(base, g=3.0),
    "AI": base,
    "SI fast": replace(base, eta=4.0),
    "SI slow": replace(base, g=4.5, eta=0.9),
}
state_spikes = {
    name: base_spikes if net is base else simulate(net, sources, duration, rng)
    for name, net in states.items()
}

fig, axes = plt.subplots(
    2, 4, figsize=(11, 4), sharex=True, height_ratios=[2, 1], layout="constrained"
)
state_fano = {}
for col, (name, net) in zip(axes.T, states.items()):
    spikes = state_spikes[name]
    rate, mean_cv, state_fano[name] = summarize(*spikes, net, duration)
    plot_activity(col, *spikes, net, duration, f"{name} (g = {net.g:g}, η = {net.eta})")
    print(
        f"{name}: 発火率 {rate:.0f} Hz、CV {mean_cv:.2f}、Fano因子 {state_fano[name]:.0f}"
    )
axes[0, 0].set_ylabel("Neurons\n(blue: inhibitory)")
axes[1, 0].set_ylabel("Rate (Hz)")
plt.show()

assert state_fano["AI"] == min(state_fano.values())

# %% [markdown]
# 下の段の縦軸は、図ごとに範囲が違います。
#
# - **SR**: 興奮が勝ち、集団がそろって、速く規則的に発火します。
# - **AI**: 4つの中で、集団活動の波が最も小さい状態です。大脳皮質で見られる活動に近いと考えられています。
# - **SI fast**: 集団活動は速く振動しますが、各ニューロンは振動のたびに発火するわけではありません。
# - **SI slow**: 外部入力が弱く、集団がまとまって発火しては静まることを繰り返します。
#
# AIでも、Fano因子は1を大きく超えています。
# どの2つのニューロンも入力元の約1割を共有するうえ、次の節で調べる速い振動も弱く残っているため、発火は独立になりません。
#
# SI slow は発火率が低く、1ニューロンあたりのスパイクが7個ほどしかないので、CVは実際より小さめに出ています。
#
# ### 5.4 速い振動は伝達遅延から生まれる
#
# SI fast の振動は、抑制が遅れて届くことで生じます。
#
# 1. 集団の発火が増える。
# 2. 伝達遅延の後に、強い抑制が一斉に届き、発火が減る。
# 3. さらに伝達遅延の後に、抑制が弱まり、発火がまた増える。
#
# この説明が正しければ、抑制が一斉に届かないようにすると、振動は弱まるはずです。
# 平均の伝達遅延を 1.5 ms に保ったまま、結合ごとに 0.1 ms から 2.9 ms までばらつかせます。

# %%
fast = states["SI fast"]
spread = replace(fast, delay=(0.1, 2.9))
delay_spikes = {
    "Same delay": (fast, state_spikes["SI fast"]),
    "Spread delays": (spread, simulate(spread, sources, duration, rng)),
}

fig, axes = plt.subplots(1, 2, figsize=(9, 3), sharey=True, layout="constrained")
delay_summary = {}
for ax, (name, (net, spikes)) in zip(axes, delay_spikes.items()):
    delay_summary[name] = summarize(*spikes, net, duration)
    activity = population_activity(spikes[0], duration)
    ax.plot(np.arange(200), activity[-200:] / net.n * 1000, color=BLUE, lw=1.2)
    ax.set_title(name)
    ax.set_xlabel("Time (ms)")
    ax.set_ylim(bottom=0)
    power = np.abs(np.fft.rfft(activity - activity.mean())) ** 2
    peak = np.fft.rfftfreq(len(activity), 1e-3)[power.argmax()]
    print(
        "{}: 発火率 {:.0f} Hz、CV {:.2f}、Fano因子 {:.0f}".format(
            name, *delay_summary[name]
        )
        + f"、最も強い振動 {peak:.0f} Hz"
    )
axes[0].set_ylabel("Rate (Hz)")
plt.show()

same, spread_out = delay_summary.values()
assert abs(spread_out[0] / same[0] - 1) < 0.1
assert spread_out[2] < same[2] / 2

# %% [markdown]
# 伝達遅延をばらつかせると、発火率はほとんど変わらないまま、振動が弱まり、Fano因子が大きく下がります。
#
# 発火率を決めるのは興奮と抑制の釣り合いで、同期の強さを左右するのは入力が届くタイミングです。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **伝達遅延と振動の周波数**: 5.4節の「Same delay」の条件で、伝達遅延を 3 ms にしてください。
#    最も強い振動の周波数は、どう変わるでしょうか。
# 2. **シナプス強度と不規則さ**: 標準の条件で、シナプス強度を半分の 0.1 mV にしてください。
#    $\eta$ は変えません。発火率、膜電位の標準偏差、CVは、どう変わるでしょうか。
# 3. **小さな違いの広がり**: 外部入力を一定にし、1つのニューロンの膜電位の初期値だけをずらしてください。
#    ずらす量が 0.1 mV のときと 1 mV のときで、ネットワーク全体のスパイクの時刻は、ずらす前と一致し続けるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `replace(fast, delay=(3.0, 3.0))` を使います。5.4節の手順では、発火が増えてから再び増えるまでに、伝達遅延が2回入ります。
#    膜電位の変化にも時間がかかるので、振動の周期は伝達遅延の2倍より長くなります。
# 2. `replace(base, j=0.1)` を使います。$\nu_{thr}$ が変わるので、$\nu_{ext}$ も2倍になります。
#    発火率 $\nu$ も変わるので、3.2節の分散の式には、シミュレーションで測り直した値を代入します。
# 3. `simulate` の中で `v` の初期値を決めた直後に `v[0] += 1.0` を加えたものを、別の関数として用意します。
#    2回の計算には、同じシードで作った `rng` を渡します。`poisson=False` も指定してください。
#    スパイクの時刻と番号を先頭から比べ、最初に食い違う時刻を探します。
#    1つのスパイクの有無や時刻が変わるかどうかが、違いが広がるかどうかの分かれ目です。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **不規則な発火は回路から自然に生じるか。**
# 生じます。抑制が勝つネットワークでは、外部入力が一定でも、各ニューロンは不規則に発火します。
#
# - 抑制が勝つと、膜電位の平均はしきい値より低い位置に保たれます。ネットワークの中の発火が変動を生み、不規則な発火が続きます。
# - 興奮が勝つと、発火率は数百 Hz まで上がり、発火は規則的になります。
# - 各ニューロンの不規則さと、集団の同期は別の性質です。不規則に発火しながら、集団として振動する状態もあります。
# - 抑制が遅れて一斉に届くと、速い振動が生じます。伝達遅延がばらつくと、振動は弱まります。
#
# この回では、シナプス強度を固定しました。
# シナプス強度がスパイクのタイミングに応じて変わる仕組みは、401で扱います。
#
# 次の103では、単一ニューロンに戻り、FitzHugh-Nagumoモデルを使って、発火の有無が何で決まるのかを調べます。
#
# ### 参考文献
#
# - Brunel, "Dynamics of sparsely connected networks of excitatory and inhibitory spiking neurons",
#   *Journal of Computational Neuroscience*, 8(3), 2000
# - van Vreeswijk and Sompolinsky, "Chaos in neuronal networks with balanced excitatory and inhibitory activity",
#   *Science*, 274(5293), 1996
# - Gerstner et al., *Neuronal Dynamics*,
#   [13.4 Networks of leaky integrate-and-fire neurons](https://neuronaldynamics.epfl.ch/online/Ch13.S4.html)
# - Stimberg, Brette and Goodman, "Brian 2, an intuitive and efficient neural simulator", *eLife*, 8, e47314, 2019
