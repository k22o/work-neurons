# %% [markdown]
# # 103 FitzHugh-Nagumoモデル
#
# **問い: 発火の有無は何で決まるのか**
#
# 102のHodgkin-Huxleyモデルでは、刺激がある強さを超えると発火（firing）しました。
# また、一定の電流を強めると、発火率（firing rate）が0から約 55 Hz へ急に跳びました。
# しかし、変数が4つあるため、なぜそうなるのかを直接は見通せませんでした。
# このノートブックでは、変数を2つに減らし、発火するかどうかを平面上の図で読み取ります。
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
# | 膜電位 | membrane potential | $v$ | 細胞の内側の電位。この回では、単位のない値に置き換えて扱う |
# | 回復変数 | recovery variable | $w$ | 膜電位を遅れて引き戻す働きをまとめた変数 |
# | スパイク | spike | | 膜電位が急に上がり、すぐに戻る変化 |
# | しきい値 | threshold | | 発火するかどうかの境目 |
# | 発火率 | firing rate | | 決まった時間あたりの発火の回数 |
#
# **図の読み方**
#
# | 用語 | 英語 | 説明 |
# | --- | --- | --- |
# | 相平面 | phase plane | 2つの変数を横軸と縦軸にとった平面。1つの点が、ある瞬間の状態を表す |
# | 軌道 | trajectory | 状態が時間とともに相平面上を動いた跡 |
# | ヌルクライン | nullcline | 片方の変数の変化が0になる点を結んだ線。式を解かなくても、状態が進む向きの大枠と固定点の位置が分かり、発火の有無の理由を図から説明できる |
# | 固定点 | fixed point | 2本のヌルクラインの交点。どちらの変数も変化しない状態 |
# | 安定 | stable | 固定点などから少しずれても、元に戻る性質。戻らずに離れる場合は不安定（unstable）と呼ぶ |
# | リミットサイクル | limit cycle | 周りの軌道が引き寄せられる、閉じた軌道。繰り返しの発火に対応する |
# | 分岐 | bifurcation | パラメータを少し変えたときに、固定点の安定性や個数などが質的に変わること |
# | ホップ分岐 | Hopf bifurcation | 固定点の安定性が変わり、その周りに振動が現れる分岐 |
#
# **興奮性の分類**
#
# 一定の電流を強めたときの、発火の始まり方による分類です。
# Hodgkinが1948年に、カニの神経の軸索（axon）を使った実験から提案しました。実際のニューロンにも、それぞれの例があります。
#
# | 用語 | 英語 | 発火の始まり方 | 実際のニューロンの例 |
# | --- | --- | --- | --- |
# | クラス1の興奮性 | class 1 excitability | 発火率が、ほぼ0から連続的に増える | 海馬（hippocampus）の錐体細胞（pyramidal cell） |
# | クラス2の興奮性 | class 2 excitability | 発火率が、0から急に跳ぶ | ヤリイカの巨大軸索、大脳皮質（cerebral cortex）の速く発火する抑制性ニューロン（inhibitory neuron） |
# | クラス3の興奮性 | class 3 excitability | 電流を流し続けても、始めに1回程度しか発火しない | 脊髄（spinal cord）の一部のニューロン |
#
# この分類は、細胞の種類だけでは決まりません。同じニューロンでも、置かれた条件によってクラスが変わることがあります。
# たとえば海馬の錐体細胞は、生体内に近い条件ではクラス2になるという報告があります。
# この回では、クラス1とクラス2の違いを5.3節で調べます。

# %% [markdown]
# ## 2. 直感的な説明
#
# 102のスパイクは、速さの違う2つの働きから生まれました。
#
# - **速い働き**: 膜電位が上がるとナトリウムのイオンチャネル（ion channel）が開き、膜電位をさらに上げる。
# - **遅い働き**: ナトリウムの不活性化（inactivation）とカリウムの活性化（activation）が遅れて進み、膜電位を下げる。
#
# そこで、速い働きを膜電位 $v$ に、遅い働きを回復変数 $w$ にまとめます。
# 変数が2つなら、状態を平面上の1点で表せます。
# 平面のどの場所でも、次に進む向きは式から決まります。
#
# 平面の中には、状態が変化せず、止まったままになる点があります。これが固定点です。
# 固定点には、次の2種類があります。
#
# - **安定な固定点**: 少しずれても元に戻る。ニューロンの静止状態に当たる。
# - **不安定な固定点**: 少しずれると離れていく。わずかな揺れは常にあるので、状態はとどまれない。
#
# この見方では、発火についての問いを次のように言い換えられます。
#
# | 発火についての問い | 相平面での問い |
# | --- | --- |
# | 静止し続けるか | 安定な固定点にとどまるか |
# | 1回だけ発火するか | 遠回りをしてから、固定点に戻るか |
# | 発火し続けるか | リミットサイクルを回り続けるか |

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 4変数から2変数へ
#
# Hodgkin-Huxleyモデルの変数は、膜電位 $V$ と、門の状態を表すゲート変数（gating variable）$m$、$h$、$n$ の4つでした。次の2つの性質を使うと、変数を減らせます。
#
# - $m$ は他の門よりずっと速く変わる。そのため、常にそのときの膜電位に応じた目標値にあるとみなせる。
# - $h$ と $n$ は同じくらいの速さで変わり、$h$ が下がるときは $n$ が上がる。そのため、1つの変数にまとめられる。
#
# 残るのは、膜電位と、遅い変数1つです。
# FitzHughと南雲らは、この2変数の動きを、さらに簡単な式で表しました。
#
# $$
# \frac{dv}{dt} = v - \frac{v^3}{3} - w + I, \qquad
# \frac{dw}{dt} = \varepsilon (v + a - b w)
# $$
#
# $I$ は入力電流（input current）です。$\varepsilon$ は $w$ の変化の速さで、1よりずっと小さい値にします。
# $a = 0.7$、$b = 0.8$、$\varepsilon = 0.08$ がよく使われます。
#
# $v$ の式の $v - v^3/3$ は、102の正のフィードバック（positive feedback）を表します。
# $v$ が0の近くなら、$v$ が増えるほど増える速さも上がります。$v$ が大きく離れると、$-v^3/3$ が引き戻します。
#
# ### 3.2 ヌルクライン
#
# $dv/dt = 0$ と $dw/dt = 0$ を、それぞれ $w$ について解きます。
#
# $$
# v \text{ のヌルクライン: } w = v - \frac{v^3}{3} + I, \qquad
# w \text{ のヌルクライン: } w = \frac{v + a}{b}
# $$
#
# 前者はN字形の曲線、後者は直線です。電流 $I$ を増やすと、N字形の曲線だけが上に動きます。
#
# $v$ は、曲線より下では増え、上では減ります。$w$ は、直線の右側では増え、左側では減ります。
# $\varepsilon$ が小さいので、曲線から離れた場所では、状態はほぼ真横に速く動きます。
#
# ### 3.3 固定点の安定性
#
# 固定点 $(v^*, w^*)$ から少しずれたときの動きは、式を1次の項だけで近似したヤコビ行列（Jacobian matrix）で決まります。
#
# $$
# J = \begin{pmatrix} 1 - v^{*2} & -1 \\ \varepsilon & -\varepsilon b \end{pmatrix}
# $$
#
# 2変数の場合、$\det J > 0$ かつ $\mathrm{tr} J < 0$ なら固定点は安定です。
# $b < 1$ のとき $\det J = \varepsilon \left[ 1 - b (1 - v^{*2}) \right]$ は常に正なので、安定かどうかは $\mathrm{tr} J$ の符号だけで決まります。
#
# $$
# \mathrm{tr} J = 1 - v^{*2} - \varepsilon b < 0 \quad \Longleftrightarrow \quad |v^*| > \sqrt{1 - \varepsilon b}
# $$
#
# つまり、固定点が曲線の左右の下り坂にあれば安定で、中央の上り坂にあればほぼ不安定です。
# 境目では、らせんを描いて固定点に近づく動きが、離れる動きに変わります。これがホップ分岐です。
#
# 固定点では $w^* = (v^* + a)/b$ なので、$dv/dt = 0$ に代入すると、分岐が起こる電流が求まります。
#
# $$
# I = \frac{v^* + a}{b} - v^* + \frac{v^{*3}}{3}, \qquad v^* = \pm \sqrt{1 - \varepsilon b}
# $$

# %% [markdown]
# ## 4. 実装
#
# この回で使うモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     input["入力電流 I"] --> v(["膜電位 v（速い）"])
#     v -->|"0の近くでは自分を増やす"| v
#     v -->|"増やす"| w(["回復変数 w（遅い）"])
#     w -->|"引き戻す"| v
# ```
#
# 丸い箱は計算する2つの変数、四角い箱は入力です。矢印は、変化の速さへの影響を表します。
# 計算するニューロンは1個です。リセットの規則はなく、スパイクは2つの変数のやり取りから生じます。
#
# このモデルの変数、時間、電流には単位がありません。グラフ内の文字は英語にしています。
#
# 5.3節で別のモデルとも比べるので、変化率を返す関数を差し替えられるようにします。

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from neurons.plotting import BLUE, GRAY, INK, ORANGE, apply_style
from neurons.spikes import spike_times

apply_style()

A, B, EPS = 0.7, 0.8, 0.08
dt = 0.02


def fhn(v, w, current):
    """FitzHugh-Nagumoモデルの dv/dt と dw/dt を返す。"""
    return v - v**3 / 3 - w + current, EPS * (v + A - B * w)


def v_nullcline(v, current):
    """dv/dt = 0 となる w を返す。"""
    return v - v**3 / 3 + current


def w_nullcline(v):
    """dw/dt = 0 となる w を返す。"""
    return (v + A) / B


def fixed_point(current):
    """2本のヌルクラインの交点 (v, w) を求める。b < 1 なら交点は1つだけ。"""
    v = brentq(lambda v: v_nullcline(v, current) - w_nullcline(v), -5, 5)
    return v, w_nullcline(v)


def simulate(model, current, start, duration, dt=dt):
    """一定の電流のもとで、オイラー法で解く。

    current、または start の v と w を配列にすると、複数の条件を同時に計算する。
    各時刻の v と w を返す。
    """
    v, w, current = np.broadcast_arrays(*start, current)
    n_steps = round(duration / dt)
    vs, ws = np.empty((2, n_steps + 1, *v.shape))
    vs[0], ws[0] = v, w
    for k in range(n_steps):
        dv, dw = model(vs[k], ws[k], current)
        vs[k + 1] = vs[k] + dt * dv
        ws[k + 1] = ws[k] + dt * dw
    return vs, ws


rest = fixed_point(0.0)

# SciPyの solve_ivp で高精度に求めた、繰り返しの発火の時刻と比べる
t = np.arange(round(200 / dt) + 1) * dt
reference = solve_ivp(
    lambda _, y: fhn(*y, 0.6), (0, 200), rest, t_eval=t, rtol=1e-9, atol=1e-9
).y[0]
v, _ = simulate(fhn, 0.6, rest, 200)
assert np.abs(spike_times(v, dt) - spike_times(reference, dt)).max() < 0.2


# %% [markdown]
# 入力がない場合（$I = 0$）の相平面を描きます。
# 灰色の矢印は、各場所で状態が進む向きを表します。


# %%
def draw_phase_plane(ax, current):
    """ヌルクライン、固定点、進む向きを描く。"""
    v_line = np.linspace(-2.5, 2.5, 200)
    v_grid, w_grid = np.meshgrid(np.linspace(-2.4, 2.4, 13), np.linspace(-1, 2.6, 10))
    dv, dw = fhn(v_grid, w_grid, current)
    speed = np.hypot(dv, dw)
    ax.quiver(v_grid, w_grid, dv / speed, dw / speed, color="#c2c2c2", scale=28)
    ax.plot(v_line, v_nullcline(v_line, current), color=ORANGE, label="dv/dt = 0")
    ax.plot(v_line, w_nullcline(v_line), color=GRAY, label="dw/dt = 0")
    v_fixed, w_fixed = fixed_point(current)
    stable = abs(v_fixed) > np.sqrt(1 - EPS * B)
    ax.plot(v_fixed, w_fixed, "o", ms=8, color=INK, mfc=INK if stable else "white")
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-1.2, 2.8)
    ax.set_xlabel("v")


fig, ax = plt.subplots(figsize=(6, 4.2), layout="constrained")
draw_phase_plane(ax, 0.0)
ax.set_ylabel("w")
ax.legend(loc="upper left")
plt.show()

print(f"固定点: v = {rest[0]:.2f}、w = {rest[1]:.2f}")

# %% [markdown]
# 黒い点が固定点で、静止状態に当たります。
#
# 矢印は、ほとんどの場所でほぼ真横を向いています。$v$ が $w$ よりずっと速く変わるためです。
# 向きは、N字形の曲線を境に入れ替わります。曲線より下では右へ、上では左へ進みます。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 短い刺激で発火するかどうか
#
# 静止状態から、膜電位だけを瞬間的に $\Delta v$ 上げます。
# ごく短い電流パルスを与えることに当たります。相平面では、状態が右へ真横に移ります。

# %%
shown = [0.4, 0.55, 0.6, 0.9]
kicks = np.arange(0.3, 1.0, 0.005)
colors = [GRAY, INK, "#84b9f3", "#0f4a96"]

fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), layout="constrained")
draw_phase_plane(axes[0], 0.0)
axes[0].set_ylabel("w")
for kick, color in zip(shown, colors):
    v, w = simulate(fhn, 0.0, (rest[0] + kick, rest[1]), 50)
    axes[0].plot(v, w, color=color, lw=1.8)
    axes[1].plot(np.arange(len(v)) * dt, v, color=color, label=f"{kick:g}")
axes[1].set_xlabel("Time")
axes[1].set_ylabel("v")
axes[1].legend(title="Δv", fontsize=9)

peaks = simulate(fhn, 0.0, (rest[0] + kicks, rest[1]), 50)[0].max(axis=0)
axes[2].plot(kicks, peaks, "o", color=BLUE, ms=3)
axes[2].set_xlabel("Δv")
axes[2].set_ylabel("Peak of v")
plt.show()

threshold = kicks[peaks > 0].min()
print(f"発火に必要な Δv: 約 {threshold:.2f}")
assert peaks[kicks < threshold - 0.03].max() < -0.4
assert peaks[kicks > threshold + 0.03].min() > 1.6

# %% [markdown]
# $\Delta v$ が約 0.56 を超えると、膜電位の最大値が急に上がります。102で見た全か無かの法則（all-or-none law）に当たります。
#
# 発火の有無を分けるのは、**N字形の曲線の、中央の上り坂を越えるかどうか**です。
#
# - 上り坂より左側では $v$ が減り、そのまま固定点に戻る。
# - 上り坂を越えて右側に出ると $v$ が増え、右の下り坂まで一気に進む。
#
# ただし、移った直後に越えていても、進む間に $w$ が増えて曲線の上側に出ると、途中で引き返します。
# そのため、実際の境目は上り坂より少し右にあります。
#
# つまり、しきい値は1つの膜電位の値ではありません。**そのときの $w$ によっても変わる、相平面上の境目**です。
# 発火の直後は $w$ が大きいので、境目を越えるには、より大きな刺激が必要です。102の相対不応期（relative refractory period）は、このように説明できます。
#
# ### 5.2 一定の電流を流すと、固定点の安定性が変わる
#
# 静止状態から始め、強さの異なる一定の電流を流します。白い点は、不安定な固定点を表します。

# %%
currents = [0.2, 0.6, 1.6]
fig, axes = plt.subplots(
    2, 3, figsize=(10, 5.4), height_ratios=[1.7, 1], sharey="row", layout="constrained"
)
for (top, bottom), current in zip(axes.T, currents):
    v, w = simulate(fhn, current, rest, 200)
    draw_phase_plane(top, current)
    top.plot(v, w, color=BLUE, lw=1.3)
    top.set_title(f"I = {current}")
    bottom.plot(np.arange(len(v)) * dt, v, color=BLUE, lw=1.5)
    bottom.set_xlabel("Time")
axes[0, 0].set_ylabel("w")
axes[1, 0].set_ylabel("v")
plt.show()

# %% [markdown]
# 電流を増やすと、N字形の曲線が上に動き、固定点は右へ移ります。
#
# - **$I = 0.2$**: 固定点は左の下り坂にあり、安定です。電流を急に流し始めたので1回だけ発火しますが、その後は落ち着きます。
# - **$I = 0.6$**: 固定点は中央の上り坂にあり、不安定です。状態は落ち着く場所がなく、リミットサイクルを回り続けます。
# - **$I = 1.6$**: 固定点は右の下り坂に移り、再び安定になります。膜電位は高いまま止まり、繰り返しの発火は起こりません。
#   これを脱分極ブロック（depolarization block）と呼びます。
#
# 電流が強いほどよく発火するとは限らないことも、図から読み取れます。
#
# 電流を細かく変え、膜電位の振れ幅を調べます。静止状態から始めて十分に時間がたった後の、最大値と最小値を描きます。

# %%
sweep = np.arange(0, 1.8, 0.02)
v_sweep, _ = simulate(fhn, sweep, rest, 600)
late = v_sweep[round(300 / dt) :]
v_edge = np.sqrt(1 - EPS * B)
hopf = [w_nullcline(v) - v_nullcline(v, 0) for v in (-v_edge, v_edge)]
v_fixed = np.array([fixed_point(current)[0] for current in sweep])
is_stable = np.abs(v_fixed) > v_edge

fig, ax = plt.subplots(figsize=(6.5, 3.6), layout="constrained")
ax.plot(sweep, late.max(axis=0), ".", color=BLUE, label="Max and min of v")
ax.plot(sweep, late.min(axis=0), ".", color=BLUE)
ax.plot(sweep, np.where(is_stable, v_fixed, np.nan), color=INK, label="Stable")
ax.plot(
    sweep, np.where(is_stable, np.nan, v_fixed), color=INK, ls=":", label="Unstable"
)
for current in hopf:
    ax.axvline(current, color=GRAY, lw=1, ls="--")
ax.set_xlabel("Input current I")
ax.set_ylabel("v")
ax.legend(fontsize=9, loc="lower right")
plt.show()

oscillating = np.ptp(late, axis=0) > 1
print(f"3.3節の式で求めた分岐の電流: {hopf[0]:.3f} と {hopf[1]:.3f}")
print(
    f"発火が続いた範囲: {sweep[oscillating][0]:.2f} から {sweep[oscillating][-1]:.2f}"
)
assert abs(sweep[oscillating][0] - hopf[0]) < 0.03
assert abs(sweep[oscillating][-1] - hopf[1]) < 0.03

# 分岐の手前の狭い範囲では、始める状態によって結果が変わる
v_near, w_near = fixed_point(0.328)
v_both, _ = simulate(fhn, 0.328, (np.array([v_near + 0.01, 2.0]), w_near), 1000)
swing = np.ptp(v_both[round(800 / dt) :], axis=0)
print(f"I = 0.328 での振れ幅: 固定点の近くから {swing[0]:.2f}、遠くから {swing[1]:.2f}")
assert swing[0] < 0.1 and swing[1] > 3

# %% [markdown]
# 黒い線は固定点、縦の破線は3.3節の式で求めたホップ分岐の電流です。
# 発火が続く範囲は、固定点が不安定になる範囲とほぼ一致します。
#
# 振れ幅は、分岐で0から少しずつ大きくなるのではなく、急に大きくなります。
# 分岐のわずかに手前では、安定な固定点とリミットサイクルが両方あるためです。
# この範囲の $I = 0.328$ では、固定点の近くから始めると静止し、遠くから始めると発火し続けます。
# **電流が同じでも、それまでの状態によって発火の有無が変わる**ことがあるわけです。
#
# ### 5.3 発火の始まり方は、2つに分かれる
#
# 102では、発火の始まり方に、クラス1とクラス2の2つの型があることを見ました。
#
# - **クラス1の興奮性**: いくらでも低い発火率で発火できる。101のLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルが当てはまる。
# - **クラス2の興奮性**: 発火率が0から急に跳ぶ。Hodgkin-Huxleyモデルが当てはまる。
#
# この違いは、固定点がどのように安定でなくなるかで説明できます。
# 比較のため、$w$ のヌルクラインを直線からS字形の曲線に変えたモデルを用意します。
#
# $$
# \frac{dw}{dt} = \varepsilon \left[ 1 + \tanh\left( \frac{v}{0.2} \right) - w \right]
# $$
#
# 膜電位が低いうちは回復変数がほとんど働かず、ある高さを超えると急に働くという形です。$v$ の式は変えません。


# %%
def s_shaped(v, w, current):
    """w のヌルクラインをS字形にしたモデルの、dv/dt と dw/dt を返す。"""
    return v - v**3 / 3 - w + current, EPS * (1 + np.tanh(v / 0.2) - w)


def steady_rate(v, dt):
    """後半の発火率（周期の逆数）を返す。発火が続かなければ 0 とする。"""
    spikes = spike_times(v, dt)
    spikes = spikes[spikes > len(v) * dt / 2]
    return 1 / np.diff(spikes).mean() if len(spikes) > 1 else 0.0


# 発火が始まる電流は、直線では3.3節のホップ分岐、S字形では2本のヌルクラインが離れる 2/3
models = {
    "Linear: class 2": (fhn, w_nullcline, hopf[0], [0.2, 0.45]),
    "S-shaped: class 1": (s_shaped, lambda v: 1 + np.tanh(v / 0.2), 2 / 3, [0.5, 0.75]),
}
distance = np.concatenate([[-0.05, -0.03], np.geomspace(0.001, 0.15, 14)])
v_line = np.linspace(-2.2, 2.2, 400)

fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), layout="constrained")
onset_rate = {}
for ax, (name, (model, nullcline, onset, pair)) in zip(axes, models.items()):
    for current, ls in zip(pair, ["--", "-"]):
        ax.plot(
            v_line,
            v_nullcline(v_line, current),
            color=ORANGE,
            ls=ls,
            label=f"I = {current}",
        )
    ax.plot(v_line, nullcline(v_line), color=GRAY)
    ax.set_title(name)
    ax.set_xlabel("v")
    ax.set_ylabel("w")
    ax.set_ylim(-0.8, 2.4)
    ax.legend(fontsize=9)

    v, _ = simulate(model, onset + distance, (-1.2, 0.0), 1500)
    rates = np.array([steady_rate(v[:, j], dt) for j in range(len(distance))])
    onset_rate[name] = rates[2]
    color = BLUE if model is fhn else ORANGE
    axes[2].plot(distance, rates, "o", color=color, ms=5, label=name)
    print(
        f"{name}: 境目のすぐ上の発火率 {rates[2]:.4f}、最も離れた条件 {rates[-1]:.4f}"
    )
axes[2].set_xlabel("I − onset")
axes[2].set_ylabel("Firing rate")
axes[2].legend(fontsize=9)
plt.show()

assert onset_rate["S-shaped: class 1"] < onset_rate["Linear: class 2"] / 3

# %% [markdown]
# 左の2つの図では、オレンジの破線が発火の始まる前、実線が始まった後の $v$ のヌルクラインです。灰色は $w$ のヌルクラインです。
#
# - **直線の場合（クラス2）**: 交点はいつも1つで、分岐しても残る。変わるのは安定性だけ。
#   分岐したときには、決まった周期で回る大きなリミットサイクルがすでにあるので、発火率は0から跳ぶ。
# - **S字形の場合（クラス1）**: 左側に2つある交点が、電流を増やすと近づき、ぶつかって消える。これを**サドルノード分岐**（saddle-node bifurcation）と呼ぶ。
#   消えた直後は、交点があった場所の近くで変化がとても遅く、軌道はそこを通り抜けるのに長い時間がかかる。そのため、発火率はほぼ0から連続的に増える。
#
# **静止状態が「不安定になる」のか「消える」のかが、発火の始まり方を分けます。**
#
# クラス1のニューロンは、電流の強さを発火率の細かな違いで表せます。
# クラス2のニューロンは、弱い入力の強さを発火率では表しにくい代わりに、特定の周期の入力に反応しやすい性質を持ちます。
#
# 102のHodgkin-Huxleyモデルも、ホップ分岐を持つクラス2です。
# ただし、安定な固定点とリミットサイクルが両方ある範囲が、このモデルよりずっと広くなっています。
# 固定点が不安定になるのは約 9.8 μA/cm² ですが、102では、それより弱い約 6 μA/cm² から発火が続きました。
# 静止状態から急に電流を流したため、固定点に落ち着かず、リミットサイクルに移ったからです。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **抑制（inhibition）の後の発火**: $I = -0.5$ の電流を十分に長く流してから、0に戻してください。
#    膜電位を下げる入力しか与えていないのに発火するのはなぜでしょうか。相平面で説明してください。
# 2. **電流を上げる速さ**: 電流を0から 0.3 まで、一気に上げた場合と、時間200をかけてゆっくり上げた場合を比べてください。
#    最後の電流は同じですが、どちらも発火するでしょうか。
# 3. **回復の速さ**: $\varepsilon$ を 0.08 から 0.5 に上げ、5.1節の右の図を描き直してください。
#    全か無かの法則は、はっきり見えるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. $I = -0.5$ での固定点を `fixed_point(-0.5)` で求め、そこから $I = 0$ で `simulate` を実行します。
#    その固定点が、$I = 0$ のN字形の曲線の左の谷（$v = -1$、$w \approx -0.67$）より上と下のどちらにあるかに注目してください。
#    その高さで右へ進むとき、行く手をさえぎる曲線はあるでしょうか。
# 2. 一気に上げる場合は `simulate(fhn, 0.3, rest, 100)` で計算できます。
#    ゆっくり上げる場合は、`simulate` を書き換え、電流をステップごとに変えます。
#    電流が動く間、状態が固定点についていけるかどうかを考えてください。
# 3. `EPS = 0.5` とし、`kicks` の上限を 2.0 に広げて、5.1節のセルを実行します。
#    しきい値の検算（`assert`）はエラーになりますが、図は描かれます。試した後は元に戻してください。
#    3.2節で述べた「ほぼ真横に速く動く」という性質が、どう変わるかを考えてください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **発火の有無は何で決まるのか。**
# 相平面の中で、状態がどこにあり、固定点が安定かどうかで決まります。
#
# - 短い刺激では、状態がN字形の曲線の中央の上り坂を越えると発火します。しきい値は、回復変数によっても変わる境目です。
# - 一定の電流では、固定点が不安定になるか消えると、発火し続けます。電流が強すぎると、固定点が再び安定になり、発火は止まります。
# - 固定点が不安定になる場合は、発火率が0から急に跳びます。固定点が消える場合は、ほぼ0から連続的に増えます。
#
# このモデルは、発火の仕組みを図で理解するためのもので、実際のニューロンの多様な発火までは表せません。
# 次の104では、同じ2変数のまま、発火のたびに状態をリセットするIzhikevichモデルを使い、さまざまな発火パターンを再現します。
#
# ### 参考文献
#
# - Hodgkin, "The local electric changes associated with repetitive action in a non-medullated axon",
#   *The Journal of Physiology*, 107(2), 1948
# - FitzHugh, "Impulses and physiological states in theoretical models of nerve membrane",
#   *Biophysical Journal*, 1(6), 1961
# - Nagumo, Arimoto and Yoshizawa, "An active pulse transmission line simulating nerve axon",
#   *Proceedings of the IRE*, 50(10), 1962
# - Rinzel and Ermentrout, "Analysis of neural excitability and oscillations",
#   in Koch and Segev (eds.), *Methods in Neuronal Modeling*, 2nd ed., MIT Press, 1998
# - Tateno, Harsch and Robinson, "Threshold firing frequency-current relationships of neurons in rat somatosensory cortex:
#   type 1 and type 2 dynamics", *Journal of Neurophysiology*, 92(4), 2004
# - Prescott, De Koninck and Sejnowski, "Biophysical basis for three distinct dynamical mechanisms of action potential
#   initiation", *PLoS Computational Biology*, 4(10), 2008
# - Prescott, Ratté, De Koninck and Sejnowski, "Pyramidal neurons switch from integrators in vitro to resonators
#   under in vivo-like conditions", *Journal of Neurophysiology*, 100(6), 2008
# - Gerstner et al., *Neuronal Dynamics*, [Chapter 4](https://neuronaldynamics.epfl.ch/online/Ch4.html)
# - Izhikevich, *Dynamical Systems in Neuroscience*, MIT Press, 2007
