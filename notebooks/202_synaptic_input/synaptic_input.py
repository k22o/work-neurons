# %% [markdown]
# # 202 シナプス入力
#
# **問い: 興奮と抑制の釣り合いで発火はどう変わるか**
#
# 101のLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルは、一定の電流を流すと規則的に発火（firing）しました。
# 一方、201で見たように、大脳皮質（cerebral cortex）の発火は不規則です。
# このノートブックでは、一定の電流の代わりに多数のシナプス（synapse）からの入力を与え、不規則な発火が生じる条件を調べます。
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
# **ニューロンの状態と活動**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 膜電位 | membrane potential | $V$ | 細胞膜の外側を基準にした、内側の電位 |
# | 静止膜電位 | resting membrane potential | $E_L$ | 入力がないときに落ち着く膜電位。約 −65 mV |
# | スパイク | spike | | 膜電位が十分に上がったときに生じる、約1 msの鋭いパルス |
# | 発火 | firing | | スパイクが生じること |
# | しきい値 | threshold | $V_{th}$ | 発火が起こる目安となる膜電位 |
# | 発火率 | firing rate | $r$ | 1秒あたりの発火の回数。単位は Hz |
# | ISI | Interspike Interval、スパイク間隔 | | 隣り合うスパイクの時間間隔 |
# | CV | Coefficient of Variation、変動係数 | $C_V$ | ISIの標準偏差を平均で割った値。規則的なら0、ポアソン過程なら1 |
#
# **シナプスからの入力**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | シナプス | synapse | | ニューロンから別のニューロンへ信号を伝える接続部 |
# | シナプス前ニューロン | presynaptic neuron | | シナプスに信号を送る側のニューロン |
# | 興奮 | excitation | 添字 $e$ | 膜電位を上げ、発火を促す働き |
# | 抑制 | inhibition | 添字 $i$ | 発火を抑える働き |
# | コンダクタンス | conductance | $g$ | 電流の通しやすさ。抵抗の逆数 |
# | 反転電位 | reversal potential | $E_e, E_i$ | そのシナプスの電流が0になる膜電位 |
# | シナプス強度 | synaptic weight | $w$ | スパイクが1つ届いたときの、コンダクタンスの増加量 |
# | シナプス時定数 | synaptic time constant | $\tau_e, \tau_i$ | 増えたコンダクタンスが元に戻る速さの目安 |
# | 膜時定数 | membrane time constant | $\tau$ | 膜電位が変化する速さの目安 |
# | ポアソン過程 | Poisson process | | どの瞬間も、過去と無関係に同じ確率で出来事が起こるモデル |
#
# 興奮と抑制は、3節の式では同じ形で表されます。膜電位を上げるか、発火を抑えるかの違いは、反転電位から生まれます。
# 興奮の $E_e$（約 0 mV）はしきい値より高いので膜電位を上げ、抑制の $E_i$（約 −75 mV）はしきい値より低いので発火を抑えます。

# %% [markdown]
# ## 2. 考え方
#
# 大脳皮質のニューロンは、数千個のシナプスから入力を受けます。
# 個々の入力がランダムでも、それだけで発火が不規則になるとは限りません。
#
# - **興奮だけの場合**: 多数の入力を足し合わせると、ばらつきは平均に比べて小さくなる。
#   入力はほぼ一定の電流とみなせるので、101と同じように規則的に発火する。
# - **興奮と抑制が釣り合う場合**: 膜電位を上げる働きと下げる働きが打ち消し合い、膜電位の平均はしきい値より低くなる。
#   しかし、ランダムな変動は打ち消し合わずに残る。変動がたまたましきい値を超えたときだけ発火するので、発火は不規則になる。
#
# 平均は打ち消し合い、変動は残ることが、この回の鍵です。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 コンダクタンスで表すシナプス
#
# スパイクが届くと、シナプスのイオンチャネル（ion channel）が開き、コンダクタンスが増えます。
# 興奮と抑制のコンダクタンス $g_e$、$g_i$ を、LIFモデルの膜の式に加えます。
#
# $$
# C \frac{dV}{dt} = -g_L (V - E_L) - g_e(t) (V - E_e) - g_i(t) (V - E_i)
# $$
#
# $C$ は膜容量（membrane capacitance）、$g_L$ は漏れ電流（leak current）のコンダクタンスで、101の膜抵抗（membrane resistance）$R$ の逆数です。
# シナプスの電流は、膜電位と反転電位の差に比例します。膜電位によらない101の入力電流とは、この点が違います。
#
# コンダクタンスは、スパイクが届くたびに $w$ だけ増え、その後は時定数 $\tau_s$ で減ります。$s$ は $e$ または $i$ です。
#
# $$
# \frac{dg_s}{dt} = -\frac{g_s}{\tau_s}, \qquad \text{スパイクが届いたら } g_s \to g_s + w_s
# $$
#
# シナプス前ニューロンは $K_s$ 個あり、それぞれが独立に、発火率 $r_s$ のポアソン過程で発火するとします。
# 独立なポアソン過程を合わせたものもポアソン過程なので、届くスパイクの合計は、発火率 $K_s r_s$ の1つのポアソン過程として扱えます。
# つまり、受け手のニューロンから見ると、多数の入力元があることは、1つの入力元の発火率が $K_s$ 倍になることと同じです。
# たとえば、5 Hz で発火する入力元が800個あれば、4000 Hz で発火する入力元が1つあるとみなせます。
#
# この置き換えができるのは、入力元が互いに独立で、シナプス強度がどれも同じだからです。
# 興奮と抑制は膜電位への働きが違うので、別々にまとめます。
#
# ### 3.2 コンダクタンスの平均と変動
#
# 1つのスパイクは、コンダクタンスに $w_s e^{-t/\tau_s}$ だけ寄与します。
# ポアソン過程で届く寄与を足し合わせると、平均と分散は次のようになります。これをキャンベルの定理（Campbell's theorem）と呼びます。
#
# $$
# \bar{g}_s = K_s r_s \int_0^\infty w_s e^{-t/\tau_s}\, dt = K_s r_s w_s \tau_s, \qquad
# \sigma_{g_s}^2 = K_s r_s \int_0^\infty \left( w_s e^{-t/\tau_s} \right)^2 dt = \frac{K_s r_s w_s^2 \tau_s}{2}
# $$
#
# 平均に対する標準偏差の比は $1/\sqrt{2 K_s r_s \tau_s}$ です。入力の数が多いほど、変動は相対的に小さくなります。
#
# ### 3.3 膜電位の平均と変動
#
# しきい値がないとして、膜電位の平均 $\bar{V}$ を求めます。
# コンダクタンスを平均値で置き換え、3つの電流が釣り合う膜電位を求めると、反転電位の重みつき平均になります。
#
# $$
# \bar{V} \approx \frac{g_L E_L + \bar{g}_e E_e + \bar{g}_i E_i}{g_{tot}}, \qquad g_{tot} = g_L + \bar{g}_e + \bar{g}_i
# $$
#
# 膜電位が変化する速さも変わります。入力があるときの膜時定数は、$\tau_{eff} = C / g_{tot}$ です。
# 入力が多いほど膜から電流が漏れやすくなり、膜電位は速く変化します。
#
# 膜電位の分散は、興奮による分散と抑制による分散の和で近似できます。両者が独立に変動するためです。
#
# $$
# \sigma_V^2 \approx \sum_{s = e, i} \left( \frac{\sigma_{g_s} (E_s - \bar{V})}{g_{tot}} \right)^2 \frac{\tau_s}{\tau_s + \tau_{eff}}
# $$
#
# 最後の分数は、膜が速い変動をならす効果です。
#
# 平均の式では、$E_i$ が低いため、抑制は興奮の効果を打ち消します。
# 一方、分散の式はどちらの項も正なので、**抑制による変動は興奮による変動に加わります**。

# %% [markdown]
# ## 4. 実装
#
# この回で使うモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     e["興奮性の入力 800個分<br>（乱数で作成）"] --> ge(["興奮の<br>コンダクタンス"])
#     i["抑制性の入力 200個分<br>（乱数で作成）"] --> gi(["抑制の<br>コンダクタンス"])
#     ge -->|"上げる"| post(["受け手<br>LIFニューロン 1個"])
#     gi -->|"下げる"| post
#     post --> out["出力のスパイク"]
# ```
#
# 丸い箱は時間とともに変わる変数、四角い箱は入力と出力のスパイクです。
# 膜電位を計算するのは、受け手の1個だけです。
# シナプス前ニューロンは計算せず、届くスパイクの合計を、興奮と抑制のそれぞれで1つのポアソン過程として作ります。
#
# 単位は ms、mV、nA、nF、μS にそろえます。μS × mV = nA なので、換算係数は不要です。
# グラフ内の文字は英語にしています。
#
# LIFモデルのパラメータは101と同じものを使います。
# 興奮の反転電位は 0 mV、抑制の反転電位は −75 mV とします。
# 抑制の反転電位は、GABA（Gamma-Aminobutyric Acid、γ-アミノ酪酸）で開くチャネルを想定した値です。
# 実際の値は細胞内の Cl⁻ の濃度によって変わり、102の表では −64 mV でした。静止膜電位に近い場合は、演習問題1で調べます。

# %%
from dataclasses import dataclass, replace

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import lfilter

from neurons.lif import LIFParams
from neurons.plotting import BLUE, GRAY, ORANGE, apply_style
from neurons.spikes import cv

apply_style()


# %%
@dataclass(frozen=True)
class Synapse:
    """同じ種類のシナプスをまとめたパラメータ。"""

    n: int  # シナプス前ニューロンの数
    w: float  # シナプス強度 [μS]
    tau: float  # シナプス時定数 [ms]
    e_rev: float  # 反転電位 [mV]


p = LIFParams()
exc = Synapse(n=800, w=0.003, tau=5.0, e_rev=0.0)
inh = Synapse(n=200, w=0.012, tau=10.0, e_rev=-75.0)
dt = 0.1  # [ms]


def conductance(spike_counts, syn, dt):
    """各ステップに届いたスパイク数から、コンダクタンス [μS] を求める。"""
    # g[k] = g[k-1] * exp(-dt / tau) + w * spike_counts[k]
    return lfilter([syn.w], [1, -np.exp(-dt / syn.tau)], spike_counts)


def poisson_input(rate, syn, duration, dt, rng):
    """シナプス前ニューロンが rate [Hz] で発火するときの、コンダクタンスを作る。"""
    mean_count = syn.n * rate / 1000 * dt
    return conductance(rng.poisson(mean_count, round(duration / dt)), syn, dt)


def simulate(g_e, g_i, dt, params):
    """シナプス入力を受けるLIFモデルをオイラー法で解く。

    膜電位 [mV] と、発火時刻 [ms] の配列を返す。
    """
    n_ref = round(params.t_ref / dt)
    v = params.e_l
    refractory = 0  # 不応期の残りステップ数
    trace = np.empty(len(g_e))
    spikes = []

    # Pythonの数値に変えておくと、繰り返しの計算が速くなる
    for k, (ge, gi) in enumerate(zip(g_e.tolist(), g_i.tolist())):
        if refractory > 0:
            refractory -= 1
        else:
            current = ge * (exc.e_rev - v) + gi * (inh.e_rev - v)
            v += dt / params.tau * (params.e_l - v + params.r * current)
            if v >= params.v_th:
                spikes.append((k + 1) * dt)
                v = params.v_reset
                refractory = n_ref
        trace[k] = v

    return trace, np.array(spikes)


# %% [markdown]
# まず、興奮の入力または抑制の入力のどちらか1つに、スパイクが1つだけ届いたときの膜電位の変化を見ます。
# 膜電位を −65 mV と −55 mV に保っておき、それぞれの変化量を比べます。

# %%
t = np.arange(round(60 / dt)) * dt
one_spike = (np.arange(len(t)) == round(5 / dt)).astype(float)
silent = np.zeros(len(t))

fig, axes = plt.subplots(1, 2, figsize=(8, 3), sharex=True, sharey=True)
for ax, v0 in zip(axes, [-65.0, -55.0]):
    # 静止膜電位を変えて、入力がないときの膜電位を v0 に保つ
    q = replace(p, e_l=v0)
    epsp = simulate(conductance(one_spike, exc, dt), silent, dt, q)[0] - v0
    ipsp = simulate(silent, conductance(one_spike, inh, dt), dt, q)[0] - v0
    ax.plot(t, epsp, color=ORANGE, label="Excitatory")
    ax.plot(t, ipsp, color=BLUE, label="Inhibitory")
    ax.axhline(0, color=GRAY, lw=1, ls="--")
    ax.set_title(f"V = {v0:.0f} mV")
    ax.set_xlabel("Time (ms)")
    print(f"{v0:.0f} mV: 興奮 {epsp.max():+.2f} mV、抑制 {ipsp.min():+.2f} mV")
axes[0].set_ylabel("Change in V (mV)")
axes[0].legend()
fig.tight_layout()
plt.show()

# %% [markdown]
# 1つのスパイクによる変化は 1 mV に届きません。しきい値までの 15 mV を超えるには、多数の入力が必要です。
#
# 抑制の効果は、膜電位が高いほど大きくなります。反転電位の −75 mV から離れるほど、電流が増えるためです。
# 抑制は、ニューロンが発火に近づいたときに強く働きます。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 抑制を強めると発火はどう変わるか
#
# 興奮性のシナプス前ニューロン800個を 5 Hz で発火させ、抑制性の200個の発火率を0から 5 Hz まで変えます。

# %%
rng = np.random.default_rng(0)
duration = 60_000.0  # 60秒 [ms]
rate_e = 5.0
rates_i = np.arange(0, 5.1, 1)
inputs = [
    (
        poisson_input(rate_e, exc, duration, dt, rng),
        poisson_input(r, inh, duration, dt, rng),
    )
    for r in rates_i
]

results = [simulate(g_e, g_i, dt, p) for g_e, g_i in inputs]
rates_out = np.array([len(spikes) / duration * 1000 for _, spikes in results])
cvs = np.array([cv(spikes) for _, spikes in results])

shown = slice(round(1000 / dt), round(1500 / dt))
t = np.arange(shown.stop - shown.start) * dt
fig, axes = plt.subplots(3, 1, figsize=(7, 5), sharex=True, sharey=True)
for ax, k in zip(axes, [0, 2, 4]):
    trace, spikes = results[k]
    ax.plot(t, trace[shown], color=BLUE, lw=1.2)
    in_view = spikes[(spikes >= 1000) & (spikes < 1500)] - 1000
    ax.vlines(in_view, p.v_th, -40, color=BLUE, lw=1.2)
    ax.axhline(p.v_th, color=GRAY, lw=1, ls="--")
    ax.set_title(f"Inhibition {rates_i[k]:.0f} Hz")
    ax.set_ylabel("V (mV)")
axes[-1].set_xlabel("Time (ms)")
fig.tight_layout()
plt.show()

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharex=True)
axes[0].plot(rates_i, rates_out, "o-", color=BLUE, mec="white", ms=7)
axes[0].set_ylabel("Output firing rate (Hz)")
axes[1].plot(rates_i, cvs, "o-", color=BLUE, mec="white", ms=7)
axes[1].axhline(1, color=GRAY, lw=1, ls="--")
axes[1].text(0, 1.03, "Poisson process", color=GRAY, fontsize=9)
axes[1].set_ylabel("CV")
axes[1].set_ylim(0, 1.4)
for ax in axes:
    ax.set_xlabel("Inhibitory presynaptic rate (Hz)")
fig.tight_layout()
plt.show()

for r, out, c in zip(rates_i, rates_out, cvs):
    print(f"抑制 {r:.0f} Hz: 発火率 {out:5.1f} Hz, CV = {c:.2f}")

# %% [markdown]
# しきい値から上に伸びる縦線は、発火時刻の目印です。
#
# 抑制がないと、ニューロンは速く規則的に発火します。
# 抑制を強めると発火率が下がり、CVはポアソン過程の1に近づきます。
# 抑制が 5 Hz のときは発火が130回ほどしかないため、CVの推定には誤差があります。
#
# 発火が不規則になる理由を、膜電位の平均と標準偏差から調べます。
# 発火とリセットの影響を除くため、しきい値を無限大にして、同じ入力をもう一度与えます。


# %%
def theory(rate_e, rate_i, params):
    """膜電位の平均と標準偏差 [mV]、入力があるときの膜時定数 [ms] を近似式で求める。"""
    inputs = [(exc, rate_e / 1000), (inh, rate_i / 1000)]
    g_l = 1 / params.r
    g_mean = [s.n * r * s.w * s.tau for s, r in inputs]
    g_tot = g_l + sum(g_mean)
    v_mean = (
        g_l * params.e_l + sum(g * s.e_rev for g, (s, _) in zip(g_mean, inputs))
    ) / g_tot
    tau_eff = params.c / g_tot
    var = sum(
        s.n
        * r
        * s.w**2
        * s.tau
        / 2
        * ((s.e_rev - v_mean) / g_tot) ** 2
        * s.tau
        / (s.tau + tau_eff)
        for s, r in inputs
    )
    return v_mean, np.sqrt(var), tau_eff


no_spike = replace(p, v_th=np.inf)
settled = round(100 / dt)  # 入力を始めた直後の 100 ms は除く
free = np.array([simulate(g_e, g_i, dt, no_spike)[0][settled:] for g_e, g_i in inputs])
v_mean, v_sd = free.mean(axis=1), free.std(axis=1)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharex=True)
axes[0].plot(rates_i, v_mean, "o-", color=BLUE, mec="white", ms=7)
axes[0].axhline(p.v_th, color=GRAY, lw=1, ls="--")
axes[0].text(0, p.v_th - 1.3, "threshold", color=GRAY, fontsize=9)
axes[0].set_ylabel("Mean of V (mV)")
axes[1].plot(rates_i, v_sd, "o-", color=BLUE, mec="white", ms=7)
axes[1].set_ylabel("SD of V (mV)")
axes[1].set_ylim(0, 3)
for ax in axes:
    ax.set_xlabel("Inhibitory presynaptic rate (Hz)")
fig.tight_layout()
plt.show()

# 3.3節の近似式と一致することを確かめる
expected = np.array([theory(rate_e, r, p) for r in rates_i])
assert np.abs(v_mean - expected[:, 0]).max() < 0.3
assert np.abs(v_sd / expected[:, 1] - 1).max() < 0.1

# %% [markdown]
# 抑制を強めると、膜電位の平均は約 15 mV 下がり、しきい値を下回ります。
# 一方、標準偏差は、抑制がないときより大きくなります。
# 3.3節の式のとおり、抑制は平均を打ち消しても、変動は打ち消しません。
#
# そのため、発火の仕組みは次の2つの間で切り替わります。
#
# | 状態 | 膜電位の平均 | 発火のきっかけ | 発火 |
# | --- | --- | --- | --- |
# | 平均駆動（mean-driven） | しきい値より高い | 平均の入力が膜電位をしきい値まで上げる | 規則的 |
# | ゆらぎ駆動（fluctuation-driven） | しきい値より低い | 入力の変動がたまたましきい値を超える | 不規則 |
#
# ### 5.2 発火率が同じでも不規則になるか
#
# 5.1節では、抑制によって発火率も下がりました。
# CVが上がったのは、発火率が下がったためかもしれません。
# そこで、発火率がほぼ同じになる2つの条件を比べます。
#
# - 興奮だけを弱く与える（興奮 2.9 Hz、抑制なし）
# - 興奮を強く与え、抑制で打ち消す（興奮 5 Hz、抑制 2.5 Hz）

# %%
conditions = {"Excitation only": (2.9, 0.0), "Excitation + inhibition": (5.0, 2.5)}

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharex=True, sharey=True)
matched = {}
for ax, (name, (r_e, r_i)) in zip(axes, conditions.items()):
    g_e = poisson_input(r_e, exc, duration, dt, rng)
    g_i = poisson_input(r_i, inh, duration, dt, rng)
    _, spikes = simulate(g_e, g_i, dt, p)
    rate_out = len(spikes) / duration * 1000
    matched[name] = rate_out, cv(spikes)
    ax.hist(np.diff(spikes), bins=np.arange(0, 101, 4), color=BLUE, ec="white")
    ax.set_title(f"{name}: {rate_out:.0f} Hz, CV = {cv(spikes):.2f}")
    ax.set_xlabel("ISI (ms)")
    mean, sd, _ = theory(r_e, r_i, p)
    print(f"{name}: 膜電位の平均 {mean:.1f} mV、標準偏差 {sd:.1f} mV（近似式）")
axes[0].set_ylabel("Count")
fig.tight_layout()
plt.show()

(rate_a, cv_a), (rate_b, cv_b) = matched.values()
assert abs(rate_a / rate_b - 1) < 0.1
assert cv_b > cv_a + 0.15

# %% [markdown]
# 発火率はほぼ同じでも、抑制を加えたほうがISIは広くばらつき、CVも大きくなります。
# 抑制が膜電位の平均をしきい値の近くまで下げるため、発火が入力の変動に左右されやすくなるからです。
# 抑制自身の変動も、ばらつきを増やします。
#
# つまり、**抑制の役割は、発火を減らすことだけではありません。発火のタイミングも不規則にします。**

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **膜電位を下げない抑制**: 抑制の反転電位を、静止膜電位と同じ −65 mV にしてください。
#    静止しているニューロンの膜電位は、抑制だけでは変わりません。それでも、興奮による発火は減るでしょうか。
# 2. **入力の数とシナプス強度**: 興奮と抑制のシナプス強度を半分にし、シナプス前ニューロンの数を2倍にしてください。
#    膜電位の平均と標準偏差、発火率はどう変わるでしょうか。
# 3. **両方を強める**: 興奮 5 Hz、抑制 5 Hz の入力を、どちらも 10 Hz にしてください。
#    割合は同じですが、発火率も同じでしょうか。入力があるときの膜時定数も比べてください。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `inh = replace(inh, e_rev=-65.0)` とし、5.1節を実行し直します。
#    3.3節の $\bar{V}$ の式で、$\bar{g}_i$ が分母にも含まれることに注目してください。
# 2. 3.2節の式に、$w$ を半分、$K$ を2倍にして代入します。平均と標準偏差で変わり方が違います。
#    発火率は、`exc = replace(exc, n=1600, w=0.0015)`、`inh = replace(inh, n=400, w=0.006)` とし、5.1節から実行し直して求めます。
# 3. `theory(5, 5, p)` と `theory(10, 10, p)` を比べます。漏れ電流のコンダクタンスは変わらない点が手がかりです。
#    発火率は、5.2節と同じように `poisson_input` と `simulate` を使い、別のセルで求めます。
#
# 試した後は、パラメータを元に戻してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **興奮と抑制の釣り合いで発火はどう変わるか。**
# 興奮が勝つと速く規則的に発火し、抑制と釣り合うと、低い発火率で不規則に発火します。
#
# - 抑制は、膜電位の平均を下げますが、変動は打ち消しません。
# - 膜電位の平均がしきい値より低いと、変動がしきい値を超えたときだけ発火します（ゆらぎ駆動）。このときCVは1に近づきます。
# - 発火率が同じでも、抑制を加えたほうが発火は不規則になります。
#
# この回では、シナプス前ニューロンの不規則な発火を、ポアソン過程として外から与えました。
# 不規則な発火が回路から自然に生じるかどうかは、301で調べます。
#
# 次の203では、多数の入力を「平均」と「変動の大きさ」の2つの数にまとめ、発火率と発火の不規則さを式で求めます。
#
# ### 参考文献
#
# - Gerstner et al., *Neuronal Dynamics*,
#   [3.1 Synapses](https://neuronaldynamics.epfl.ch/online/Ch3.S1.html)、
#   [8.2 Stochastic spike arrival](https://neuronaldynamics.epfl.ch/online/Ch8.S2.html)、
#   [8.3 Subthreshold vs. Superthreshold regime](https://neuronaldynamics.epfl.ch/online/Ch8.S3.html)
# - Shadlen and Newsome, "The variable discharge of cortical neurons: implications for connectivity,
#   computation, and information coding", *Journal of Neuroscience*, 18(10), 1998
# - Destexhe, Rudolph and Paré, "The high-conductance state of neocortical neurons in vivo",
#   *Nature Reviews Neuroscience*, 4(9), 2003
