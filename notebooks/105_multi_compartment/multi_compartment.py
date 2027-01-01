# %% [markdown]
# # 105 マルチコンパートメントモデル
#
# **問い: 樹状突起の形と入力の位置は、発火にどう影響するか**
#
# 101から104では、ニューロン（neuron）を1つの点とみなし、膜電位（membrane potential）はどこでも同じとしました。
# 実際のニューロンには、細胞体（soma）から長く伸びる樹状突起（dendrite）があり、入力の多くはそこに届きます。
#
# ### なぜ形を考えるのか
#
# 点のモデルでは、どのシナプス（synapse）に届いた入力も、大きさが同じなら同じ効果を持ちます。
# 形を考えると、次の2つの違いが生じます。
#
# - **位置による違い**: 細胞体から遠い入力ほど、細胞体に届くまでに小さくなり、遅くなる。
# - **組み合わせによる違い**: 同じ数の入力でも、1か所に集まるか、広く分かれて届くかで、合計の効果が変わる。
#
# 実際に、大脳皮質（cerebral cortex）の錐体細胞（pyramidal cell）で細胞体と樹状突起の電位を同時に記録すると、2点の間で大きな減衰（attenuation）が見られます（StuartとSpruston、1998）。
#
# この回では、樹状突起を短い区画に分けるマルチコンパートメントモデル（multi-compartment model）を作り、この2つを調べます。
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
# ### 形と電気的な性質
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 区画 | compartment | | 電位がどこでも同じとみなす、短い部分 |
# | ケーブル方程式 | cable equation | | 細長い突起の電位が、時間と位置によってどう変わるかを表す式 |
# | 比膜抵抗 | specific membrane resistance | $R_m$ | 膜の面積あたりの抵抗。大きいほど、膜から電流が漏れにくい |
# | 比膜容量 | specific membrane capacitance | $C_m$ | 膜の面積あたりの容量 |
# | 軸方向抵抗率 | axial resistivity | $R_a$ | 突起の中を、長さの方向に流れる電流に対する抵抗率 |
# | 膜時定数 | membrane time constant | $\tau$ | 電位が変化する速さの目安。$\tau = R_m C_m$ |
# | 長さ定数 | length constant | $\lambda$ | 電位が位置とともに減衰する距離の目安 |
#
# ### 入力と反応
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | EPSP | excitatory postsynaptic potential（興奮性シナプス後電位） | | 興奮性の入力によって生じる、電位の一時的な上昇 |
# | コンダクタンス | conductance | $g$ | 電流の流れやすさ。抵抗の逆数 |
# | 反転電位 | reversal potential | $E_{syn}$ | シナプスの電流の向きが変わる電位。興奮性では 0 mV とする |
# | 静止膜電位 | resting membrane potential | $E_L$ | 入力がないときの電位 |
# | しきい値 | threshold | $V_{th}$ | 細胞体の電位がこの値に達すると、発火（firing）したとみなす |
# | 発火率 | firing rate | | 1秒あたりの発火の回数。単位は Hz |

# %% [markdown]
# ## 2. 直感的な説明
#
# 樹状突起の途中に電流が入ると、電流は2つの経路に分かれます。
#
# - 突起の中を、長さの方向に流れて、隣の部分の電位を変える。
# - 膜を通って、外へ漏れる。
#
# 漏れた分だけ、遠くに届く電流は減ります。そのため、電位は入力の位置から離れるほど小さくなります。
# 膜の容量を充電する時間もかかるので、遠くの電位はゆっくり変化します。
#
# 突起が太いと、中を流れやすくなり、電位は遠くまで届きます。一方で、膜の面積も増えるので、同じ電流による電位の変化は小さくなります。
#
# もう1つ大切なのは、シナプスの電流が、その場所の電位で決まることです。
# 入力が1か所に集まると、その場所の電位が反転電位に近づき、入力が増えても電流が増えにくくなります。これを飽和（saturation）と呼びます。
# 入力が広く分かれていれば、それぞれの場所の電位は上がりすぎず、飽和は起こりにくくなります。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 区画の式
#
# 直径 $d$ の突起を、長さ $\Delta x$ の区画に分けます。区画 $i$ に出入りする電流のつり合いから、次の式が得られます。
#
# $$
# C_i \frac{dV_i}{dt} = -g_{L,i} (V_i - E_L) + g_a (V_{i-1} - V_i) + g_a (V_{i+1} - V_i) + g_i (E_{syn} - V_i)
# $$
#
# 右辺は順に、膜からの漏れ、両隣の区画から流れ込む電流、シナプスの電流です。係数は、区画の形で決まります。
#
# $$
# C_i = C_m \pi d \Delta x, \qquad
# g_{L,i} = \frac{\pi d \Delta x}{R_m}, \qquad
# g_a = \frac{\pi d^2 / 4}{R_a \Delta x}
# $$
#
# 膜の面積は直径に比例し、断面積は直径の2乗に比例します。この違いのため、太さによって減衰が変わります。
#
# ### 3.2 ケーブル方程式
#
# シナプスがない部分の式を $g_{L,i}$ で割り、$\Delta x$ を0に近づけると、両隣との差は2階の微分になります。
#
# $$
# \tau \frac{\partial V}{\partial t} = \lambda^2 \frac{\partial^2 V}{\partial x^2} - (V - E_L), \qquad
# \tau = R_m C_m, \qquad
# \lambda = \sqrt{\frac{d R_m}{4 R_a}}
# $$
#
# 長さ定数は、直径の平方根に比例します。直径を4倍にすると、2倍遠くまで届きます。
#
# ### 3.3 一定の電流による電位の減衰
#
# 時間がたって電位が変わらなくなると、左辺は0です。静止膜電位からの変化を $v(x) = V(x) - E_L$ とすると、$\lambda^2 v'' = v$ となります。
# 細胞体を $x = 0$、突起の先端を $x = L$ とし、先端からは電流が流れ出ないとします。
#
# **細胞体から樹状突起へ**: 細胞体に電流を与えると、先端で $v' = 0$ なので、次のように減衰します。
#
# $$
# \frac{v(x)}{v(0)} = \frac{\cosh((L - x) / \lambda)}{\cosh(L / \lambda)}
# $$
#
# **樹状突起から細胞体へ**: 位置 $x$ に電流を与えると、細胞体に届いた電流は、細胞体の膜のコンダクタンス $G_s$ を通って漏れます。
# 突起の中を細胞体に向かって流れる電流は $\frac{\pi d^2}{4 R_a} v'$ です。$x = 0$ でこれが $G_s v(0)$ に等しいとすると、次の式が得られます。
#
# $$
# \frac{v(0)}{v(x)} = \frac{1}{\cosh(x / \lambda) + \rho \sinh(x / \lambda)}, \qquad
# \rho = G_s \frac{4 R_a \lambda}{\pi d^2}
# $$
#
# $\rho$ は、細胞体の膜が、突起に比べてどれだけ電流を漏らしやすいかを表します。
# $\rho$ が大きいほど、樹状突起から細胞体への減衰は大きくなり、逆向きの減衰を上回ります。

# %% [markdown]
# ## 4. 実装
#
# この回で使うモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     input["興奮性の入力<br>（時刻は指定か乱数）"] -->|"選んだ区画へ"| dk(["区画 k"])
#     soma(["細胞体の区画"]) <--> d1(["区画 1"])
#     d1 <-->|"…"| dk
#     dk <-->|"…"| dn(["区画 40"])
#     soma --> spike["発火"]
# ```
#
# 丸い箱は電位を計算する区画、四角い箱は入力と出力です。両向きの矢印は、隣の区画との間を流れる電流です。「…」の部分にも区画が並びます。
# 入力を送るニューロンは計算しません。
#
# 長さ 800 µm の樹状突起を1本だけ区画に分けます。ほかの樹状突起は区画に分けず、その膜の面積を、細胞体の区画に含めます。
# パラメータは、仕組みを見やすくするために選んだ値で、特定のニューロンに合わせたものではありません。
#
# 細胞体の区画と区画1の中央は、半区画分しか離れていないので、この間の結合だけは $2 g_a$ とします。
#
# 隣の区画との電流は、短い区画ではとても速く変化します。101のオイラー法（Euler method）では、安定に計算するために時間刻みを細かくする必要があります。
# ここでは、漏れと隣との電流を、次の時刻の電位で計算する陰解法（implicit method）を使います。シナプスの電流だけは、今の時刻の電位で計算します。
#
# $$
# \left( \frac{C}{\Delta t} + G \right) V^{new} = \frac{C}{\Delta t} V + g_L E_L + g (E_{syn} - V)
# $$
#
# $G$ は、漏れと隣との結合をまとめた行列です。左辺の行列は変わらないので、逆行列を1回だけ求めて使います。
#
# 単位は、長さが µm、時間が ms、電位が mV、コンダクタンスが nS、容量が pF、電流が pA です。グラフ内の文字は英語にしています。

# %%
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()

R_M = 2e6  # 比膜抵抗 [MΩ・µm²]（20 kΩ・cm²）
C_M = 0.01  # 比膜容量 [pF/µm²]（1 µF/cm²）
R_A = 1.5  # 軸方向抵抗率 [MΩ・µm]（150 Ω・cm）
SOMA_AREA = 10000.0  # 細胞体と、ほかの樹状突起の膜の面積 [µm²]
E_L, E_SYN, V_TH = -65.0, 0.0, -50.0  # [mV]
TAU_SYN = 5.0  # シナプスのコンダクタンスの時定数 [ms]
G_SYN = 0.5  # 1つの入力によるコンダクタンスの増分 [nS]
T_REF = 2.0  # 不応期 [ms]
DT = 0.1  # [ms]


@dataclass(frozen=True)
class Neuron:
    """細胞体の区画（番号0）と、1本の樹状突起を分けた区画（番号1以降）。"""

    diameter: float = 2.0  # 樹状突起の直径 [µm]
    length: float = 800.0  # 樹状突起の長さ [µm]
    n: int = 40  # 樹状突起の区画の数

    @property
    def dx(self):
        return self.length / self.n

    @property
    def x(self):
        """細胞体から、各区画の中央までの距離 [µm]。"""
        return np.append(0, (np.arange(self.n) + 0.5) * self.dx)

    @property
    def area(self):
        """各区画の膜の面積 [µm²]。"""
        return np.append(SOMA_AREA, np.full(self.n, np.pi * self.diameter * self.dx))

    @property
    def length_constant(self):
        return np.sqrt(self.diameter * R_M / (4 * R_A))

    def conductance_matrix(self):
        """漏れと、隣の区画との結合をまとめた行列 G [nS]。"""
        g_a = 1000 * np.pi * self.diameter**2 / 4 / (R_A * self.dx)
        link = np.full(self.n, g_a)
        link[0] = 2 * g_a  # 細胞体と区画1の中央は、半区画分だけ離れている
        out = np.append(link, 0) + np.append(0, link)  # 各区画から隣へ流れ出る分
        leak = 1000 * self.area / R_M
        return np.diag(leak + out) - np.diag(link, 1) - np.diag(link, -1)


# %% [markdown]
# 細胞体か樹状突起に一定の電流を与え、電位の減衰を3.3節の式と比べます。直径は 1、2、4 µm の3通りです。

# %%
diameters = [1.0, 2.0, 4.0]
shades = [0.35, 0.65, 1.0]

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6), sharey=True, layout="constrained")
for d, alpha in zip(diameters, shades):
    neuron = Neuron(diameter=d)
    x, lam = neuron.x, neuron.length_constant
    # resistance[i, j] は、区画 j に 1 pA を与えたときの、区画 i の電位の変化 [mV]
    resistance = np.linalg.inv(neuron.conductance_matrix())
    from_soma = resistance[:, 0] / resistance[0, 0]
    to_soma = resistance[0] / np.diag(resistance)

    rho = (SOMA_AREA / R_M) * 4 * R_A * lam / (np.pi * d**2)
    theory_from = np.cosh((neuron.length - x) / lam) / np.cosh(neuron.length / lam)
    theory_to = 1 / (np.cosh(x / lam) + rho * np.sinh(x / lam))
    assert np.abs(from_soma - theory_from).max() < 0.005
    assert np.abs(to_soma - theory_to).max() < 0.005

    for ax, color, theory, simulated in [
        (axes[0], BLUE, theory_from, from_soma),
        (axes[1], ORANGE, theory_to, to_soma),
    ]:
        ax.plot(x, theory, color=color, alpha=alpha, label=f"{d:.0f} µm")
        ax.plot(x[::5], simulated[::5], "o", color=color, alpha=alpha, ms=5)
    print(
        f"直径 {d:.0f} µm: 長さ定数 {lam:.0f} µm、"
        f"先端まで届く割合 {from_soma[-1]:.2f}、先端から届く割合 {to_soma[-1]:.2f}"
    )
axes[0].set_title("Soma → dendrite")
axes[1].set_title("Dendrite → soma")
axes[0].set_ylabel("Fraction of voltage reached")
axes[0].set_ylim(0, 1.05)
for ax in axes:
    ax.set_xlabel("Distance from soma (µm)")
    ax.legend(title="Diameter", fontsize=9)
plt.show()

# %% [markdown]
# 線は3.3節の式、点は区画に分けた計算で、よく一致します。横軸は、左の図では電位を測る位置、右の図では電流を与える位置です。
#
# - 突起が細いほど、減衰が大きい。
# - 同じ2点の間でも、樹状突起から細胞体への減衰のほうが大きい。このモデルでは、細胞体の区画の膜が広く、届いた電流の多くがそこから漏れるためである。
#
# 次に、シナプス入力による電位の変化を計算する関数を作ります。複数の条件をまとめて計算します。
#
# 細胞体の電位がしきい値に達したら、発火とみなして細胞体の電位だけを静止膜電位に戻し、不応期（refractory period）の間そのままにします。
# 樹状突起の電位は戻しません。スパイク（spike）の波形と、スパイクが樹状突起へ戻る伝わり方も計算しません。


# %%
def simulate(neuron, arrivals, site, v_th=np.inf):
    """シナプス入力を与え、電位、発火の回数、シナプスが運ぶ電荷を求める。

    arrivals は、区画に届く入力の数を表す（時刻、条件、区画）の配列。
    返すのは、細胞体の電位、区画 site の電位（site は条件ごとの番号）、発火の回数、
    シナプスから流れ込んだ電荷の合計 [pC]。
    """
    conductance = neuron.conductance_matrix()
    capacitance = C_M * neuron.area / DT
    step = np.linalg.inv(np.diag(capacitance) + conductance)
    leak_current = 1000 * neuron.area / R_M * E_L

    n_steps, n_conditions, _ = arrivals.shape
    rows = np.arange(n_conditions)
    v = np.full(arrivals.shape[1:], E_L)
    g = np.zeros_like(v)
    refractory = np.zeros(n_conditions, dtype=int)  # 不応期の残りのステップ数
    count = np.zeros(n_conditions, dtype=int)
    charge = np.zeros(n_conditions)
    v_soma, v_site = np.empty((2, n_steps, n_conditions))
    for k, arrival in enumerate(arrivals):
        g = g * np.exp(-DT / TAU_SYN) + G_SYN * arrival
        # step は対称なので、各条件の行に右から掛けてよい
        current = g * (E_SYN - v)
        v = (capacitance * v + leak_current + current) @ step
        charge += current.sum(axis=1) * DT / 1000
        v[refractory > 0, 0] = E_L
        refractory -= 1
        fired = v[:, 0] >= v_th
        v[fired, 0] = E_L
        refractory[fired] = round(T_REF / DT)
        count += fired
        v_soma[k], v_site[k] = v[:, 0], v[rows, site]
    return v_soma, v_site, count, charge


def pulse(neuron, counts, duration=100.0):
    """時刻0に1回だけ届く入力を作る。counts は（条件、区画）ごとの入力の数。"""
    arrivals = np.zeros((round(duration / DT), *np.shape(counts)))
    arrivals[0] = counts
    return arrivals


# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 入力の位置を変える
#
# 直径 2 µm の樹状突起で、細胞体に近い位置、中ほど、先端の近くに、同じ大きさの入力を1つずつ与えます。

# %%
neuron = Neuron()
sites = np.array([2, 20, 38])
one_each = np.eye(neuron.n + 1)
v_soma, v_site, _, _ = simulate(neuron, pulse(neuron, one_each[sites]), sites)
time = (np.arange(len(v_soma)) + 1) * DT

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4), layout="constrained")
for k, (site, alpha) in enumerate(zip(sites, shades)):
    label = f"{neuron.x[site]:.0f} µm"
    axes[0].plot(time, v_site[:, k] - E_L, color=ORANGE, alpha=alpha, label=label)
    axes[1].plot(time, v_soma[:, k] - E_L, color=BLUE, alpha=alpha, label=label)
    print(
        f"入力の位置 {label}: その場所の最大 {v_site[:, k].max() - E_L:.2f} mV、"
        f"細胞体の最大 {v_soma[:, k].max() - E_L:.2f} mV（{time[v_soma[:, k].argmax()]:.0f} ms 後）"
    )
axes[0].set_title("At the input site")
axes[1].set_title("At the soma")
axes[0].set_ylabel("Depolarization (mV)")
for ax in axes:
    ax.set_xlabel("Time from input (ms)")
    ax.legend(title="Input distance", fontsize=9)
plt.show()

# %% [markdown]
# 左は入力が届いた場所のEPSP、右は細胞体のEPSPです。左右の図では、縦軸の範囲が違います。
#
# - **入力が届いた場所**: 先端に近いほど、EPSPが大きい。先端の近くでは、突起の中の電流がほぼ細胞体の側にしか流れず、広い膜を持つ細胞体からも遠いためである。
# - **細胞体**: 先端に近い入力ほど、EPSPが小さく、最大になる時刻が遅い。
#
# その場所では大きな変化でも、細胞体には小さく、ゆっくりした変化として届きます。
#
# 細胞体のEPSPは、その場所のEPSPの大きさと、細胞体まで届く割合の両方で決まります。
# 先端の近くでは、届く割合は小さくても、その場所のEPSPが大きいので、細胞体での差は、4節の割合の差ほど大きくなりません。
#
# ### 5.2 樹状突起の太さを変える
#
# 4節では、太いほど減衰が小さいことを見ました。では、太いほど、細胞体のEPSPは大きくなるでしょうか。

# %%
fig, ax = plt.subplots(figsize=(5.4, 3.6), layout="constrained")
all_sites = np.arange(1, neuron.n + 1)
peaks = {}
for d, alpha in zip(diameters, shades):
    neuron_d = Neuron(diameter=d)
    v_soma, _, _, _ = simulate(neuron_d, pulse(neuron_d, one_each[1:]), all_sites)
    peaks[d] = v_soma.max(axis=0) - E_L
    ax.plot(neuron_d.x[1:], peaks[d], color=BLUE, alpha=alpha, label=f"{d:.0f} µm")
    print(
        f"直径 {d:.0f} µm: 近い入力 {peaks[d][0]:.2f} mV、先端の入力 {peaks[d][-1]:.2f} mV"
    )
ax.set_xlabel("Input distance from soma (µm)")
ax.set_ylabel("Peak at soma (mV)")
ax.set_ylim(0, None)
ax.legend(title="Diameter", fontsize=9)
plt.show()

assert peaks[1.0][0] > peaks[2.0][0] > peaks[4.0][0]
assert peaks[1.0][-1] < 0.8 * min(peaks[2.0][-1], peaks[4.0][-1])

# %% [markdown]
# 答えは、入力の位置によって変わります。
#
# - **細胞体に近い入力**: 細い樹状突起のほうが、細胞体のEPSPが大きい。太い樹状突起は膜の面積が広く、電流が多く漏れ、充電にも多くの電流が必要になるためである。
# - **先端に近い入力**: 最も細い 1 µm では、減衰が大きいので、細胞体のEPSPが最も小さい。2 µm と 4 µm では、減衰の違いと膜の面積の違いが打ち消し合い、ほぼ同じになる。
#
# 太い樹状突起ほど、入力の位置による差が小さくなります。
#
# ### 5.3 入力を1か所に集めるか、広く分けるか
#
# 中央の区画に集めた場合と、その前後 200 µm の範囲の区画に均等に分けた場合を比べます。
# 同時に届く入力の数を増やし、細胞体の電位の最大値を求めます。発火はさせません。

# %%
half_width = 10  # 分ける範囲。中心の前後の区画の数


def spread_over(center):
    """center の前後に均等に分けるときの、各区画の割合。"""
    near = np.abs(np.arange(neuron.n + 1) - center) <= half_width
    return near / near.sum()


center = 20
numbers = np.arange(0, 61, 5)
clustered = numbers[:, None] * one_each[center]
spread = numbers[:, None] * spread_over(center)  # 1区画あたりの平均の数を与える
site = np.full(len(numbers), center)

fig, ax = plt.subplots(figsize=(5.4, 3.6), layout="constrained")
v_soma, _, _, charge_single = simulate(
    neuron, pulse(neuron, one_each[[center]]), site[:1]
)
single = v_soma.max() - E_L
ax.plot(numbers, numbers * single, color=GRAY, lw=1, ls="--", label="Linear sum")
print(f"入力1個: 電荷 {charge_single[0]:.3f} pC")
per_input = {}
for name, counts, color in [("Spread", spread, BLUE), ("Clustered", clustered, ORANGE)]:
    v_soma, _, _, charge = simulate(neuron, pulse(neuron, counts), site)
    peak = v_soma.max(axis=0) - E_L
    per_input[name] = charge[8] / numbers[8]
    ax.plot(numbers, peak, "o-", color=color, ms=4, label=name)
    print(
        f"{name}、入力{numbers[8]}個: 1個あたりの電荷 {per_input[name]:.3f} pC、"
        f"細胞体の最大 {peak[8]:.1f} mV（単純な和は {numbers[8] * single:.1f} mV）"
    )
assert per_input["Clustered"] < per_input["Spread"] < charge_single[0]
ax.set_xlabel("Number of simultaneous inputs")
ax.set_ylabel("Peak at soma (mV)")
ax.legend(fontsize=9)
plt.show()

# %% [markdown]
# 灰色の破線は、入力1つの反応を、数だけ足した値です。
#
# どちらの場合も、反応は単純な和より小さくなります。入力を1か所に集めた場合は、その差が大きくなります。
# 集めた場所の電位が反転電位に近づき、飽和が強く起こるためです。
# 1個の入力が運ぶ電荷は、1個だけ届くと 0.161 pC ですが、40個を分けると 0.099 pC、集めると 0.088 pC に減ります。
#
# ### 5.4 発火への影響
#
# 最後に、入力が不規則に届き続ける場合の発火率を求めます。入力は、1秒あたり平均1500個のポアソン過程（Poisson process）とします。
# 10 Hz で発火するニューロン150個から届く場合に相当します。入力の数は、すべての条件で同じです。

# %%
rng = np.random.default_rng(0)
duration = 5000.0  # [ms]
input_rate = 1.5  # [1/ms]
total = rng.poisson(input_rate * DT, round(duration / DT))

positions = np.arange(2, neuron.n + 1, 4)
at_one_site = total[:, None, None] * one_each[positions]

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6), sharey=True, layout="constrained")
rates = {}
for d, alpha in zip(diameters, shades):
    _, _, count, _ = simulate(Neuron(diameter=d), at_one_site, positions, V_TH)
    rates[d] = count / duration * 1000
    axes[0].plot(
        neuron.x[positions],
        rates[d],
        "o-",
        color=ORANGE,
        alpha=alpha,
        ms=4,
        label=f"{d:.0f} µm",
    )
    print(f"1か所、直径 {d:.0f} µm: {np.round(rates[d]).astype(int)} Hz")

# 範囲が樹状突起に収まる位置だけを使う
inside = (positions >= half_width) & (positions <= neuron.n - half_width)
centers = positions[inside]
distributed = np.stack([rng.multinomial(total, spread_over(c)) for c in centers], 1)
_, _, count, _ = simulate(neuron, distributed, centers, V_TH)
spread_rates = count / duration * 1000
print(f"分散、直径 2 µm: {np.round(spread_rates).astype(int)} Hz")

axes[1].plot(
    neuron.x[centers], spread_rates, "o-", color=BLUE, ms=4, label="Spread (±200 µm)"
)
axes[1].plot(
    neuron.x[centers],
    rates[2.0][inside],
    "o-",
    color=ORANGE,
    alpha=shades[1],
    ms=4,
    label="Clustered",
)
axes[0].set_title("Clustered input")
axes[0].set_xlabel("Input distance from soma (µm)")
axes[0].set_ylabel("Firing rate (Hz)")
axes[0].legend(title="Diameter", fontsize=9)
axes[1].set_title("Diameter 2 µm")
axes[1].set_xlabel("Center of input (µm)")
axes[1].legend(fontsize=9)
plt.show()

# %% [markdown]
# 左は入力を1か所に集めた場合、右は、直径 2 µm で、集めた場合と、前後 200 µm に分けた場合の比較です。
#
# - **位置**: 同じ入力でも、細胞体から遠いほど発火率が低い。直径 2 µm では、30 µm の位置で 64 Hz だが、約 500 µm より遠いと発火しない。
# - **太さ**: 細い樹状突起では、少し離れただけで発火しなくなる。太い樹状突起では、近い入力による発火率は低いが、先端に近い入力でも発火する。
#   細い樹状突起や先端の近くでは、入力が続くとその場所の電位が大きく上がる。発火しなくなるのは、減衰に加えて、飽和によって電流が減るためである。
# - **集め方**: 中心の位置が同じなら、分けたほうが発火率が高い。350 µm では、14 Hz から 22 Hz に増える。分けると、5.3節で見た飽和が弱くなるためである。
#
# ただし、この結果は、樹状突起が電流を受け身（passive）で伝えるだけのモデルのものです。
# 実際の樹状突起には、電位に応じて開くイオンチャネル（ion channel）があり、結果が変わることがあります。
# Polskyら（2004）は、ラットの大脳皮質の錐体細胞で、細い枝の近い場所に届いた2つの入力の合計が、S字形の曲線に従うことを報告しました。
# 入力がある強さを超えると、近くに集まったほうが強く働くことがあります。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **入力の順番**: 直径 2 µm の樹状突起で、区画 10、20、30 に、10 ms おきに10個ずつ入力を与えてください。
#    先端の側から順に与える場合と、細胞体の側から順に与える場合で、細胞体の電位の最大値はどう違うでしょうか。
# 2. **樹状突起の長さ**: 直径 2 µm、入力の位置 390 µm のまま、樹状突起の長さを 400、800、1600 µm と変えてください。
#    細胞体のEPSPは、どう変わるでしょうか。
# 3. **位置の影響を打ち消す**: 先端に近い 750 µm の入力を何倍に強めると、細胞体のEPSPが、30 µm の入力と同じ大きさになるでしょうか。
#    直径 1、2、4 µm で比べてください。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `arrivals` を `np.zeros((1500, 1, 41))` で作り、時刻の番号 0、100、200 に入力を入れます。
#    遠い入力ほど、細胞体で最大になる時刻が遅いことを思い出してください。3つの反応の山が重なるのは、どちらの順番でしょうか。
#    Rall（1964）は、区画に分けたモデルで、入力の位置と順番の影響を調べました。
# 2. 区画の長さを 20 µm に保つため、`Neuron(length=400, n=20)`、`Neuron()`、`Neuron(length=1600, n=80)` を使います。
#    入力は、どれも区画20に与えます。先端の側へ流れた電流がどうなるかを考えてください。
# 3. `pulse` に渡す入力の数は、整数でなくてもかまいません。`one_each[38]` を 1 倍から 5 倍まで変え、`one_each[2]` の反応と比べてください。
#    先端の近くではその場所のEPSPが大きいので、必要な倍率は、4節の届く割合の逆数より小さくなります。
#    一方、強めた入力では飽和が強くなるので、1倍のときの細胞体のEPSPの比よりは大きくなります。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **樹状突起の形と入力の位置は、発火にどう影響するか。**
# 入力が細胞体から遠いほど、発火への影響は小さくなります。樹状突起が細いほど、位置による差は大きくなります。
#
# - 電位が減衰する距離の目安は、長さ定数 $\lambda$ です。直径の平方根に比例します。
# - 細胞体の膜が広いと、樹状突起から細胞体への減衰は、逆向きの減衰より大きくなります。
# - 太い樹状突起は、遠くまで電位を伝えますが、膜の面積が広いので、近い入力の効果は小さくなります。
# - 受け身の樹状突起では、入力が1か所に集まると飽和が強く起こり、広く分かれた場合より発火率が低くなります。
#
# 位置による差は、シナプスの側で補われることもあります。
# 海馬（hippocampus）の錐体細胞では、遠いシナプスほどその場所のEPSPが大きく、細胞体でのEPSPの大きさが、シナプスの位置にほとんどよらないことが報告されています（MageeとCook、2000）。
#
# 次の303では、302の発火率モデル（firing rate model）を空間に広げ、活動のまとまりが生まれ、保たれる条件を調べます。
#
# ### 参考文献
#
# - Gerstner et al., [Neuronal Dynamics](https://neuronaldynamics.epfl.ch/online/Ch3.html), 3章
# - Rall, "Theoretical significance of dendritic trees for neuronal input-output relations",
#   *Neural Theory and Modeling*（R. F. Reiss 編）, Stanford University Press, 1964
# - Stuart and Spruston, "Determinants of voltage attenuation in neocortical pyramidal neuron dendrites",
#   *Journal of Neuroscience*, 18(10), 1998
# - Magee and Cook, "Somatic EPSP amplitude is independent of synapse location in hippocampal pyramidal neurons",
#   *Nature Neuroscience*, 3(9), 2000
# - Polsky, Mel and Schiller, "Computational subunits in thin dendrites of pyramidal cells",
#   *Nature Neuroscience*, 7(6), 2004
