# %% [markdown]
# # 02 Hodgkin-Huxleyモデル
#
# **問い: スパイクはどう生まれるのか**
#
# 01のLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルでは、「しきい値（threshold）に達したらリセットする」という規則を人の手で加えました。
# 今回のHodgkin-Huxleyモデルには、この規則がありません。
# 細胞膜を流れるイオンの動きを式にすると、スパイクがひとりでに現れることを確かめます。
#
# 1. 主要な用語
# 2. 直感的な説明
# 3. 数式の導出
# 4. 実装
# 5. 既知の結果との比較
# 6. パラメータを変える実験
# 7. 演習問題、まとめ、参考文献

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
# | 静止膜電位 | resting membrane potential | | 入力がないときに落ち着く膜電位。約 −65 mV |
# | スパイク | spike | | 膜電位が十分に上がったときに生じる、約1 msの鋭いパルス |
# | 発火 | firing | | スパイクが生じること |
# | しきい値 | threshold | | 発火するかどうかの境目。膜電位で表す場合と、刺激の強さで表す場合がある |
# | 脱分極 | depolarization | | 膜電位が静止膜電位から上がること |
# | 過分極 | hyperpolarization | | 膜電位が静止膜電位より下がること |
# | 不応期 | refractory period | | 発火の直後に、次の発火が起こらない、または起こりにくい期間 |
# | 発火率 | firing rate | | 1秒あたりの発火の回数。単位は Hz |
#
# **イオンの通り道**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | イオンチャネル | ion channel | | 細胞膜にある、イオンの通り道 |
# | コンダクタンス | conductance | $g$ | 電流の通しやすさ。抵抗の逆数 |
# | 反転電位 | reversal potential | $E$ | そのイオンの電流が0になる膜電位 |
# | ゲート変数 | gating variable | $m, h, n$ | チャネルの門が開いている割合。0から1の値をとる |
# | 時定数 | time constant | $\tau$ | 目標値に近づく速さの目安。小さいほど速い |
# | 活性化 | activation | $m, n$ | 脱分極によって門が開くこと |
# | 不活性化 | inactivation | $h$ | 脱分極が続くと、開いた通り道が別の門でふさがれること |

# %% [markdown]
# ## 2. 直感的な説明
#
# ### 2.1 イオンを動かす2つの力
#
# 細胞の内側と外側では、イオンの濃度が違います。この差は、エネルギーを使ってイオンを運ぶポンプなどが保っています。
# チャネルが開くと、イオンは次の2つの力を受けて動きます。
#
# - **濃度の差**: 濃い側から薄い側へ移ろうとする。
# - **電位の差**: 正のイオンは電位の低い側へ、負のイオンは高い側へ引かれる。
#
# 2つの力が釣り合う膜電位では、そのイオンの電流が0になります。これが反転電位です。
# 1種類のイオンだけを通すチャネルでは、反転電位はネルンストの式（Nernst equation）で求められます。
#
# $$
# E = \frac{RT}{zF} \ln \frac{[\text{外側の濃度}]}{[\text{内側の濃度}]}
# $$
#
# $z$ はイオンの価数、$T$ は絶対温度、$R$ は気体定数、$F$ はファラデー定数です。
#
# **チャネルが開くと、膜電位はそのイオンの反転電位に引き寄せられます。** これがスパイクを理解する鍵です。
#
# ### 2.2 主なイオンの役割
#
# ニューロンの活動には、主に4種類のイオンが関わります。
# 濃度は哺乳類のニューロンのおおよその値で、反転電位はその濃度から37 °Cとして計算しました。細胞の種類によって値は変わります。
#
# | イオン | 内側 [mM] | 外側 [mM] | 反転電位 | チャネルが開いたときの主な動きと働き |
# | --- | --- | --- | --- | --- |
# | ナトリウム Na⁺ | 12 | 145 | +67 mV | 流れ込んで脱分極させる。スパイクの立ち上がりを作る |
# | カリウム K⁺ | 140 | 5 | −89 mV | 流れ出して膜電位を下げる。スパイクを終わらせ、静止膜電位を保つ |
# | カルシウム Ca²⁺ | 0.0001 | 1.5 | +128 mV | 流れ込んで脱分極させる。細胞内で信号としても働く |
# | 塩化物 Cl⁻ | 10 | 110 | −64 mV | 膜電位を静止膜電位の近くに引き止める。抑制（inhibition）を担う |
#
# **カルシウムイオン**は、膜電位を変えるだけでなく、細胞内のさまざまな反応の引き金になります。
#
# - 軸索の末端に流れ込むと、神経伝達物質（neurotransmitter）が放出され、次のニューロンに信号が伝わります。
# - カルシウムで開くカリウムのチャネルを通じて、発火が続くと反応が弱まる順応（adaptation）を起こします。
# - シナプス（synapse）の強さを変える信号にもなり、学習に関わります。
#
# **塩化物イオン**は負のイオンなので、流れ込むと膜電位が下がります。
# 反転電位が静止膜電位に近いため、チャネルが開いても膜電位はあまり変わらないことがあります。
# それでも、ほかの入力による脱分極を打ち消すので、発火は起こりにくくなります。
# 抑制性の神経伝達物質であるGABA（Gamma-Aminobutyric Acid、γ-アミノ酪酸）は、主にこの仕組みで働きます。詳しくは06で扱います。
#
# ### 2.3 チャネルの開き方
#
# チャネルは、何によって開くかでも分類できます。
#
# | 種類 | 開くきっかけ | 例 |
# | --- | --- | --- |
# | 電位依存性チャネル（voltage-gated channel） | 膜電位の変化 | スパイクを作る Na⁺ と K⁺ のチャネル、軸索の末端の Ca²⁺ のチャネル |
# | リガンド依存性チャネル（ligand-gated channel） | 神経伝達物質などの結合 | GABAで開く Cl⁻ のチャネル |
# | 漏れチャネル（leak channel） | ほぼ常に開いている | 静止膜電位を保つ K⁺ のチャネル |
#
# ### 2.4 このモデルに含まれるもの
#
# Hodgkin-Huxleyモデルは、ヤリイカの軸索でスパイクを作る最小限の要素に絞っています。
#
# | イオン | このモデルでの扱い |
# | --- | --- |
# | Na⁺ | 電位依存性チャネルとして含む。反転電位は +50 mV |
# | K⁺ | 電位依存性チャネルとして含む。反転電位は −77 mV |
# | Cl⁻ | ほかのイオンとまとめて「漏れ」とし、コンダクタンスを一定とする |
# | Ca²⁺ | 含まない。この軸索のスパイクは、ほぼ Na⁺ と K⁺ で説明できるため |
#
# 反転電位が2.2節の値と違うのは、ヤリイカと哺乳類で、イオンの濃度や温度が異なるからです。
# Ca²⁺ のチャネルなどを同じ形の式で加えれば、順応やバースト発火（bursting）も表せます。バースト発火は2.6節で説明します。
#
# ### 2.5 スパイクが生まれる順番
#
# チャネルの門は膜電位によって開閉します。スパイクは、門の開閉する**速さの違い**から次の順で生まれます。
#
# 1. **立ち上がり**: 入力で膜電位が上がると、ナトリウムの門 $m$ がすばやく開きます。
#    Na⁺ が流れ込んで膜電位がさらに上がり、門がさらに開きます。この正のフィードバック（positive feedback）が急な上昇を生みます。
# 2. **下降**: 遅れて2つの変化が起こります。ナトリウムの通り道は門 $h$ でふさがれ、カリウムの門 $n$ が開きます。
# 3. **回復**: 膜電位は静止膜電位より下がり、門がゆっくり元に戻ります。戻るまでの間が不応期です。
#
# ### 2.6 バースト発火
#
# 数発のスパイクが短い間隔で続き、その後しばらく休む発火のパターンを、**バースト発火**と呼びます。
# スパイクを作る速い仕組みに、数十から数百 msかけて変化する**遅い仕組み**が重なると生じます。
# 代表的な例では、次の順番を繰り返します。
#
# 1. **始まり**: 脱分極させる遅い電流が膜電位を持ち上げる。その上で、Na⁺ と K⁺ によるスパイクが続けて生じる。
# 2. **終わり**: スパイクのたびに Ca²⁺ が流れ込み、細胞内にたまる。
#    すると、カルシウムで開くカリウムのチャネルが開き、膜電位が下がって発火が止まる。
# 3. **休み**: たまった Ca²⁺ が減り、カリウムのチャネルが閉じる。膜電位が再び上がり、次のバーストが始まる。
#
# 遅い仕組みは、ニューロンの種類によって異なります。
# たとえば視床（thalamus）のニューロンでは、T型カルシウムチャネル（T-type calcium channel）が働きます。
# このチャネルは静止膜電位の付近で不活性化していて、過分極が続くと再び開ける状態に戻ります。
# そのため、抑制が終わった直後にバーストが生じます。
#
# バーストは、1発だけのスパイクより次のニューロンに確実に伝わりやすいと考えられています。
# 睡眠中の脳のリズムにも関わります。
#
# 今回のモデルに、このような遅い仕組みはありません。そのため、一定の電流を流し続けると、バーストではなく規則的な発火になります。
# バースト発火は、04のIzhikevichモデルで再現します。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 膜の式
#
# 01と同じく、細胞膜をコンデンサと、電流の通り道の並列回路とみなします。
# 今回は、通り道をナトリウム、カリウム、漏れの3つに分けます。
#
# $$
# C \frac{dV}{dt} = I(t) - I_{Na} - I_K - I_L
# $$
#
# それぞれの電流は、「コンダクタンス × 反転電位からのずれ」で決まります。
#
# $$
# I_{Na} = \bar{g}_{Na}\, m^3 h\, (V - E_{Na}), \quad
# I_K = \bar{g}_K\, n^4 (V - E_K), \quad
# I_L = g_L (V - E_L)
# $$
#
# $\bar{g}$ は、門がすべて開いたときの最大のコンダクタンスです。
# ナトリウムのチャネルは、3つの $m$ の門と1つの $h$ の門がすべて開くと電流を通す、と解釈できます。
# 同じように、カリウムのチャネルには4つの $n$ の門があります。
#
# LIFモデルにあった入力と漏れだけの式に、膜電位で変わる2つのコンダクタンスが加わった形です。
#
# ### 3.2 門の式
#
# 閉じた門は速さ $\alpha(V)$ で開き、開いた門は速さ $\beta(V)$ で閉じるとします。
# 開いている割合を $x$（$m$、$h$、$n$ のどれか）とすると、次の式になります。
#
# $$
# \frac{dx}{dt} = \alpha_x(V)(1 - x) - \beta_x(V)\, x
# $$
#
# この式は、LIFの膜の式と同じ形に書き直せます。
#
# $$
# \tau_x(V) \frac{dx}{dt} = x_\infty(V) - x, \quad
# x_\infty = \frac{\alpha_x}{\alpha_x + \beta_x}, \quad
# \tau_x = \frac{1}{\alpha_x + \beta_x}
# $$
#
# つまり門は、膜電位で決まる目標値 $x_\infty$ に、時定数 $\tau_x$ の速さで近づきます。
#
# ### 3.3 $\alpha$ と $\beta$ の形
#
# HodgkinとHuxleyは、ヤリイカの巨大軸索（squid giant axon）で電流を測定し、実測値に合う式を決めました。
# ここでは、静止膜電位が約 −65 mV になるように書き直した、現在よく使われる形を用います。
#
# | 門 | $\alpha(V)$ [1/ms] | $\beta(V)$ [1/ms] |
# | --- | --- | --- |
# | $m$ | $0.1(V+40) / (1 - e^{-(V+40)/10})$ | $4 e^{-(V+65)/18}$ |
# | $h$ | $0.07 e^{-(V+65)/20}$ | $1 / (1 + e^{-(V+35)/10})$ |
# | $n$ | $0.01(V+55) / (1 - e^{-(V+55)/10})$ | $0.125 e^{-(V+65)/80}$ |

# %% [markdown]
# ## 4. 実装
#
# このモデルでは、膜1 cm²あたりの量を使います。単位は ms、mV、μA/cm²、mS/cm²、μF/cm² にそろえます。
# mS × mV = μA、μA / μF = mV/ms となるため、換算係数は不要です。

# %%
from dataclasses import dataclass, replace

import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

from neurons.plotting import BLUE, GRAY, INK, ORANGE, apply_style

apply_style()


# %%
@dataclass(frozen=True)
class HHParams:
    """Hodgkin-Huxleyモデルのパラメータ（ヤリイカの巨大軸索）。"""

    c: float = 1.0  # 膜容量 [μF/cm²]
    g_na: float = 120.0  # ナトリウムの最大コンダクタンス [mS/cm²]
    g_k: float = 36.0  # カリウムの最大コンダクタンス [mS/cm²]
    g_l: float = 0.3  # 漏れのコンダクタンス [mS/cm²]
    e_na: float = 50.0  # ナトリウムの反転電位 [mV]
    e_k: float = -77.0  # カリウムの反転電位 [mV]
    e_l: float = -54.4  # 漏れの反転電位 [mV]


V_REST = -65.0  # 静止膜電位 [mV]
p = HHParams()


def linear_over_exp(x):
    """x / (1 - exp(-x)) を計算する。x = 0 での 0/0 は、ごく小さい値に置き換えて避ける。"""
    x = np.where(np.abs(x) < 1e-6, 1e-6, x)
    return x / -np.expm1(-x)


def rates(v):
    """門 m、h、n の開く速さ alpha と閉じる速さ beta [1/ms] を返す。"""
    alpha = np.array(
        [
            linear_over_exp((v + 40) / 10),
            0.07 * np.exp(-(v + 65) / 20),
            0.1 * linear_over_exp((v + 55) / 10),
        ]
    )
    beta = np.array(
        [
            4 * np.exp(-(v + 65) / 18),
            1 / (1 + np.exp(-(v + 35) / 10)),
            0.125 * np.exp(-(v + 65) / 80),
        ]
    )
    return alpha, beta


# %% [markdown]
# 門の目標値 $x_\infty$ と時定数 $\tau_x$ を描き、2.5節で述べた「速さの違い」を確かめます。
# 以降のグラフでは、ナトリウムを青、カリウムをオレンジで表します。

# %%
v_range = np.linspace(-100, 50, 301)
alpha, beta = rates(v_range)
gate_styles = [("m", BLUE, "-"), ("h", BLUE, "--"), ("n", ORANGE, "-")]

fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.4), sharex=True)
for i, (name, color, ls) in enumerate(gate_styles):
    total = alpha[i] + beta[i]
    axes[0].plot(v_range, alpha[i] / total, color=color, ls=ls, label=name)
    axes[1].plot(v_range, 1 / total, color=color, ls=ls, label=name)
    print(f"{name}: 時定数の最大値 {(1 / total).max():.2f} ms")
axes[0].set_title("Steady state")
axes[0].set_ylabel("Open fraction")
axes[1].set_title("Time constant")
axes[1].set_ylabel("Time (ms)")
for ax in axes:
    ax.axvline(V_REST, color=GRAY, lw=1, ls=":")
    ax.set_xlabel("V (mV)")
    ax.legend()
fig.tight_layout()
plt.show()

# %% [markdown]
# 点線は静止膜電位です。左の図から、脱分極すると $m$ と $n$ は開き、$h$ は閉じることが分かります。
# 右の図では、$m$ の時定数は最大でも約 0.5 ms で、どの膜電位でも $h$ や $n$ より短くなっています。
# そのため、$m$ が開いてから $h$ が閉じ、$n$ が開くまでに時間差が生まれます。
#
# 次に、全体の式を実装します。01と同じくオイラー法（Euler method）を使います。


# %%
def derivatives(y, current, params):
    """状態 y = (V, m, h, n) の時間変化率を返す。"""
    v, gates = y[0], y[1:]
    m, h, n = gates
    i_na = params.g_na * m**3 * h * (v - params.e_na)
    i_k = params.g_k * n**4 * (v - params.e_k)
    i_l = params.g_l * (v - params.e_l)
    alpha, beta = rates(v)
    dv = (current - i_na - i_k - i_l) / params.c
    dgates = alpha * (1 - gates) - beta * gates
    return np.concatenate([[dv], dgates])


def initial_state():
    """静止膜電位で門が落ち着いた状態を返す。"""
    alpha, beta = rates(V_REST)
    return np.concatenate([[V_REST], alpha / (alpha + beta)])


def simulate_hh(current, dt, params=p):
    """Hodgkin-Huxleyモデルをオイラー法で解き、V、m、h、n の時間変化を返す。

    current の形は (ステップ数,) または (ステップ数, 条件の数)。
    後者では、異なる入力の条件をまとめて計算する。
    """
    y = np.empty((len(current) + 1, 4, *current.shape[1:]))
    y[0] = initial_state().reshape(4, *[1] * (current.ndim - 1))
    for k, i_k in enumerate(current):
        y[k + 1] = y[k] + dt * derivatives(y[k], i_k, params)
    return np.moveaxis(y, 1, 0)


def pulse(amp, onset, width, duration, dt):
    """onset [ms] から width [ms] の間だけ amp になる電流を作る。

    amp に配列を渡すと、強さの異なる条件をまとめて作る。
    """
    amp = np.asarray(amp, dtype=float)
    current = np.zeros((round(duration / dt), *amp.shape))
    current[round(onset / dt) : round((onset + width) / dt)] = amp
    return current


# %% [markdown]
# 1 ms の短いパルス電流を与えて、スパイクが生じる様子を見ます。

# %%
dt = 0.01
v, m, h, n = simulate_hh(pulse(10, onset=5, width=1, duration=30, dt=dt), dt)
t = np.arange(len(v)) * dt

fig, axes = plt.subplots(3, 1, figsize=(7, 6.5), sharex=True)
axes[0].plot(t, v, color=INK)
axes[0].axvspan(5, 6, color="#e7e7e7", lw=0)
axes[0].text(4.7, 20, "input", color=GRAY, fontsize=9, ha="right")
axes[0].set_ylabel("V (mV)")
for (name, color, ls), x in zip(gate_styles, (m, h, n)):
    axes[1].plot(t, x, color=color, ls=ls, label=name)
axes[1].set_ylabel("Open fraction")
axes[2].plot(t, p.g_na * m**3 * h, color=BLUE, label="Na")
axes[2].plot(t, p.g_k * n**4, color=ORANGE, label="K")
axes[2].set_ylabel("Conductance (mS/cm²)")
axes[2].set_xlabel("Time (ms)")
for ax in axes[1:]:
    ax.legend(loc="upper right")
fig.tight_layout()
plt.show()

half_width = np.count_nonzero(v > (v.max() + V_REST) / 2) * dt
print(f"最大 {v.max():.1f} mV、最小 {v.min():.1f} mV、半値幅 {half_width:.2f} ms")

# %% [markdown]
# しきい値やリセットの規則を加えていないのに、スパイクが現れました。
# 門とコンダクタンスのグラフを見ると、2.5節の順番どおりに変化しています。
#
# 1. $m$ がすばやく開き、ナトリウムのコンダクタンスが急に増えて、膜電位が上がる。
# 2. 遅れて $h$ が閉じ、$n$ が開く。ナトリウムのコンダクタンスが減ってカリウムが増え、膜電位が下がる。
# 3. $n$ が戻りきるまで、膜電位は静止膜電位より低くなる。

# %% [markdown]
# ## 5. 既知の結果との比較
#
# このモデルの式は、LIFのように手では解けません。
# そこで、高精度な数値計算の結果や、よく知られた性質と比べます。
#
# ### 5.1 高精度な解法との比較
#
# SciPyの `solve_ivp` は、誤差が小さくなるように時間刻みを自動で調節します。
# 許容誤差を十分に小さくした結果を基準とし、オイラー法の発火時刻のずれを調べます。
# 発火時刻は、膜電位が 0 mV を下から横切る時刻とします。


# %%
def spike_times(v, dt):
    """膜電位が 0 mV を下から横切る時刻 [ms] を、前後の点を直線で結んで求める。"""
    k = np.flatnonzero((v[:-1] < 0) & (v[1:] >= 0))
    return (k - v[k] / (v[k + 1] - v[k])) * dt


amp, duration = 10.0, 50
t = np.arange(round(duration / dt) + 1) * dt
reference = solve_ivp(
    lambda _, y: derivatives(y, amp, p),
    (0, duration),
    initial_state(),
    t_eval=t,
    rtol=1e-8,
    atol=1e-8,
).y[0]
reference_spikes = spike_times(reference, dt)

errors = {}
for step in [0.04, 0.02, 0.01]:
    v = simulate_hh(np.full(round(duration / step), amp), step)[0]
    errors[step] = np.abs(spike_times(v, step) - reference_spikes).max()
    print(f"dt = {step} ms: 発火時刻のずれは最大 {errors[step]:.3f} ms")

fig, ax = plt.subplots(figsize=(7, 3))
ax.plot(t, reference, color=BLUE, label="solve_ivp")
ax.plot(t, v, color=INK, ls=":", label=f"Euler (dt = {dt} ms)")
ax.set_xlabel("Time (ms)")
ax.set_ylabel("V (mV)")
ax.set_ylim(top=75)
ax.legend(ncols=2, loc="upper right")
fig.tight_layout()
plt.show()

assert errors[0.01] < 0.03
assert 1.7 < errors[0.02] / errors[0.01] < 2.3

# %% [markdown]
# 時間刻みを半分にすると、ずれもほぼ半分になります。01で確かめた、オイラー法の1次精度と同じ性質です。
# 以降は、波形を見る実験では 0.01 ms、多くの条件を調べる実験では 0.02 ms を使います。
#
# ### 5.2 全か無かの法則
#
# スパイクには、**全か無かの法則**（all-or-none law）が知られています。
# 刺激が弱ければスパイクは生じず、ある強さを超えると、ほぼ同じ大きさのスパイクが生じるという性質です。
# パルスの強さを細かく変えて、膜電位の最大値を調べます。

# %%
amps = np.arange(5, 10, 0.05)
v = simulate_hh(pulse(amps, onset=5, width=1, duration=25, dt=dt), dt)[0]
t = np.arange(len(v)) * dt
peaks = v.max(axis=0)
threshold = amps[peaks > 0].min()

fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.4), sharey=True)
for target, color in [(6.5, GRAY), (7.0, "#84b9f3"), (9.0, "#0f4a96")]:
    j = np.abs(amps - target).argmin()
    axes[0].plot(t, v[:, j], color=color, label=f"{target:g}")
axes[0].legend(title="Pulse (μA/cm²)", fontsize=9)
axes[0].set_xlabel("Time (ms)")
axes[0].set_ylabel("V (mV)")
axes[1].plot(amps, peaks, "o", color=BLUE, ms=4)
axes[1].set_xlabel("Pulse amplitude (μA/cm²)")
axes[1].set_title("Peak potential")
fig.tight_layout()
plt.show()

print(f"発火に必要なパルスの強さ: 約 {threshold:.2f} μA/cm²")
assert peaks[amps < threshold].max() < -50
assert peaks[amps >= threshold].min() > 20

# %% [markdown]
# 約 6.95 μA/cm² を境に、膜電位の最大値が約 −56 mV から +30 mV 以上へ跳び上がります。
# 境目を超えると、刺激を強めてもスパイクの高さはほとんど変わりません。
#
# このしきい値は、式のどこにも書かれていません。
# 流れ込む Na⁺ が、流れ出る K⁺ と漏れに勝てるかどうかの境目として現れたものです。
#
# ### 5.3 一定電流への反応
#
# 一定の電流を流し続け、電流と発火率の関係を調べます。
# このモデルでは、ある電流を超えると、低い発火率を経ずに約 50 Hz で発火し始めることが知られています。

# %%
dt_fast = 0.02
amps = np.arange(0, 20.1, 0.5)
duration = 300
v = simulate_hh(np.tile(amps, (round(duration / dt_fast), 1)), dt_fast)[0]


def steady_rate(v, dt):
    """最初の 100 ms を除いた発火率 [Hz]。発火が続かなければ 0 とする。"""
    spikes = spike_times(v, dt)
    spikes = spikes[spikes > 100]
    if len(spikes) < 2:
        return 0.0
    return 1000 / np.diff(spikes).mean()


firing_rates = np.array([steady_rate(v[:, j], dt_fast) for j in range(len(amps))])
onset = np.flatnonzero(firing_rates)[0]

fig, ax = plt.subplots(figsize=(6, 3.6))
ax.plot(amps, firing_rates, "o", color=BLUE, ms=5)
ax.set_xlabel("Input current (μA/cm²)")
ax.set_ylabel("Firing rate (Hz)")
ax.set_ylim(-4, 100)
fig.tight_layout()
plt.show()

print(f"発火が続く最小の電流: {amps[onset]:.1f} μA/cm²（{firing_rates[onset]:.0f} Hz）")
assert 6 <= amps[onset] <= 6.5
assert 45 < firing_rates[onset] < 60

# %% [markdown]
# 発火率は0から約 55 Hz へ急に跳び、低い発火率では発火し続けられません。
# このような性質を**クラス2の興奮性**（class 2 excitability）と呼びます。
#
# LIFモデルは、電流を発火の境目に近づけると、いくらでも遅く発火できました。
# こちらは**クラス1の興奮性**（class 1 excitability）にあたります。
# この違いがなぜ生じるのかは、03で図を使って調べます。

# %% [markdown]
# ## 6. パラメータを変える実験
#
# ### 6.1 不応期
#
# 10 μA/cm² のパルスで1回発火させた後、2つ目のパルスを与えます。
# 間隔ごとに、2回目の発火に必要なパルスの強さを調べます。
# 間隔は、2つのパルスの開始時刻の差とします。

# %%
intervals = np.array([5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 20, 25, 30])
amps = np.arange(0.5, 80.1, 0.5)

current = np.zeros((round(45 / dt_fast), len(intervals), len(amps)))
n_width = round(1 / dt_fast)
first = round(2 / dt_fast)
current[first : first + n_width] = 10
second = first + np.round(intervals / dt_fast).astype(int)
for i, k in enumerate(second):
    current[k : k + n_width, i] = amps

v = simulate_hh(current, dt_fast)[0]
required = np.full(len(intervals), np.nan)
for i, k in enumerate(second):
    fired = v[k:, i].max(axis=0) > 0
    if fired.any():
        required[i] = amps[fired].min()

no_spike = intervals[np.isnan(required)]

fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.axvspan(intervals[0], no_spike.max(), color="#e7e7e7", lw=0)
ax.text(6, 40, "no spike\n(≤ 80)", color=GRAY, ha="center", fontsize=9)
ax.plot(intervals, required, "o-", color=BLUE)
ax.axhline(threshold, color=GRAY, lw=1, ls="--")
ax.text(30, threshold - 4.5, "threshold at rest", color=GRAY, fontsize=9, ha="right")
ax.set_xlabel("Interval between pulses (ms)")
ax.set_ylabel("Required amplitude (μA/cm²)")
ax.set_ylim(0, 80)
fig.tight_layout()
plt.show()

for interval, amplitude in zip(intervals, required):
    print(f"{interval:2d} ms: {amplitude:.1f}")

# %% [markdown]
# 不応期は、2つの段階に分けて考えます。
#
# - **絶対不応期**（absolute refractory period）: どんなに強い刺激でも発火しない期間です。
#   この実験では、間隔が 7 ms 以下だと、最大の 80 μA/cm² でも発火しませんでした。
# - **相対不応期**（relative refractory period）: 強い刺激なら発火する期間です。
#   間隔が 8 ms から約 16 ms の間は、静止時より強いパルスが必要で、必要な強さは時間とともに下がります。
#
# このモデルでは門が連続的に変化するため、2つの間にはっきりした境目はありません。
# 発火の直後は、$h$ が閉じていてナトリウムの流れ込みが弱く、$n$ が開いていてカリウムの流れ出しが強い状態です。
# どちらも発火を妨げ、門が元に戻るにつれて発火しやすくなります。
#
# 間隔が 20 ms 前後では、静止時より弱いパルスでも発火します。
# 門が元の値を少し行き過ぎてから戻るため、一時的に発火しやすくなるからです。
#
# LIFモデルでは、不応期も人の手で決めた値でした。ここでは、門の動きの結果として現れています。
#
# ### 6.2 チャネルを止める
#
# 特定のチャネルだけを止める薬物があります。
# フグ毒のテトロドトキシン（tetrodotoxin、TTX）はナトリウムのチャネルを、
# テトラエチルアンモニウム（tetraethylammonium、TEA）はカリウムのチャネルをふさぎます。
# 最大コンダクタンスを0にして、完全に止めた場合を計算します。

# %%
conditions = {
    "Normal": p,
    "No Na": replace(p, g_na=0),
    "No K": replace(p, g_k=0),
}
current = pulse(10, onset=10, width=1, duration=30, dt=dt)
t = np.arange(len(current) + 1) * dt

fig, axes = plt.subplots(1, 3, figsize=(9, 3), sharex=True, sharey=True)
for ax, (name, params) in zip(axes, conditions.items()):
    v = simulate_hh(current, dt, params)[0]
    ax.axvspan(10, 11, color="#e7e7e7", lw=0)
    ax.plot(t, v, color=INK)
    ax.set_title(name)
    ax.set_xlabel("Time (ms)")
    print(f"{name}: 最大 {v.max():.1f} mV、時刻 30 ms で {v[-1]:.1f} mV")
axes[0].set_ylabel("V (mV)")
fig.tight_layout()
plt.show()

# %% [markdown]
# 灰色の帯は、パルスを与えた期間です。
#
# - **ナトリウムを止めた場合**: 膜電位は少し上がるだけで、スパイクは生じません。立ち上がりにはナトリウムが必要です。
# - **カリウムを止めた場合**: パルスを与える前にひとりでに発火し、約 +49 mV まで上がります。
#   その後はゆっくり下がり、0 mV 付近で止まったまま戻りません。
#   カリウムは、スパイクを終わらせるだけでなく、静止膜電位を保つ役割も担っています。
#
# これは、カリウムの通り道をすべてなくした極端な場合です。
# 実際のTEAは一部のカリウムのチャネルを残すため、主な効果はスパイクの幅が延びることです。

# %% [markdown]
# ## 7. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **抑制の後の発火**: −5 μA/cm² の電流を 20 ms 流してから止めてください。
#    膜電位を下げる入力だけで発火するでしょうか。そのとき、門 $h$ と $n$ はどう変化していますか。
# 2. **パルスの長さと強さ**: パルスの長さを 0.2、0.5、1、2 ms に変え、発火に必要な強さを調べてください。
#    「強さ × 長さ」は一定に近いでしょうか。01の「積分」と結びつけて考えてください。
# 3. **温度の影響**: 門の開閉は、温度が10 °C上がるごとに約3倍速くなります。
#    速さ $\alpha$ と $\beta$ をどちらも3倍にすると、スパイクの幅と高さはどう変わるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `pulse(-5, onset=10, width=20, duration=60, dt=dt)` を使います。止めた直後の $h$ と $n$ を、静止時の値と比べてください。
# 2. 5.2節のコードで `width` と `amps` の範囲を変えます。0.2 ms では 40 μA/cm² 程度まで調べてください。
# 3. `rates` の戻り値を `return 3 * alpha, 3 * beta` に変えて、4節のスパイクを描き直します。
#    試した後は元に戻してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **スパイクはどう生まれるのか。**
# ナトリウムとカリウムのチャネルが、膜電位に応じて異なる速さで開閉することから生まれます。
#
# - すばやく開くナトリウムのチャネルが、正のフィードバックで膜電位を急に上げます。
# - 遅れて起こるナトリウムの不活性化とカリウムの活性化が、膜電位を下げます。
# - しきい値と不応期は、規則として加えなくても、門の動きから現れます。
#
# このモデルは変数が4つあり、なぜ発火の境目が生じるのかを直接は見通せません。
# 03のFitzHugh-Nagumoモデルでは、変数を2つに減らし、発火の有無を平面上の図で調べます。
#
# ### 参考文献
#
# - Hodgkin and Huxley, "A quantitative description of membrane current and its application to conduction
#   and excitation in nerve", *The Journal of Physiology*, 117(4), 1952
# - Gerstner et al., *Neuronal Dynamics*,
#   [2.1 Equilibrium potential](https://neuronaldynamics.epfl.ch/online/Ch2.S1.html)、
#   [2.2 Hodgkin-Huxley Model](https://neuronaldynamics.epfl.ch/online/Ch2.S2.html)、
#   [2.3 The Zoo of Ion Channels](https://neuronaldynamics.epfl.ch/online/Ch2.S3.html)
# - Dayan and Abbott, *Theoretical Neuroscience*, Chapter 5
