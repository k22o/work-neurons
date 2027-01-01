# %% [markdown]
# # 204 エスケープノイズ
#
# **問い: 入力のノイズを、発火の確率に置き換えられるか**
#
# 203では、多数のスパイク（spike）の入力を白色雑音（white noise）に置き換え、膜電位を不規則に変動させました。
# このノートブックでは、膜電位は変動させません。代わりに、膜電位がしきい値に近いほど、高い確率で発火するとみなします。
# このノイズ（noise）の表し方を、エスケープノイズ（escape noise）と呼びます。
#
# 後半では、両方のモデルに弱い周期的な入力を与えます。ノイズが適度なときに入力が最も伝わりやすくなる現象を、確率共鳴（stochastic resonance）と呼びます。
# この現象が、どちらのモデルでも生じるかを調べます。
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
# | しきい値 | threshold | $V_{th}$ | 発火が起こる目安となる膜電位 |
# | リセット電位 | reset potential | $V_{reset}$ | 発火の直後に戻る膜電位 |
# | 膜時定数 | membrane time constant | $\tau$ | 膜電位が変化する速さの目安 |
# | 不応期 | refractory period | $t_{ref}$ | 発火の直後に、次の発火が起こらない期間 |
# | 発火 | firing | | スパイクが生じること |
# | 発火率 | firing rate | $\nu$ | 1秒あたりの発火の回数。単位は Hz |
# | ISI | Interspike Interval、スパイク間隔 | | 隣り合うスパイクの時間間隔 |
# | CV | Coefficient of Variation、変動係数 | $C_V$ | ISIの標準偏差を平均で割った値。規則的なら0、ポアソン過程（Poisson process）なら1 |
# | 平均駆動 | mean-driven | | $\mu$ がしきい値より高く、平均の入力だけで発火する状態 |
# | ゆらぎ駆動 | fluctuation-driven | | $\mu$ がしきい値より低く、入力の変動によって発火する状態 |
#
# **ノイズの表し方**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 入力の平均 | mean input | $\mu$ | しきい値がない場合の、膜電位の平均 |
# | 入力の変動 | input fluctuation | $\sigma$ | 白色雑音のモデルで、しきい値がない場合の膜電位の標準偏差 |
# | エスケープ率 | escape rate | $\rho(V)$ | 膜電位が $V$ のときの、1 msあたりの発火の起こりやすさ |
# | しきい値の幅 | threshold width | $\Delta$ | エスケープ率が $e$ 倍になる膜電位の差。大きいほどノイズが強い |
# | しきい値での時定数 | time constant at threshold | $\tau_0$ | 膜電位がしきい値にあるときの、発火までの平均時間 |
#
# **信号の伝わりやすさ**
#
# | 用語 | 英語 | 説明 |
# | --- | --- | --- |
# | SNR | Signal-to-Noise Ratio、信号対雑音比 | 信号による変化の大きさを、不規則なばらつきの大きさで割った値 |

# %% [markdown]
# ## 2. 直感的な説明
#
# 2つのモデルは、ノイズを加える場所が違います。
#
# - **白色雑音（203）**: 膜電位が不規則に変動する。しきい値に届いたら、必ず発火する。
# - **エスケープノイズ（204）**: 膜電位は入力だけで決まり、変動しない。膜電位がしきい値に近づくと、発火の確率が高くなる。
#   しきい値より低くても発火することがあり、しきい値を超えてもすぐに発火するとは限らない。
#
# 後者では、膜電位の1本の軌跡から、いつ発火しやすいかを直接計算できます。
# その代わり、発火の確率をどう決めればよいかは、自明ではありません。この回では、203の発火率に合うように決めます。
#
# 確率共鳴は、信号だけではしきい値に届かないときに生じます。
#
# - ノイズが弱すぎると、ほとんど発火しないので、信号が伝わらない。
# - ノイズが適度なら、信号が膜電位を上げている時期に発火が集まる。
# - ノイズが強すぎると、信号と関係のない発火が増え、信号が分かりにくくなる。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 エスケープ率
#
# 膜電位には、ノイズのないLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルを使います。
#
# $$
# \tau \frac{dV}{dt} = -(V - \mu)
# $$
#
# 短い時間 $dt$ の間に発火する確率を、$\rho(V)\, dt$ とします。エスケープ率 $\rho$ には、よく使われる指数関数の形を選びます。
#
# $$
# \rho(V) = \frac{1}{\tau_0} \exp\left( \frac{V - V_{th}}{\Delta} \right)
# $$
#
# $\Delta$ を0に近づけると、しきい値より下では発火せず、上ではすぐに発火します。これは、ノイズのないLIFモデルと同じです。
#
# ### 3.2 ISIの分布
#
# 発火すると、膜電位はリセット電位に戻り、同じ軌跡をもう一度たどります。
# 不応期が終わってからの時間を $s$ とすると、膜電位は次の式で決まります。
#
# $$
# V(s) = \mu + (V_{reset} - \mu)\, e^{-s / \tau}
# $$
#
# 時間 $s$ まで発火しない確率を $S(s)$ とします。これを生存関数（survivor function）と呼びます。
# $S$ は、発火する分だけ減っていきます。
#
# $$
# \frac{dS}{ds} = -\rho(V(s))\, S \quad \Rightarrow \quad
# S(s) = \exp\left( -\int_0^s \rho(V(s'))\, ds' \right)
# $$
#
# 時間 $s$ で発火する確率密度（probability density）は $\rho(V(s))\, S(s)$ です。部分積分を使うと、$s$ の平均と、2乗の平均は次のようになります。
#
# $$
# \langle s \rangle = \int_0^\infty S\, ds, \qquad
# \langle s^2 \rangle = 2 \int_0^\infty s\, S\, ds
# $$
#
# ISIは $t_{ref} + s$ なので、発火率とCVが決まります。
#
# $$
# \nu = \frac{1}{t_{ref} + \langle s \rangle}, \qquad
# C_V = \nu \sqrt{\langle s^2 \rangle - \langle s \rangle^2}
# $$
#
# ### 3.3 白色雑音に合わせる
#
# $\Delta$ と $\tau_0$ は、白色雑音の強さ $\sigma$ ごとに1組だけ決めます。
# いくつかの $\mu$ で、上の発火率が203の理論値に最も近くなる値を、最小二乗法（least squares）で求めます。
# CVとISIの分布は、合わせるときに使いません。これらが合うかどうかで、置き換えの良さを調べます。

# %% [markdown]
# ## 4. 実装
#
# この回で比べる2つのモデルは、次のとおりです。
#
# ```mermaid
# flowchart LR
#     m1["入力の平均 μ<br>＋信号"] --> v1(["膜電位<br>（変動する）"])
#     w["白色雑音 σ<br>（乱数で作成）"] --> v1
#     v1 -->|"しきい値に届く"| s1["出力のスパイク"]
#     m2["入力の平均 μ<br>＋信号"] --> v2(["膜電位<br>（変動しない）"])
#     v2 --> r(["エスケープ率 ρ"])
#     r -->|"乱数で決める"| s2["出力のスパイク"]
# ```
#
# 上が白色雑音、下がエスケープノイズのモデルです。
# 丸い箱は計算する変数、四角い箱は入力と出力です。矢印は影響の向きを表し、ラベルは発火の決まり方です。
# 信号は5.2節から加えます。発火の後に膜電位がリセットされることは、図では省きました。
#
# 単位は ms と mV です。発火率は、計算の中では 1/ms、表示では Hz を使います。グラフ内の文字は英語にしています。
# LIFモデルのパラメータは203と同じで、リセット電位は −65 mV、しきい値は −50 mV です。
# 白色雑音のモデルの理論値とシミュレーションには、203で作った関数を使います。

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.optimize import least_squares

from neurons.diffusion import simulate_white, theory_cv, theory_rate
from neurons.lif import LIFParams
from neurons.plotting import BLUE, GRAY, INK, ORANGE, apply_style
from neurons.spikes import intervals

apply_style()
p = LIFParams()


def escape_rate(v, delta, tau_0):
    """エスケープ率 [1/ms] を求める。"""
    # 指数が大きいと1ステップ以内に必ず発火するので、上限を付けて桁あふれを防ぐ
    return np.exp(np.minimum((v - p.v_th) / delta, 50)) / tau_0


s_grid = np.arange(0, 200, 0.05)  # 不応期が終わってからの時間 [ms]


def escape_theory(mu, delta, tau_0):
    """エスケープノイズのモデルの発火率 [1/ms]、CV、s_grid での発火の確率密度 [1/ms] を求める。"""
    v = mu + (p.v_reset - mu) * np.exp(-s_grid / p.tau)
    rho = escape_rate(v, delta, tau_0)
    survivor = np.exp(-cumulative_trapezoid(rho, s_grid, initial=0))
    # s_grid の後は、膜電位が mu に落ち着き、rho が一定とみなせるので、積分を式で求める
    end, left, rho_end = s_grid[-1], survivor[-1], rho[-1]
    mean = np.trapezoid(survivor, s_grid) + left / rho_end
    mean_square = 2 * (
        np.trapezoid(s_grid * survivor, s_grid)
        + left * (end / rho_end + 1 / rho_end**2)
    )
    rate = 1 / (p.t_ref + mean)
    return rate, rate * np.sqrt(mean_square - mean**2), rho * survivor


fit_mus = np.arange(-60, -39, 2.5)


def fit_escape(sigma):
    """白色雑音のモデルの発火率に最も近くなる delta [mV] と tau_0 [ms] を求める。"""
    target = np.array([theory_rate(m, sigma, p) for m in fit_mus])

    def error(log_parameters):
        # 対数で探し、どちらも正の値に保つ
        delta, tau_0 = np.exp(log_parameters)
        rates = np.array([escape_theory(m, delta, tau_0)[0] for m in fit_mus])
        return 1000 * (rates - target)

    return np.exp(least_squares(error, [np.log(sigma / 2), 0.0]).x)


# %% [markdown]
# シミュレーションでは、時間刻み（time step）ごとに、乱数で発火するかどうかを決めます。
# 刻みの間のエスケープ率を一定とみなすと、発火する確率は $1 - e^{-\rho\, dt}$ です。


# %%
def simulate_escape(mu, delta, tau_0, duration, n, rng, dt=0.1, signal=None):
    """エスケープノイズのモデルを、条件ごとに n 個ずつ、duration [ms] だけ計算する。

    mu、delta、tau_0 には、条件を並べた配列も渡せる。
    signal には、時刻 [ms] から、mu に加える値 [mV] を返す関数を渡す。
    発火時刻 [ms] とニューロンの番号を返す。
    """
    mu, delta, tau_0 = (np.repeat(x, n) for x in np.broadcast_arrays(mu, delta, tau_0))
    decay = np.exp(-dt / p.tau)
    n_ref = round(p.t_ref / dt)
    v = np.full(len(mu), p.v_reset)
    refractory = np.zeros(len(mu), dtype=int)
    times, ids = [], []
    for k in range(round(duration / dt)):
        active = refractory == 0
        target = mu if signal is None else mu + signal((k + 0.5) * dt)
        new = np.where(active, target + (v - target) * decay, p.v_reset)
        rho = escape_rate((v + new) / 2, delta, tau_0)
        fired = np.flatnonzero(active & (rng.random(len(mu)) < -np.expm1(-rho * dt)))
        v = new
        refractory[~active] -= 1
        if len(fired):
            times.append(np.full(len(fired), (k + 1) * dt))
            ids.append(fired)
            v[fired] = p.v_reset
            refractory[fired] = n_ref
    return (
        np.concatenate(times) if times else np.array([]),
        np.concatenate(ids) if ids else np.array([], dtype=int),
    )


# 3.2節の式と一致することを確かめる
rng = np.random.default_rng(0)
times, ids = simulate_escape(-50.0, 1.5, 2.0, 2000, 300, rng)
isi = intervals(times, ids)
expected_rate, expected_cv, _ = escape_theory(-50.0, 1.5, 2.0)
assert abs(len(times) / (2000 * 300) / expected_rate - 1) < 0.03
assert abs(isi.std() / isi.mean() - expected_cv) < 0.03

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 発火率、CV、ISIの分布は合うか
#
# $\sigma$ が 2、3、5 mV の場合に、$\Delta$ と $\tau_0$ を決めます。
# 線は203の白色雑音、点はエスケープノイズの、どちらも理論値です。

# %%
sigmas = [2.0, 3.0, 5.0]
colors = [GRAY, BLUE, ORANGE]
mu_line = np.linspace(-60, -40, 41)

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6), layout="constrained")
fitted = {}
largest_error = 0.0
for s, color in zip(sigmas, colors):
    fitted[s] = fit_escape(s)
    white = np.array(
        [(1000 * theory_rate(m, s, p), theory_cv(m, s, p)) for m in mu_line]
    )
    escape = np.array([escape_theory(m, *fitted[s])[:2] for m in fit_mus])
    escape[:, 0] *= 1000
    for column, ax in enumerate(axes):
        ax.plot(mu_line, white[:, column], color=color, lw=1.5, label=f"σ = {s:.0f} mV")
        ax.plot(fit_mus, escape[:, column], "o", color=color, ms=5)
    at_fit = white[::5]
    worst = np.abs(escape - at_fit).max(axis=0)
    print(
        f"σ = {s:.0f} mV: Δ = {fitted[s][0]:.2f} mV、τ0 = {fitted[s][1]:.2f} ms、"
        f"最大の差 発火率 {worst[0]:.1f} Hz、CV {worst[1]:.2f}"
    )
    largest_error = max(largest_error, worst[0])
for ax in axes:
    ax.axvline(p.v_th, color=GRAY, lw=1, ls="--")
    ax.set_xlabel("Mean input μ (mV)")
    ax.set_xticks(range(-60, -39, 5))
axes[0].set_ylabel("Firing rate (Hz)")
axes[0].legend(fontsize=9)
axes[1].set_ylabel("CV")
axes[1].set_ylim(0, 1.05)
plt.show()

assert largest_error < 4

# %% [markdown]
# 縦の破線はしきい値です。$\Delta$ と $\tau_0$ は、どちらも $\sigma$ が大きいほど大きくなります。
#
# - **発火率**はよく合います。調べた範囲での差は、最大で約 3 Hz です。
#   ただし、発火がまれな条件では、差が小さくても、比のずれは大きくなります。
# - **CV**は、$\mu$ が上がると下がる傾向は同じですが、値は合いません。$\mu$ がしきい値の近くか、それより高いと、エスケープノイズのほうが小さく、発火が規則的です。
#
# CVの差がどこから来るかを、$\sigma$ = 3 mV のISIの分布で調べます。

# %%
fig, axes = plt.subplots(1, 2, figsize=(9, 3.3), layout="constrained")
compared = {"Fluctuation-driven": (-55.0, 200, 8), "Mean-driven": (-45.0, 40, 1)}
for ax, (name, (mu, longest, width)) in zip(axes, compared.items()):
    times, ids, *_ = simulate_white(mu, 3.0, 4000, 200, rng, p)
    isi = intervals(times, ids)
    ax.hist(
        isi,
        bins=np.arange(0, longest + 1, width),
        weights=np.full(len(isi), 1 / (len(isi) * width)),
        color="#84b9f3",
        label="White noise",
    )
    rate, c_v, density = escape_theory(mu, *fitted[3.0])
    ax.plot(p.t_ref + s_grid, density, color=INK, lw=1.5, label="Escape noise")
    ax.set_xlim(0, longest)
    ax.set_title(f"{name} (μ = {mu:.0f} mV)")
    ax.set_xlabel("ISI (ms)")
    print(
        f"μ = {mu:.0f} mV: 白色雑音 {1000 * theory_rate(mu, 3.0, p):.1f} Hz、CV {theory_cv(mu, 3.0, p):.2f}、"
        f"エスケープノイズ {1000 * rate:.1f} Hz、CV {c_v:.2f}"
    )
axes[0].set_ylabel("Probability density (1/ms)")
axes[0].legend(fontsize=9)
plt.show()

# %% [markdown]
# - **ゆらぎ駆動（左）**: 分布の形はよく似ている。白色雑音のほうが、短いISIがやや多い。
# - **平均駆動（右）**: ISIの平均はほぼ同じだが、エスケープノイズの分布は狭い。
#
# 平均駆動での差は、膜電位の動き方の違いから生じます。
# 白色雑音では、リセット電位からしきい値まで上がる途中の変動が毎回違うので、しきい値に届く時刻がばらつきます。
# エスケープノイズでは、膜電位がいつも同じ軌跡をたどり、しきい値の近くでだけ発火の時刻がばらつきます。
#
# ### 5.2 弱い周期的な入力への反応
#
# $\mu$ を −55 mV とし、振れ幅 2 mV、周波数 10 Hz の正弦波の信号を加えます。
# ノイズがなければ、膜電位は約 −53 mV までしか上がらないので、ニューロンは発火しません。
#
# 白色雑音の $\sigma$ を 1、2.5、8 mV に変え、信号の1周期の中で発火率がどう変わるかを比べます。
# エスケープノイズの $\Delta$ と $\tau_0$ は、5.1節と同じ方法で、**一定の入力**での発火率から決めます。
# 変化する入力への反応は、合わせるときに使いません。

# %%
mu = -55.0
amplitude = 2.0  # [mV]
frequency = 10.0  # [Hz]
settled = 500.0  # 計算を始めた直後の 500 ms は除く


def signal(t):
    """時刻 t [ms] に、mu に加える信号 [mV]。"""
    return amplitude * np.sin(2 * np.pi * frequency * t / 1000)


def simulate_both(sigma_values, duration, n):
    """2つのモデルに信号を与え、モデルごとに（発火時刻、番号）を返す。"""
    parameters = np.array([fit_escape(s) for s in sigma_values])
    times, ids, *_ = simulate_white(
        mu, np.array(sigma_values), duration, n, rng, p, signal=signal
    )
    return {
        "White noise": (times, ids),
        "Escape noise": simulate_escape(
            mu, *parameters.T, duration, n, rng, signal=signal
        ),
    }


noise_levels = [1.0, 2.5, 8.0]
n = 400
duration = settled + 2000
period = 1000 / frequency
edges = np.linspace(0, period, 21)
centers = (edges[:-1] + edges[1:]) / 2
responses = simulate_both(noise_levels, duration, n)

fig, axes = plt.subplots(1, 3, figsize=(10, 3.3), sharex=True, layout="constrained")
for name, color in [("White noise", BLUE), ("Escape noise", ORANGE)]:
    times, ids = responses[name]
    for c, ax in enumerate(axes):
        chosen = (ids // n == c) & (times > settled)
        counts = np.histogram(times[chosen] % period, bins=edges)[0]
        time_per_bin = n * (duration - settled) / len(counts)  # [ms]
        ax.plot(centers, 1000 * counts / time_per_bin, color=color, label=name)
for ax, s in zip(axes, noise_levels):
    ax.plot(period / 4, 0, "^", color=GRAY, ms=7, clip_on=False)
    ax.set_ylim(0, None)
    ax.set_title(f"σ = {s:g} mV")
    ax.set_xlabel("Time in signal cycle (ms)")
axes[0].set_ylabel("Firing rate (Hz)")
axes[1].legend(fontsize=9)
plt.show()

# %% [markdown]
# 灰色の三角は、信号が最大になる時刻です。縦軸の範囲は、図ごとに違います。
#
# - **$\sigma$ = 1 mV**: どちらのモデルも、ほとんど発火しない。
# - **$\sigma$ = 2.5 mV**: 信号が膜電位を上げている時期に発火が集まり、下げている時期には発火が少ない。
# - **$\sigma$ = 8 mV**: 信号の時期によらず発火し、信号による増減は、平均の発火率に比べて小さい。
#
# $\sigma$ が 2.5 mV と 8 mV の場合は、一定の入力で決めたエスケープ率でも、変化する入力への反応をおおむね再現できます。
# ただし、2.5 mV では発火がやや少なく、少し遅れます。
# $\sigma$ = 1 mV では、エスケープノイズの発火が少なすぎます。
# 発火率の差（Hz）を小さくする合わせ方では、発火がまれな条件のずれが重視されません。
# また、$\sigma$ が小さいと、指数関数1つでは、広い範囲の $\mu$ の発火率を表せません。
#
# ### 5.3 確率共鳴
#
# 信号の伝わりやすさを、1つのニューロンの1秒間のスパイクから測ります。
# 信号と同じ周波数で発火がどれだけ集まっているかを、次の値で表します。
#
# $$
# X = \sum_k \cos(2 \pi f t_k - \phi)
# $$
#
# $t_k$ は発火時刻、$f$ は信号の周波数、$\phi$ は集団の発火が最も多くなる位相（phase）です。
# 発火が $\phi$ の近くに集まるほど $X$ は大きくなり、信号と無関係なら平均は0です。
# 多数のニューロンと時間で $X$ を求め、平均を標準偏差で割った値をSNRとします。

# %%
noise_sweep = np.array([1, 1.5, 2, 2.5, 3, 4, 5, 7, 10.0])
n = 150
n_windows = 3  # 1秒の時間窓の数
duration = settled + 1000 * n_windows


def signal_to_noise(times, ids, n_conditions):
    """条件ごとに、SNRと平均の発火率 [Hz] を求める。"""
    late = times > settled
    window = np.minimum((times[late] - settled) // 1000, n_windows - 1).astype(int)
    sample = ids[late] * n_windows + window
    angle = 2 * np.pi * frequency * times[late] / 1000
    size = n_conditions * n * n_windows
    shape = (n_conditions, n * n_windows)
    x, y = (
        np.bincount(sample, f(angle), size).reshape(shape) for f in (np.cos, np.sin)
    )
    phase = np.arctan2(y.mean(axis=1), x.mean(axis=1))[:, None]
    component = x * np.cos(phase) + y * np.sin(phase)
    sd = component.std(axis=1)
    # 一度も発火しない条件では、信号が伝わらないのでSNRを0とする
    snr = np.divide(
        component.mean(axis=1), sd, out=np.zeros(n_conditions), where=sd > 0
    )
    return snr, np.bincount(sample, minlength=size).reshape(shape).mean(axis=1)


responses = simulate_both(noise_sweep, duration, n)
fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
snrs = {}
for name, color in [("White noise", BLUE), ("Escape noise", ORANGE)]:
    snrs[name], rates = signal_to_noise(*responses[name], len(noise_sweep))
    ax.plot(noise_sweep, snrs[name], "o-", color=color, ms=5, label=name)
    print(name)
    for s, x, rate in zip(noise_sweep, snrs[name], rates):
        print(f"  σ = {s:4.1f} mV: SNR {x:.2f}、発火率 {rate:.1f} Hz")
ax.set_ylim(0, None)
ax.set_xlabel("Noise σ (mV)")
ax.set_ylabel("SNR")
ax.legend()
plt.show()

for snr in snrs.values():
    assert 0 < np.argmax(snr) < len(noise_sweep) - 1  # 途中のノイズで最大になる
    assert snr.max() > 1.5 * max(snr[0], snr[-1])

# %% [markdown]
# どちらのモデルでも、ノイズが弱すぎても強すぎてもSNRは下がり、途中で最大になります。これが確率共鳴です。
# SNRが高いのは、$\sigma$ が 2〜4 mV のあたりです。発火率は $\sigma$ とともに増え続けるので、発火が多いほど信号が伝わるわけではありません。
#
# 2つのモデルの違いもあります。この条件では、$\sigma$ が 3 mV 以上のとき、エスケープノイズのSNRのほうが高くなります。
# 信号による発火率の変化がやや大きく、発火のばらつきが小さいためです。
#
# 確率共鳴は、実際の動物でも報告されています。
# ザリガニの機械受容器（mechanoreceptor）では、外から加えたノイズによって、弱い刺激の情報が伝わりやすくなりました（Douglassほか、1993）。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **しきい値に届く信号**: 信号の振れ幅を 2 mV から 8 mV に上げると、ノイズがなくても、信号だけで発火します。
#    5.3節の図で、SNRが最大になる $\sigma$ はどう変わるでしょうか。
# 2. **速い信号**: 信号の周波数を 10 Hz から 40 Hz に上げてください。SNRの最大値はどう変わるでしょうか。
# 3. **合わせ方の変更**: `fit_escape` で、発火率の差の代わりに、発火率の対数の差を小さくしてください。
#    5.1節の図で、発火率の合い方はどう変わるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `amplitude = 8.0` とし、5.3節の計算をもう一度実行します。検算（`assert`）はエラーになります。
#    ノイズがない場合に、膜電位がどこまで上がるかも考えてください。
# 2. `frequency = 40.0` とし、5.3節の計算をもう一度実行します。
#    信号による膜電位の振れ幅は、$1 / \sqrt{1 + (2 \pi f \tau)^2}$ 倍になります。$\tau$ は 10 ms です。検算はエラーになることがあります。
# 3. `error` の返す値を `np.log(rates / target)` に変えます。検算（`assert`）はエラーになります。
#    発火がまれな条件と、発火が多い条件のどちらを重視する合わせ方かを考えてください。
#
# 試した後は、変更を元に戻してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **入力のノイズを、発火の確率に置き換えられるか。**
# 発火率については、よい近似になります。発火の不規則さは、平均の入力がしきい値の近くか、それより高いと、小さく見積もられます。
#
# - エスケープ率の2つのパラメータを $\sigma$ ごとに決めると、広い範囲の $\mu$ で、白色雑音のモデルの発火率に近い値が得られます。
# - 一定の入力で決めたエスケープ率は、ゆっくり変化する入力への反応にも使えます。ただし、発火がまれな条件では合いません。
# - 信号だけではしきい値に届かないとき、適度なノイズがあると、信号が最も伝わりやすくなります。この確率共鳴は、どちらのモデルでも生じます。
#
# エスケープノイズの利点は、膜電位の軌跡が1本に決まり、発火の確率を直接計算できることです。
# この性質は、記録したスパイク列にモデルを合わせるときに役立ちます。
#
# 次の205では、直前の活動によって、シナプス（synapse）が伝える強さが一時的に変わる短期可塑性（short-term plasticity）を扱います。
#
# ### 参考文献
#
# - Gerstner et al., *Neuronal Dynamics*,
#   [9.1 Escape noise](https://neuronaldynamics.epfl.ch/online/Ch9.S1.html)、
#   [9.4 From noisy inputs to escape noise](https://neuronaldynamics.epfl.ch/online/Ch9.S4.html)
# - Plesser and Gerstner, "Noise in integrate-and-fire neurons: from stochastic input to escape rates",
#   *Neural Computation*, 12(2), 2000
# - Longtin, "Stochastic resonance in neuron models", *Journal of Statistical Physics*, 70(1–2), 1993
# - Gammaitoni et al., "Stochastic resonance", *Reviews of Modern Physics*, 70(1), 1998
# - Douglass et al., "Noise enhancement of information transfer in crayfish mechanoreceptors by stochastic resonance",
#   *Nature*, 365, 1993
