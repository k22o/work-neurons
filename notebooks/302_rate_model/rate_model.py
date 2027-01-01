# %% [markdown]
# # 302 発火率モデル
#
# **問い: 集団の活動を簡単な式で表せるか**
#
# 301では、数千個のニューロンのスパイク（spike）を1つずつ計算し、回路から不規則な発火（firing）や振動が生じることを確かめました。
# しかし、変数の数が多く、なぜ振動するのかを式から読み取ることは困難でした。
# このノートブックでは、発火率モデル（firing rate model）を使い、集団の平均の活動だけを変数にします。
#
# 発火率モデルは、**スパイクを1つずつ計算せず、集団の発火率（firing rate）の変化を式で表すモデル**です。
# 集団の活動は、受ける入力で決まる値に向かって、少し遅れて変わるとします。
#
# 式がスパイクの計算とどこまで合うかを確かめてから、振動が生じる条件を調べます。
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
# **集団の活動**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 発火率 | firing rate | $r$ | 1秒あたりの発火の回数。この回では、集団の中での平均を指す |
# | 発火率モデル | firing rate model | | スパイクを1つずつ計算せず、集団の発火率の変化を式で表すモデル |
# | 興奮性集団 | excitatory population | $E$ | 送り先の活動を強めるニューロンの集まり。$E$ は活動の強さで、0から1の値をとる |
# | 抑制性集団 | inhibitory population | $I$ | 送り先の活動を弱めるニューロンの集まり。$I$ は活動の強さで、0から1の値をとる |
# | 応答関数 | response function | $F$、$S$ | 一定の入力と、落ち着いた後の活動との関係 |
# | 時定数 | time constant | $\tau$ | 活動が、入力で決まる値に近づく速さの目安 |
# | 結合の強さ | coupling strength | $w_{ab}$ | 集団 $b$ から集団 $a$ への影響の大きさ |
# | 外部入力 | external input | $P$、$Q$ | 2つの集団の外から届く入力 |
# | ノイズ | noise | | ニューロンごとに異なる、不規則な入力の変動 |
# | 振動 | oscillation | | 活動が周期的に増減を繰り返すこと |
# | 周波数 | frequency | | 1秒あたりの振動の回数。単位は Hz |
#
# **図の読み方**
#
# | 用語 | 英語 | 説明 |
# | --- | --- | --- |
# | 相平面 | phase plane | 2つの変数を横軸と縦軸にとった平面。1つの点が、ある瞬間の状態を表す |
# | ヌルクライン | nullcline | 片方の変数の変化が0になる点を結んだ線 |
# | 固定点 | fixed point | 2本のヌルクラインの交点。どちらの変数も変化しない状態 |
# | 安定 | stable | 固定点から少しずれても、元に戻る性質。戻らずに離れる場合は不安定（unstable）と呼ぶ |
# | ホップ分岐 | Hopf bifurcation | 固定点の安定性が変わり、その周りに振動が現れる分岐（bifurcation） |

# %% [markdown]
# ## 2. 考え方
#
# 同じ種類のニューロンが多数あり、似た入力を受けるとします。
# 1つのニューロンがいつ発火するかは予測しにくくても、短い時間に集団の何割が発火するかは、平均するとばらつきが小さくなります。
# そこで、集団の活動を1つの変数で表します。
#
# 興奮性集団と抑制性集団を1つずつ用意すると、変数は2つです。互いの影響は次の3段階で振動を生みます。
#
# 1. 興奮性集団の活動が増える。自分自身への興奮（excitation）で、さらに増える。
# 2. 遅れて抑制性集団の活動が増え、興奮性集団の活動を下げる。
# 3. 興奮性集団からの入力が減るので、抑制性集団の活動も下がる。抑制（inhibition）が弱まり、1に戻る。
#
# この繰り返しが続くには、1の増え方が十分に強く、2の抑制が十分に遅れる必要があると予想できます。
# この予想を、3.3節で式にし、5.3節で確かめます。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 1つの集団の式
#
# 一定の入力 $x$ を受け続けた集団の発火率を、応答関数 $F(x)$ で表します。
# 入力が変わると、発火率は新しい値 $F(x)$ に、時定数 $\tau$ で近づくと仮定します。
#
# $$
# \tau \frac{dr}{dt} = -r + F(x)
# $$
#
# この式には、個々のニューロンの膜電位（membrane potential）も、スパイクの時刻も出てきません。
# 発火の時刻が集団の中で十分にばらけている、という前提があります。この前提が崩れた場合を、5.1節で調べます。
#
# ### 3.2 Wilson-Cowanモデル
#
# WilsonとCowanは1972年に、興奮性集団と抑制性集団の活動を2つの式で表しました。
# ここでは、不応期（refractory period）の影響を表す項を省いた形を使います。
#
# $$
# \tau_E \frac{dE}{dt} = -E + S(w_{EE} E - w_{EI} I + P), \qquad
# \tau_I \frac{dI}{dt} = -I + S(w_{IE} E - w_{II} I + Q)
# $$
#
# $P$ と $Q$ は、それぞれの集団への外部入力です。応答関数には、S字形のシグモイド関数（sigmoid function）を使います。
#
# $$
# S(x) = \frac{1}{1 + e^{-(x - \theta)}}
# $$
#
# 入力が弱いと、ほとんどのニューロンが発火しません。入力が $\theta$ に近づくと活動が急に増え、強くなると上限に近づきます。
# 傾きは $S' = S(1 - S)$ で、活動が 0.5 のときに最も大きく、1/4 になります。
#
# ### 3.3 振動が生じる条件
#
# 103と同じように、固定点 $(E^*, I^*)$ の近くの動きをヤコビ行列（Jacobian matrix）で調べます。
# 固定点での応答関数の傾きを $s_E = E^*(1 - E^*)$、$s_I = I^*(1 - I^*)$ とします。
#
# $$
# J = \begin{pmatrix}
# (w_{EE} s_E - 1) / \tau_E & -w_{EI} s_E / \tau_E \\
# w_{IE} s_I / \tau_I & -(w_{II} s_I + 1) / \tau_I
# \end{pmatrix}
# $$
#
# $\det J > 0$ のとき、固定点が不安定になる条件は $\mathrm{tr} J > 0$ です。
#
# $$
# \frac{w_{EE} s_E - 1}{\tau_E} > \frac{w_{II} s_I + 1}{\tau_I}
# $$
#
# 左辺は興奮性集団が自分の活動を増やす速さ、右辺は抑制性集団の活動が元に戻る速さです。
# 固定点が1つしかなく、それが不安定なら、活動は落ち着く場所がありません。
# 活動は0から1の範囲に収まるので、発散もせず、振動し続けます。
#
# 境目の $\mathrm{tr} J = 0$ がホップ分岐です。そこでの振動の周波数は $\sqrt{\det J} / 2\pi$ です。

# %% [markdown]
# ## 4. 実装
#
# ### 4.1 応答関数をスパイクのモデルで測る
#
# まず、式と比べる相手として、LIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルの集団を用意します。
# ニューロンどうしはつながず、全員に同じ電流と、1つずつ異なるノイズを与えます。
# ノイズは、ほかの多数のニューロンから届く不規則な入力の代わりです。
#
# 単位は、時間が ms、電位が mV、電流が nA です。グラフ内の文字は英語にしています。

# %%
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np

from neurons.lif import LIFParams
from neurons.plotting import BLUE, GRAY, INK, ORANGE, apply_style
from neurons.spikes import spike_times

apply_style()

LIF = LIFParams()
dt = 0.1
rng = np.random.default_rng(0)


def lif_population(current, sigma, n):
    """つながりのないLIFの集団を計算し、各時刻の集団の発火率 [Hz] を返す。

    current は（時刻、条件）の配列。sigma は、発火がない場合の膜電位の標準偏差 [mV]。
    """
    n_steps, n_cond = current.shape
    v = rng.uniform(LIF.v_reset, LIF.v_th, (n_cond, n))
    refractory = np.zeros((n_cond, n))
    rate = np.empty((n_steps, n_cond))
    for k in range(n_steps):
        drive = LIF.e_l - v + LIF.r * current[k][:, None]
        noise = sigma * np.sqrt(2 * dt / LIF.tau) * rng.standard_normal(v.shape)
        v += dt / LIF.tau * drive + noise
        refractory -= dt
        v[refractory > 0] = LIF.v_reset
        fired = v >= LIF.v_th
        v[fired] = LIF.v_reset
        refractory[fired] = LIF.t_ref
        rate[k] = fired.mean(axis=1) / dt * 1000
    return rate


currents = np.linspace(0, 4, 17)
noise_levels = {"Strong noise (5 mV)": 5.0, "Weak noise (1 mV)": 1.0}
measured = {}
fig, ax = plt.subplots(figsize=(5.5, 3.5), layout="constrained")
for (name, sigma), color in zip(noise_levels.items(), [BLUE, ORANGE]):
    rate = lif_population(np.tile(currents, (4000, 1)), sigma, 1000)
    measured[name] = rate[1000:].mean(axis=0)
    ax.plot(currents, measured[name], "o-", color=color, ms=4, label=name)
ax.axvline(LIF.i_th, color=GRAY, lw=1, ls="--")
ax.set_xlabel("Input current (nA)")
ax.set_ylabel("Population rate (Hz)")
ax.legend()
plt.show()

# %% [markdown]
# 縦の破線は、ノイズがない場合に発火が始まる電流（1.5 nA）です。
# ノイズが強いと、これより弱い電流でも一部のニューロンが発火するので、発火率はなめらかに立ち上がります。
#
# 発火率の上限は、不応期の 2 ms で決まる 500 Hz です。この範囲では、まだ上限に達していません。
# 測った曲線は、3.2節のシグモイド関数と同じ形ではありません。弱い入力ではほぼ0で、入力とともに増える点は共通です。
#
# ### 4.2 Wilson-Cowanモデル
#
# このモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     p["外部入力 P"] --> e(["興奮性集団の活動 E"])
#     q["外部入力 Q"] --> i(["抑制性集団の活動 I"])
#     e -->|"+w_EE"| e
#     e --->|"+w_IE"| i
#     i --->|"−w_EI"| e
#     i -->|"−w_II"| i
# ```
#
# 丸い箱は計算する2つの変数、四角い箱は外から与える入力です。
# 矢印のラベルは結合の強さで、＋は相手の活動を強め、−は弱めることを表します。
# 4.1節と違い、ニューロンを1個ずつ計算することはありません。各集団の活動を、1つの変数で表します。
#
# 抑制の遅れを表すため、$\tau_I$ を $\tau_E$ より長くします。
# 結合の強さは、固定点がいつも1つになる組み合わせを選びました。実測に基づく値ではありません。


# %%
@dataclass(frozen=True)
class WilsonCowan:
    """Wilson-Cowanモデルのパラメータ。配列にすると、複数の条件を同時に計算する。"""

    w_ee: float | np.ndarray = 10.0
    w_ei: float = 12.0
    w_ie: float = 12.0
    w_ii: float = 4.0
    tau_e: float = 5.0  # [ms]
    tau_i: float | np.ndarray = 10.0  # [ms]
    theta: float = 4.0

    def response(self, x):
        """応答関数 S(x)。"""
        return 1 / (1 + np.exp(self.theta - x))

    def inverse(self, y):
        """S(x) = y となる入力 x を返す。"""
        return self.theta + np.log(y / (1 - y))

    def simulate(self, p, q=0.0, duration=500, start=(0.0, 0.0)):
        """一定の外部入力のもとで、オイラー法で解く。各時刻の E と I を返す。"""
        shape = np.broadcast_shapes(*map(np.shape, (p, q, self.w_ee, self.tau_i)))
        n_steps = round(duration / dt)
        e, i = np.empty((2, n_steps + 1, *shape))
        e[0], i[0] = start
        for k in range(n_steps):
            to_e = self.response(self.w_ee * e[k] - self.w_ei * i[k] + p)
            to_i = self.response(self.w_ie * e[k] - self.w_ii * i[k] + q)
            e[k + 1] = e[k] + dt / self.tau_e * (to_e - e[k])
            i[k + 1] = i[k] + dt / self.tau_i * (to_i - i[k])
        return e, i

    def fixed_points(self, i):
        """Q = 0 のとき、I が i になる固定点の E と、そのための P を返す。"""
        e = (self.inverse(i) + self.w_ii * i) / self.w_ie
        return e, self.inverse(e) - self.w_ee * e + self.w_ei * i

    def jacobian(self, e, i):
        """固定点 (e, i) でのヤコビ行列のトレースと行列式を返す。"""
        s_e, s_i = e * (1 - e), i * (1 - i)
        j_ee = (self.w_ee * s_e - 1) / self.tau_e
        j_ii = -(self.w_ii * s_i + 1) / self.tau_i
        cross = self.w_ei * s_e * self.w_ie * s_i / (self.tau_e * self.tau_i)
        return j_ee + j_ii, j_ee * j_ii + cross


def frequency(x):
    """後半の波形が平均を下から横切る間隔から、振動の周波数 [Hz] を求める。"""
    late = x[len(x) // 2 :]
    return 1000 / np.diff(spike_times(late - late.mean(), dt)).mean()


# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 発火率の式は、スパイクの計算と合うか
#
# つながりのないLIFの集団で、電流を 1.5 nA から 2.2 nA へ急に上げます。
# 発火率の式には、4.1節で測った応答関数を入れます。時定数は、強いノイズの結果によく合う 0.5 ms とします。

# %%
t = np.arange(3000) * dt - 200
step = np.where(t >= 0, 2.2, 1.5)
bin_steps = 20  # 発火率を 2 ms ごとに平均する


def rate_model(current, rates, tau=0.5):
    """1つの集団の発火率の式を解く。応答関数は、測った値を直線でつないで使う。"""
    target = np.interp(current, currents, rates)
    r = np.empty(len(current))
    r[0] = target[0]
    for k in range(len(current) - 1):
        r[k + 1] = r[k] + dt / tau * (target[k] - r[k])
    return r


fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True, layout="constrained")
error = {}
for ax, (name, sigma) in zip(axes, noise_levels.items()):
    spiking = lif_population(step[:, None], sigma, 5000)[:, 0]
    model = rate_model(step, measured[name])
    t_bin, spiking, model = (
        x.reshape(-1, bin_steps).mean(axis=1) for x in (t, spiking, model)
    )
    ax.plot(t_bin, spiking, color="#84b9f3", label="LIF population")
    ax.plot(t_bin, model, color=INK, lw=1.5, label="Rate model")
    ax.set_xlim(-30, 100)
    ax.set_title(name)
    ax.set_xlabel("Time from step (ms)")
    after = (t_bin > 0) & (t_bin < 50)
    error[name] = np.sqrt(np.mean((spiking - model)[after] ** 2))
    print(f"{name}: 電流を上げた後 50 ms のずれ {error[name]:.1f} Hz")
axes[0].set_ylabel("Population rate (Hz)")
axes[0].legend()
plt.show()

assert error["Strong noise (5 mV)"] < 8
assert error["Weak noise (1 mV)"] > 20

# %% [markdown]
# - **ノイズが強い場合**: 式とスパイクの計算はよく合います。発火の時刻がばらけているので、集団の発火率は新しい値にすぐ落ち着きます。
#   ただし、直後にわずかに高くなる動きは、式では表せません。
# - **ノイズが弱い場合**: 落ち着いた後の発火率は合いますが、途中が合いません。電流を上げた直後に多くのニューロンが一斉に発火し、
#   次の発火の時刻もそろうため、発火率が大きく上下します。発火率の式には、この動きがありません。
#
# つまり、発火率の式が使えるのは、**発火の時刻が集団の中でばらけている場合**です。
# 301の非同期状態（asynchronous state）は、この前提に近い状態です。各ニューロンの発火が不規則でも、集団が同期していれば前提は崩れます。
#
# よく合った時定数の 0.5 ms は、膜時定数（membrane time constant）の 10 ms よりずっと短い値です。
# しきい値（threshold）の近くにいるニューロンが常にあり、電流が増えるとすぐに発火するためです。
# つながりのある回路では、シナプス（synapse）を通る電流の変化のほうが遅くなります。
# そのため、これ以降の $\tau_E$ と $\tau_I$ は、主にシナプスの遅さを表すと考えます。
#
# ### 5.2 入力の強さで、振動が始まり、止まる
#
# ここからはWilson-Cowanモデルを使い、興奮性集団への入力 $P$ を変えます。

# %%
wc = WilsonCowan()
levels = [1, 5, 9]
line = np.linspace(0.001, 0.999, 500)

fig, axes = plt.subplots(
    2, 3, figsize=(10, 5.4), height_ratios=[1.7, 1], sharey="row", layout="constrained"
)
for (top, bottom), p in zip(axes.T, levels):
    e, i = wc.simulate(p)
    top.plot(
        line,
        (wc.w_ee * line + p - wc.inverse(line)) / wc.w_ei,
        color=ORANGE,
        label="dE/dt = 0",
    )
    top.plot(
        (wc.inverse(line) + wc.w_ii * line) / wc.w_ie,
        line,
        color=GRAY,
        label="dI/dt = 0",
    )
    top.plot(e, i, color=BLUE, lw=1.3)
    top.set_xlim(0, 1)
    top.set_ylim(0, 1)
    top.set_title(f"P = {p}")
    top.set_xlabel("E")
    time = np.arange(len(e)) * dt
    bottom.plot(time, e, color=BLUE, lw=1.5, label="E")
    bottom.plot(time, i, color=ORANGE, lw=1.5, label="I")
    bottom.set_xlim(0, 200)
    bottom.set_xlabel("Time (ms)")
axes[0, 0].set_ylabel("I")
axes[0, 0].legend(fontsize=9)
axes[1, 0].set_ylabel("Activity")
axes[1, 0].legend(fontsize=9)
plt.show()

e, i = wc.simulate(5)
print(f"P = 5 での周波数: {frequency(e):.1f} Hz")

# %% [markdown]
# 上の段の青い線は、活動がない状態から始めたときの、状態の動きです。
#
# - **$P = 1$**: 活動は低い値に落ち着きます。固定点は、オレンジのヌルクラインの左の下り坂にあり、安定です。
# - **$P = 5$**: 固定点は中央の上り坂にあり、不安定です。状態は固定点の周りを回り続けます。$I$ は $E$ に少し遅れて増減します。
# - **$P = 9$**: 固定点は右の下り坂に移り、活動は高い値に落ち着きます。
#
# 入力を細かく変え、活動の振れ幅を、3.3節の式で求めた分岐と比べます。

# %%
sweep = np.arange(0, 10.01, 0.1)
e, _ = wc.simulate(sweep, duration=2000)
late = e[len(e) // 2 :]

i_fixed = np.linspace(0.02, 0.982, 20000)
e_fixed, p_fixed = wc.fixed_points(i_fixed)
trace, det = wc.jacobian(e_fixed, i_fixed)
assert (np.diff(p_fixed) > 0).all()  # どの P でも固定点は1つだけ
assert (det > 0).all()
hopf = np.flatnonzero(np.diff(np.sign(trace)))

fig, ax = plt.subplots(figsize=(6.5, 3.6), layout="constrained")
ax.plot(sweep, late.max(axis=0), ".", color=BLUE, label="Max and min of E")
ax.plot(sweep, late.min(axis=0), ".", color=BLUE)
ax.plot(p_fixed, np.where(trace < 0, e_fixed, np.nan), color=INK, label="Stable")
ax.plot(
    p_fixed, np.where(trace < 0, np.nan, e_fixed), color=INK, ls=":", label="Unstable"
)
for k in hopf:
    ax.axvline(p_fixed[k], color=GRAY, lw=1, ls="--")
ax.set_xlim(0, 10)
ax.set_xlabel("Input to E, P")
ax.set_ylabel("E")
ax.legend(fontsize=9, loc="lower right")
plt.show()

oscillating = sweep[np.ptp(late, axis=0) > 0.05]
for k in hopf:
    print(
        f"分岐: P = {p_fixed[k]:.2f}、周波数 {1000 * np.sqrt(det[k]) / (2 * np.pi):.1f} Hz"
    )
print(f"振動が続いた範囲: P = {oscillating[0]:.1f} から {oscillating[-1]:.1f}")
assert len(hopf) == 2
assert np.abs(oscillating[[0, -1]] - p_fixed[hopf]).max() < 0.15

# %% [markdown]
# 黒い線は固定点、縦の破線は3.3節の式で求めたホップ分岐です。振動が続く範囲は、式の予想と合います。
#
# 振動は、入力が中くらいのときにだけ生じます。
# 固定点の活動が0や1に近いと、応答関数の傾きが小さく、興奮性集団が自分の活動を増やす働きが弱いためです。
#
# 周波数は約30〜37 Hzで、脳で見られるガンマ振動（gamma oscillation、およそ30〜90 Hz）の範囲に入ります。
# ただし、この値は選んだ時定数で決まるので、脳の振動を再現できた証拠にはなりません。
#
# ### 5.3 自分への興奮の強さと、抑制の遅さ
#
# 2節の予想を確かめるため、$w_{EE}$ と $\tau_I$ を変えます。
# 固定点が動くと傾きも変わってしまうので、$P$ を調整し、固定点をいつも $E^* = I^* = 0.5$ に保ちます。
# このとき $s_E = s_I = 1/4$ なので、3.3節の条件は次のようになります。
#
# $$
# w_{EE} > 4 + \frac{\tau_E}{\tau_I} (4 + w_{II})
# $$

# %%
w_values = np.arange(3, 14.1, 0.5)
tau_values = np.arange(2, 20.1, 1.0)
w_grid, tau_grid = np.meshgrid(w_values, tau_values)
grid = WilsonCowan(w_ee=w_grid, tau_i=tau_grid)
p_grid = grid.theta - 0.5 * w_grid + 0.5 * grid.w_ei
e, _ = grid.simulate(p_grid, duration=1500, start=(0.55, 0.5))
amplitude = np.ptp(e[len(e) // 2 :], axis=0)


def critical_w(tau_i):
    """振動が始まる w_ee を、式から求める。"""
    return 4 + wc.tau_e / tau_i * (4 + wc.w_ii)


fig, ax = plt.subplots(figsize=(6.5, 4), layout="constrained")
image = ax.pcolormesh(tau_values, w_values, amplitude.T, cmap="Blues", vmin=0, vmax=1)
fig.colorbar(image, label="Swing of E")
tau_line = np.linspace(2, 20, 200)
ax.plot(tau_line, critical_w(tau_line), color=ORANGE, label="Theory")
ax.plot(wc.tau_i, wc.w_ee, "o", color=ORANGE, mec="white", ms=9)
ax.set_ylim(w_values[0], w_values[-1])
ax.set_xlabel("τ_I (ms)")
ax.set_ylabel("w_EE")
ax.legend(loc="lower right")
plt.show()

margin = w_grid - critical_w(tau_grid)
print(f"式より下での最大の振れ幅: {amplitude[margin < -0.5].max():.3f}")
print(f"式より上での最小の振れ幅: {amplitude[margin > 0.5].min():.3f}")
assert amplitude[margin < -0.5].max() < 0.05
assert amplitude[margin > 0.5].min() > 0.2

# %% [markdown]
# 青の濃さは、シミュレーションで測った $E$ の振れ幅（最大と最小の差）です。濃いところでは振動が続き、白いところでは活動が一定の値に落ち着きます。
# オレンジの線は、上の条件の両辺が等しくなる $w_{EE}$ で、シミュレーションを使わずに式から求めた境目です。丸は5.2節で使った値です。
#
# シミュレーションで振動が生じた範囲は、式のとおり線より上にあります。2節の予想どおり、このモデルでは2つの条件が必要だと分かります。
#
# - **自分への興奮が強い**: $w_{EE}$ が4以下では、$\tau_I$ をどれだけ長くしても振動しません。
# - **抑制が遅い**: $\tau_I$ が短いほど、振動には強い $w_{EE}$ が必要です。抑制がすぐに追いつくと、活動の増加が早いうちに抑えられます。
#
# 301の速い振動も、抑制が遅れて届くことから生まれました。
# ただし、301で遅れを作ったのは伝達遅延（transmission delay）で、このモデルでは時定数です。
# また、301の振動は、この2つの式のような興奮性集団の自分への強い興奮がなくても、抑制性集団の遅れだけで生じえます。
# 振動の仕組みは1つではありません。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **入力の変わる速さ**: 5.1節の弱いノイズの条件で、電流を急に上げる代わりに、200 msかけて 1.5 nA から 2.2 nA へ上げてください。
#    発火率の式は、スパイクの計算と合うようになるでしょうか。
# 2. **時定数と周波数**: $P = 5$ で、$\tau_E$ と $\tau_I$ を両方とも2倍にしてください。周波数はどうなるでしょうか。計算する前に、式から予想してください。
# 3. **抑制性集団への入力**: $\tau_I$ を 2 ms にして振動を止め、$P = 5$ のまま $Q$ を 0 から 1 に上げてください。
#    抑制性集団への入力を増やしたのに、$I$ はどう変わるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `step` を `np.interp(t, [-100, 100], [1.5, 2.2])` に置き換え、図の横軸の範囲を広げます。検算（`assert`）はエラーになります。
#    電流が少しずつ変わるとき、多くのニューロンが一斉に発火するきっかけがあるかを考えてください。
# 2. `WilsonCowan(tau_e=10, tau_i=20).simulate(5, duration=1000)` で計算し、`frequency` で調べます。
#    2つの式の両辺で、時間の単位を変えることと同じになるかを考えてください。
# 3. `WilsonCowan(tau_i=2).simulate(5, q=1)` で計算し、最後の $E$ と $I$ を `q=0` の場合と比べます。
#    $E$ が下がると、抑制性集団が受ける興奮はどうなるでしょうか。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **集団の活動を簡単な式で表せるか。**
# 発火の時刻が集団の中でばらけていれば、表せます。
#
# - 発火率の式は、ノイズが強い集団の発火率をよく再現します。多くのニューロンが一斉に発火する場合の、速い上下は再現できません。
# - 変数が2つまで減るので、振動が生じる条件を式で求められます。
# - Wilson-Cowanモデルの振動には、興奮性集団の自分への強い興奮と、遅れて働く抑制が必要です。入力が弱すぎても強すぎても、振動は止まります。
#
# 発火率モデルでは、個々のスパイクの時刻は分かりません。
# スパイクの時刻が結果を左右する現象には、101や301のようなモデルを使います。
# スパイクの時刻の差で結合の強さが変わるSTDP（Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性）は、その例です。401で扱います。
#
# 次の303では、この回のモデルを空間に広げ、位置ごとの活動を計算します。
#
# ### 参考文献
#
# - Wilson and Cowan, "Excitatory and inhibitory interactions in localized populations of model neurons",
#   *Biophysical Journal*, 12(1), 1972
# - Tsodyks, Skaggs, Sejnowski and McNaughton, "Paradoxical effects of external modulation of inhibitory interneurons",
#   *Journal of Neuroscience*, 17(11), 1997（演習3の現象）
# - Buzsáki and Wang, "Mechanisms of gamma oscillations", *Annual Review of Neuroscience*, 35, 2012
