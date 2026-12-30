# %% [markdown]
# # 01 膜電位とLIFモデル
#
# **問い: ニューロンはなぜ入力を「積分」すると言えるのか**
#
# このノートブックでは、まず主要な用語を説明し、スパイキングニューロン（spiking neuron）の代表的なモデルを見渡します。
# 次に、その中で最も基本的なLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルを導出し、実装します。
#
# 1. 主要な用語
# 2. スパイキングニューロンのモデル
# 3. 直感的な説明
# 4. 数式の導出
# 5. 実装
# 6. 理論値との比較
# 7. パラメータを変える実験
# 8. 演習問題、まとめ、参考文献

# %% [markdown]
# ## 1. 主要な用語
#
# このノートブックで繰り返し使う用語です。最初にすべて覚える必要はないので、必要になったら戻って確認してください。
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
# | リセット電位 | reset potential | $V_{reset}$ | モデルで、発火の直後に戻す膜電位 |
# | 不応期 | refractory period | $t_{ref}$ | 発火の直後に、次の発火が起こらない期間 |
#
# **細胞膜の性質**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | イオンチャネル | ion channel | | 細胞膜にある、イオンの通り道 |
# | 漏れ電流 | leak current | | 静止膜電位からずれたときに、膜を通って流れる電流 |
# | 膜容量 | membrane capacitance | $C$ | 膜に電荷をためる能力 |
# | 膜抵抗 | membrane resistance | $R$ | 膜の電流の通しにくさ |
# | 膜時定数 | membrane time constant | $\tau$ | 膜電位が変化する速さの目安。$\tau = RC$ |
#
# **入力と出力**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 入力電流 | input current | $I$ | ニューロンに流れ込む電流 |
# | 発火率 | firing rate | $f$ | 1秒あたりの発火の回数。単位は Hz |
# | f-I曲線 | frequency-current curve | | 入力電流と発火率の関係を表す曲線 |

# %% [markdown]
# ## 2. スパイキングニューロンのモデル
#
# スパイクを発する時刻まで表すモデルを、スパイキングニューロンモデルと呼びます。
# 代表的なモデルは次のとおりです。変数の数は、微分方程式で時間変化を追う量の数です。
#
# | モデル | 変数の数 | スパイクの作り方 | 特徴 | 扱う回 |
# | --- | --- | --- | --- | --- |
# | Hodgkin-Huxley | 4 | 方程式から生じる | イオンチャネルの働きを表す。計算量が多い | 02 |
# | FitzHugh-Nagumo | 2 | 方程式から生じる | 発火の仕組みを平面上の図で分析できる。変数は実際の電位や電流と直接は対応しない | 03 |
# | Izhikevich | 2 | リセット（reset）の規則 | 少ない計算量で多様な発火パターンを再現できる。パラメータと生理学的な量の対応は弱い | 04 |
# | AdEx（Adaptive Exponential Integrate-and-Fire、適応指数積分発火） | 2 | リセットの規則 | スパイクの立ち上がりと、発火が続くと反応が弱まる性質である順応（adaptation）を表す | なし |
# | LIF | 1 | しきい値とリセットの規則 | 最も単純で、発火率を数式で求められる。スパイクの波形や順応は表せない | 01 |
#
# モデルは、大きく2種類に分かれます。
#
# - **方程式からスパイクが生じるモデル**: Hodgkin-HuxleyとFitzHugh-Nagumoです。スパイクの波形も計算します。
# - **規則でスパイクを区切るモデル**: Izhikevich、AdEx、LIFです。
#   膜電位が決めた値に達したら発火とみなし、リセットします。計算が軽く、多数のニューロンをつなぐ計算に向きます。
#
# 細かいモデルほど優れているわけではなく、**何を知りたいかで選びます**。
# スパイクが生まれる仕組みを調べるなら、Hodgkin-Huxleyモデルが必要です。
# 一方、今回の問いは「入力の積分」です。膜の性質だけを残したLIFモデルなら、その仕組みを最も見通しよく調べられます。

# %% [markdown]
# ## 3. 直感的な説明
#
# LIFモデルでは、ニューロンを「底に穴の開いたバケツ」のように考えます。
#
# | バケツ | ニューロン |
# | --- | --- |
# | 注がれる水 | 入力電流 $I$ |
# | 水位 | 膜電位 $V$ |
# | バケツの底面積 | 膜容量 $C$ |
# | 底の穴からの水漏れ | 漏れ電流 |
# | 縁まで達したら空にする | しきい値に達したら発火し、リセットする |
#
# 水を注ぐと水位が上がるように、入力電流は膜に電荷としてたまります。これが「積分」です。
# ただし穴が開いているので、昔に注いだ水ほど残っていません。

# %% [markdown]
# ## 4. 数式の導出
#
# ### 4.1 膜の式
#
# 細胞膜を、膜容量 $C$ のコンデンサと、膜抵抗 $R$ の並列回路とみなします。
# 入力電流 $I(t)$ は、膜を充電する電流と、膜から漏れる電流に分かれます。
#
# $$
# I(t) = C \frac{dV}{dt} + \frac{V - E_L}{R}
# $$
#
# $E_L$ は静止膜電位です。両辺に $R$ を掛け、膜時定数 $\tau = RC$ を使って整理します。
#
# $$
# \tau \frac{dV}{dt} = -(V - E_L) + R I(t)
# $$
#
# 右辺の第1項は膜電位を静止膜電位へ戻す「漏れ」、第2項は入力です。
#
# ### 4.2 「積分」の正体
#
# $V(0) = E_L$ として、この式を解きます。
#
# $$
# V(t) = E_L + \frac{1}{C} \int_0^t e^{-(t-s)/\tau} I(s)\, ds
# $$
#
# 膜電位は、**過去の入力を重み $e^{-(t-s)/\tau}$ で足し合わせたもの**です。
# これが問いへの答えの核になります。重みは入力からの経過時間とともに減り、$\tau$ だけ経つと約37%になります。
#
# - $\tau$ よりずっと短い時間では、重みはほぼ1です。入力はほぼそのまま積分されます。
# - $\tau$ よりずっと昔の入力は、ほとんど忘れられます。
#
# ### 4.3 発火の規則
#
# 膜の式だけではスパイクは生まれません。そこで、次の規則を加えます。
#
# 1. $V$ がしきい値 $V_{th}$ に達したら、その時刻を発火時刻として記録する。
# 2. $V$ をリセット電位 $V_{reset}$ に戻す。
# 3. 不応期 $t_{ref}$ の間は、$V$ を $V_{reset}$ に固定する。
#
# ### 4.4 発火率の理論値
#
# 一定の電流 $I$ を流し続けると、膜電位は $V_\infty = E_L + RI$ に近づきます。
# 発火するのは $V_\infty > V_{th}$ のときだけなので、発火に必要な最小の電流は次のとおりです。
#
# $$
# I_{th} = \frac{V_{th} - E_L}{R}
# $$
#
# $I > I_{th}$ のとき、$V_{reset}$ から $V_{th}$ まで上がる時間に不応期を足すと、発火の間隔が決まります。
# 発火率 $f$ はその逆数です。
#
# $$
# f(I) = \left[ t_{ref} + \tau \ln \frac{E_L + RI - V_{reset}}{E_L + RI - V_{th}} \right]^{-1}
# $$
#
# これがf-I曲線の理論式です。

# %% [markdown]
# ## 5. 実装
#
# 単位は ms、mV、nA、MΩ、nF にそろえます。
# MΩ × nA = mV、MΩ × nF = ms となるため、換算係数は不要です。
#
# グラフ内の文字は、どの環境でも表示できるように英語にしています。

# %%
from dataclasses import dataclass, replace

import matplotlib.pyplot as plt
import numpy as np

BLUE, ORANGE, GRAY, INK = "#257de0", "#f47230", "#666666", "#191919"

plt.rcParams.update(
    {
        "figure.dpi": 110,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#c2c2c2",
        "axes.labelcolor": GRAY,
        "axes.titlecolor": INK,
        "axes.titlesize": 11,
        "axes.titlelocation": "left",
        "xtick.color": GRAY,
        "ytick.color": GRAY,
        "text.color": INK,
        "lines.linewidth": 2,
        "legend.frameon": False,
    }
)


# %%
@dataclass(frozen=True)
class LIFParams:
    """LIFモデルのパラメータ。"""

    e_l: float = -65.0  # 静止膜電位 [mV]
    v_th: float = -50.0  # しきい値 [mV]
    v_reset: float = -65.0  # リセット電位 [mV]
    r: float = 10.0  # 膜抵抗 [MΩ]
    c: float = 1.0  # 膜容量 [nF]
    t_ref: float = 2.0  # 不応期 [ms]

    @property
    def tau(self) -> float:
        """膜時定数 [ms]。"""
        return self.r * self.c

    @property
    def i_th(self) -> float:
        """発火に必要な最小の定常電流 [nA]。"""
        return (self.v_th - self.e_l) / self.r


p = LIFParams()
print(f"tau = {p.tau:.1f} ms, I_th = {p.i_th:.2f} nA")

# %% [markdown]
# 微分方程式は**オイラー法**（Euler method）で解きます。
# 短い時間 $\Delta t$ の間は傾きが一定とみなし、膜電位を少しずつ更新します。
#
# $$
# V(t + \Delta t) \approx V(t) + \frac{\Delta t}{\tau} \left[ -(V(t) - E_L) + R I(t) \right]
# $$


# %%
def simulate_lif(current, dt, params):
    """LIFモデルをオイラー法で解く。

    current[k] は時刻 k*dt から (k+1)*dt までの入力電流 [nA]。
    膜電位 [mV]（長さ len(current) + 1）と、発火時刻 [ms] の配列を返す。
    """
    n_ref = round(params.t_ref / dt)
    v = np.empty(len(current) + 1)
    v[0] = params.e_l
    spikes = []
    refractory = 0  # 不応期の残りステップ数

    for k, i_k in enumerate(current):
        if refractory > 0:
            v[k + 1] = params.v_reset
            refractory -= 1
            continue

        dv = (-(v[k] - params.e_l) + params.r * i_k) / params.tau
        v[k + 1] = v[k] + dt * dv

        if v[k + 1] >= params.v_th:
            spikes.append((k + 1) * dt)
            v[k + 1] = params.v_reset
            refractory = n_ref

    return v, np.array(spikes)


# %% [markdown]
# $I_{th}$ = 1.5 nA の前後の電流を、時刻 10 ms から流してみます。

# %%
dt = 0.05
t = np.arange(round(100 / dt) + 1) * dt

fig, axes = plt.subplots(2, 1, figsize=(7, 4.6), sharex=True, sharey=True)
for ax, amp in zip(axes, [1.4, 2.0]):
    current = np.where(t[:-1] >= 10, amp, 0.0)
    v, spikes = simulate_lif(current, dt, p)
    ax.plot(t, v, color=BLUE)
    ax.vlines(spikes, p.v_th, -30, color=BLUE)
    ax.axhline(p.v_th, color=GRAY, lw=1, ls="--")
    ax.text(0, p.v_th + 1, "threshold", color=GRAY, fontsize=9)
    ax.set_title(f"I = {amp} nA: spikes = {len(spikes)}")
    ax.set_ylabel("V (mV)")
axes[-1].set_xlabel("Time (ms)")
fig.tight_layout()
plt.show()

# %% [markdown]
# 1.4 nA では、膜電位がしきい値の手前で頭打ちになります。流れ込む電流と漏れる電流が釣り合うためです。
# 2.0 nA では、しきい値への到達とリセットを規則的に繰り返します。
#
# しきい値から上に伸びる縦線は、発火時刻の目印として描き足したものです。
# LIFモデルは、スパイクの波形そのものを計算しません。

# %% [markdown]
# ## 6. 理論値との比較
#
# ### 6.1 オイラー法の誤差
#
# しきい値に達しない一定電流では、膜電位の厳密解は次の式になります。
#
# $$
# V(t) = E_L + RI \left(1 - e^{-t/\tau}\right)
# $$
#
# $\Delta t$ を変えて、この式との最大誤差を調べます。

# %%
dts = np.array([0.0125, 0.025, 0.05, 0.1, 0.2, 0.4, 0.8])
amp = 1.0
errors = []
for h in dts:
    n = round(40 / h)
    v, _ = simulate_lif(np.full(n, amp), h, p)
    exact = p.e_l + p.r * amp * (1 - np.exp(-np.arange(n + 1) * h / p.tau))
    errors.append(np.abs(v - exact).max())
errors = np.array(errors)

slope = np.polyfit(np.log(dts), np.log(errors), 1)[0]

fig, ax = plt.subplots(figsize=(5, 3.4))
ax.loglog(dts, errors, "o-", color=BLUE)
ax.set_xticks(dts, [f"{h:g}" for h in dts], fontsize=8)
ax.set_xticks([], minor=True)
ax.set_xlabel("Time step (ms)")
ax.set_ylabel("Max error (mV)")
ax.set_title(f"Euler error (log-log slope = {slope:.2f})")
fig.tight_layout()
plt.show()

assert abs(slope - 1) < 0.05
print(f"dt = 0.05 ms の最大誤差: {errors[dts == 0.05][0]:.3f} mV")

# %% [markdown]
# 両対数グラフの傾きがほぼ1なので、誤差は $\Delta t$ に比例します。オイラー法が1次精度の解法だからです。
# $\Delta t$ = 0.05 ms なら、誤差はしきい値までの 15 mV に比べて十分に小さくなります。
#
# ### 6.2 膜電位は「漏れのある積分」か
#
# 時間とともに変わる入力を与え、シミュレーションの結果を4.2節の積分の式と比べます。
# 漏れのない積分 $E_L + \frac{1}{C}\int_0^t I(s)\,ds$ も並べます。

# %%
t = np.arange(round(80 / dt) + 1) * dt
t_in = t[:-1]
current = np.zeros(len(t_in))
current[(t_in >= 5) & (t_in < 10)] = 1.2
current[(t_in >= 30) & (t_in < 35)] = 1.2

v_sim, spikes = simulate_lif(current, dt, p)
assert len(spikes) == 0  # しきい値に達しない範囲で比べる

# 積分の式を、各時刻までの入力の重みつき和として計算する
kernel = np.exp(-t[1:] / p.tau)
v_leaky = p.e_l + np.convolve(current, kernel)[: len(current)] * dt / p.c
v_perfect = p.e_l + np.cumsum(current) * dt / p.c

fig, axes = plt.subplots(2, 1, figsize=(7, 4.6), sharex=True, height_ratios=[1, 3])
axes[0].plot(t_in, current, color=INK)
axes[0].set_ylabel("I (nA)")
axes[1].plot(t[1:], v_perfect, color=ORANGE, label="Integral without leak")
axes[1].plot(t, v_sim, color=BLUE, label="Simulation")
axes[1].plot(t[1:], v_leaky, color=INK, ls=":", label="Leaky integral")
axes[1].set_xlabel("Time (ms)")
axes[1].set_ylabel("V (mV)")
axes[1].legend(loc="upper left", fontsize=9)
fig.tight_layout()
plt.show()

max_diff = np.abs(v_sim[1:] - v_leaky).max()
assert max_diff < 0.05
print(f"シミュレーションと漏れのある積分の最大差: {max_diff:.3f} mV")

# %% [markdown]
# シミュレーションは、漏れのある積分の式と重なります。
# 漏れのない積分との差は、入力が始まった直後には小さく、時間が経つほど広がります。
# 漏れのない積分は入力をいつまでも覚えていますが、LIFニューロンは入力が止まると忘れていきます。
#
# ### 6.3 f-I曲線
#
# 一定電流を流したときの発火率を、4.4節の理論式と比べます。
# 発火率は、最初と最後の発火の間隔から求めます。


# %%
def theoretical_rate(current, params):
    """一定電流に対するLIFモデルの発火率 [Hz]。"""
    current = np.asarray(current, dtype=float)
    rate = np.zeros_like(current)
    above = current > params.i_th
    v_inf = params.e_l + params.r * current[above]
    rise = params.tau * np.log((v_inf - params.v_reset) / (v_inf - params.v_th))
    rate[above] = 1000 / (params.t_ref + rise)
    return rate


def measured_rate(amp, params, dt=0.02, duration=500):
    """一定電流でシミュレーションしたときの発火率 [Hz]。"""
    _, spikes = simulate_lif(np.full(round(duration / dt), amp), dt, params)
    if len(spikes) < 2:
        return 0.0
    return 1000 * (len(spikes) - 1) / (spikes[-1] - spikes[0])


amps = np.arange(1.0, 6.01, 0.5)
measured = np.array([measured_rate(a, p) for a in amps])
expected = theoretical_rate(amps, p)
fine = np.linspace(0.5, 6, 1000)

fig, ax = plt.subplots(figsize=(6, 3.8))
ax.plot(fine, theoretical_rate(fine, p), color=BLUE, label="Theory")
ax.plot(amps, measured, "o", color=ORANGE, ms=7, mec="white", label="Simulation")
ax.axvline(p.i_th, color=GRAY, lw=1, ls="--")
ax.text(p.i_th - 0.08, 150, "$I_{th}$", color=GRAY, ha="right")
ax.set_xlabel("Input current (nA)")
ax.set_ylabel("Firing rate (Hz)")
ax.set_title("f-I curve")
ax.legend()
fig.tight_layout()
plt.show()

firing = expected > 0
assert (measured[~firing] == 0).all()
rel_error = np.abs(measured[firing] / expected[firing] - 1).max()
assert rel_error < 0.02
print(f"発火率の最大相対誤差: {rel_error:.2%}")

# %% [markdown]
# シミュレーションは理論値とよく一致します。
# 発火率は $I_{th}$ を超えたところで0から急に立ち上がり、電流が増えると伸びが緩やかになります。
# 発火の間隔は不応期より短くならないため、発火率の上限は $1/t_{ref}$ = 500 Hz です。

# %% [markdown]
# ## 7. パラメータを変える実験
#
# ### 7.1 2つの入力はいつ足し合わされるか
#
# 1つだけではしきい値に届かない短いパルスを、間隔を変えて2回与えます。
# 間隔は、2つのパルスの開始時刻の差とします。


# %%
def two_pulses(interval, dt, amp=10.0, width=1.0, start=5.0, duration=50.0):
    """開始時刻が interval [ms] だけ離れた、2つのパルス電流を作る。"""
    n = round(duration / dt)
    n_width = round(width / dt)
    current = np.zeros(n)
    for onset in (start, start + interval):
        k = round(onset / dt)
        current[k : k + n_width] = amp
    return current


t = np.arange(round(50 / dt) + 1) * dt
fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharex=True, sharey=True)
for ax, interval in zip(axes, [3, 15]):
    v, spikes = simulate_lif(two_pulses(interval, dt), dt, p)
    ax.plot(t, v, color=BLUE)
    ax.vlines(spikes, p.v_th, -40, color=BLUE)
    ax.axhline(p.v_th, color=GRAY, lw=1, ls="--")
    ax.text(50, p.v_th + 0.7, "threshold", color=GRAY, fontsize=9, ha="right")
    ax.set_title(f"Interval {interval} ms: spikes = {len(spikes)}")
    ax.set_xlabel("Time (ms)")
axes[0].set_ylabel("V (mV)")
fig.tight_layout()
plt.show()

# %% [markdown]
# 間隔が 3 ms なら、1つ目の効果が残っているうちに2つ目が届き、発火します。
# 15 ms 空くと1つ目の効果は8割ほど漏れてしまい、2つを足してもしきい値に届きません。
# 入力の合計は同じでも、**タイミングが近いかどうかで結果が変わります**。
#
# ### 7.2 膜時定数と「積分の窓」
#
# 膜容量 $C$ を固定し、膜抵抗 $R$ を変えて $\tau$ を変えます。$R$ が大きいほど、膜から電流が漏れにくくなります。
# しきい値を無限大にして発火を止め、2つのパルスによる膜電位の最大値を比べます。

# %%
intervals = np.arange(1, 31)
# 時定数の小さい順に、同じ色相の薄い色から濃い色を割り当てる
tau_colors = {5: "#84b9f3", 10: "#257de0", 20: "#0f4a96"}

fig, ax = plt.subplots(figsize=(6.5, 3.8))
for tau, color in tau_colors.items():
    q = replace(p, r=tau / p.c, v_th=np.inf)
    peaks = [simulate_lif(two_pulses(d, dt), dt, q)[0].max() - q.e_l for d in intervals]
    ax.plot(intervals, peaks, color=color, label=rf"$\tau$ = {tau} ms")
ax.axhline(p.v_th - p.e_l, color=GRAY, lw=1, ls="--")
ax.text(30, p.v_th - p.e_l + 0.2, "threshold", color=GRAY, fontsize=9, ha="right")
ax.set_xlabel("Interval between pulses (ms)")
ax.set_ylabel("Peak depolarization (mV)")
ax.legend()
fig.tight_layout()
plt.show()

# %% [markdown]
# 曲線がしきい値の点線より上にある間隔なら、2つの入力で発火できます。
# $\tau$ が大きいほど、離れた入力も足し合わせられます。
#
# - $\tau$ が大きいニューロンは、長い時間の入力をまとめる**積分器**（integrator）に近づきます。
# - $\tau$ が小さいニューロンは、ほぼ同時に届いた入力だけに反応する**同時検出器**（coincidence detector）に近づきます。

# %% [markdown]
# ## 8. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **不応期の影響**: `t_ref` を 0、2、5 ms に変えて、f-I曲線を重ねて描いてください。
#    違いが大きいのは、電流が小さいときと大きいときのどちらでしょうか。
# 2. **発火できる最大の間隔**: 7.1節のパルスで発火できる最大の間隔を、数式から求めてください。
#    シミュレーションの結果とも比べてください。
# 3. **ノイズ**: 平均 1.4 nA の電流に、平均0の正規乱数を加えてください。
#    平均が $I_{th}$ より小さくても発火するでしょうか。また、発火の間隔は規則的でしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `theoretical_rate(fine, replace(p, t_ref=5.0))` のように、一部のパラメータだけを変えられます。
# 2. パルス1つによる膜電位の上昇を $A$ とします。間隔 $\Delta$ の後に残る量は $A e^{-\Delta/\tau}$ です。
#    2つの合計が $V_{th} - E_L$ に等しくなる $\Delta$ を求めます。
# 3. `rng = np.random.default_rng(0)` で乱数生成器を作り、`rng.normal` を使います。
#    `dt = 0.05` ms なら、標準偏差は 10 nA 程度から試してください。
#    ステップごとに独立な乱数を使うので、`dt` を変えるときは標準偏差を $1/\sqrt{\Delta t}$ に比例させます。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **ニューロンはなぜ入力を「積分」すると言えるのか。**
# 細胞膜がコンデンサとして働き、入力電流を電荷としてためるからです。
#
# - 膜から電流が漏れるため、正確には「漏れのある積分」です。古い入力ほど影響が小さくなります。
# - どれくらい昔の入力まで足し合わせるかは、膜時定数 $\tau = RC$ で決まります。
# - 一定電流に対する発火率は理論式で計算でき、シミュレーションと一致します。
#
# LIFモデルでは、発火の規則を人の手で加えました。
# 次の02では、Hodgkin-Huxleyモデルを使い、スパイクが膜の性質から生まれる仕組みを調べます。
#
# ### 参考文献
#
# - Gerstner et al., *Neuronal Dynamics*,
#   [1.3 Integrate-And-Fire Models](https://neuronaldynamics.epfl.ch/online/Ch1.S3.html)
# - Izhikevich, "Which model to use for cortical spiking neurons?",
#   *IEEE Transactions on Neural Networks*, 15(5), 2004
# - Dayan and Abbott, *Theoretical Neuroscience*, Chapter 5
