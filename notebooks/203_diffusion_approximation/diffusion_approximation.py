# %% [markdown]
# # 203 拡散近似
#
# **問い: 入力の変動は、発火率と発火の不規則さをどう決めるか**
#
# 202では、興奮（excitation）と抑制（inhibition）の入力をスパイク（spike）ごとに計算し、入力の変動が不規則な発火（firing）を生むことを確かめました。
# このノートブックでは、多数のスパイクを「平均」と「変動の大きさ」の2つの数にまとめます。
# この置き換えを拡散近似（diffusion approximation）と呼びます。2つの数から、発火率と発火の不規則さを式で求められるようになります。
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
# | しきい値 | threshold | $V_{th}$ | 発火が起こる目安となる膜電位 |
# | リセット電位 | reset potential | $V_{reset}$ | 発火の直後に戻る膜電位 |
# | 膜時定数 | membrane time constant | $\tau$ | 膜電位が変化する速さの目安 |
# | 不応期 | refractory period | $t_{ref}$ | 発火の直後に、次の発火が起こらない期間 |
# | 発火率 | firing rate | $\nu$ | 1秒あたりの発火の回数。単位は Hz |
# | ISI | Interspike Interval、スパイク間隔 | | 隣り合うスパイクの時間間隔 |
# | CV | Coefficient of Variation、変動係数 | $C_V$ | ISIの標準偏差を平均で割った値。規則的なら0、ポアソン過程なら1 |
#
# **入力の表し方**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | ポアソン過程 | Poisson process | | どの瞬間も、過去と無関係に同じ確率で出来事が起こるモデル |
# | シナプス強度 | synaptic weight | $J$ | スパイクが1つ届いたときの、膜電位の変化量 |
# | 入力の平均 | mean input | $\mu$ | しきい値がない場合の、膜電位の平均 |
# | 入力の変動 | input fluctuation | $\sigma$ | しきい値がない場合の、膜電位の標準偏差 |
# | 白色雑音 | white noise | $\xi(t)$ | 平均が0で、異なる時刻の値が互いに無関係な変動 |
#
# **膜電位の分布**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 確率密度 | probability density | $P(V)$ | 膜電位が $V$ の近くにある確率を、1 mVあたりで表した値 |
# | 確率の流れ | probability flux | $S(V)$ | 膜電位が $V$ を下から上へ通る確率から、上から下へ通る確率を引いた、単位時間あたりの値 |
# | Fokker-Planck方程式 | Fokker-Planck equation | | 確率密度の時間変化を表す式 |
#
# $\mu$ と $\sigma$ は、どちらも mV で表します。
#
# **発火の起こり方**
#
# | 用語 | 英語 | 説明 |
# | --- | --- | --- |
# | 平均駆動 | mean-driven | $\mu$ がしきい値より高く、平均の入力だけで発火する状態 |
# | ゆらぎ駆動 | fluctuation-driven | $\mu$ がしきい値より低く、入力の変動によって発火する状態 |

# %% [markdown]
# ## 2. 直感的な説明
#
# 1つのスパイクが膜電位を変える量は、しきい値までの差に比べてずっと小さい値です。
# 多数のスパイクが短い時間に届くと、変化の合計は正規分布（normal distribution）に近づきます。
# 正規分布は平均と分散だけで決まるので、1つずつのスパイクの時刻を覚えておく必要はなくなります。
#
# 発火の起こり方は、$\mu$ としきい値の関係で2つに分かれます。202で見た分け方と同じです。
#
# - **平均駆動**: $\mu$ がしきい値より高い。変動がなくても発火するので、発火は規則的になる。
# - **ゆらぎ駆動**: $\mu$ がしきい値より低い。変動がなければ発火しない。
#   変動がしきい値を超えるまでの時間は毎回違うので、発火は不規則になる。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 入力を2つの数にまとめる
#
# 301と同じように、スパイクが届くと膜電位が $J$ だけ跳ぶLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルを使います。
# 202のコンダクタンス（conductance）を使うモデルより単純で、式を最後まで解けるためです。
#
# $$
# \tau \frac{dV}{dt} = -(V - E_L) + \tau J \left[ \sum_k \delta(t - t_e^k) - \sum_k \delta(t - t_i^k) \right]
# $$
#
# $\delta$ はデルタ関数（delta function）、$t_e^k$ と $t_i^k$ は、興奮性と抑制性のスパイクが届く時刻です。
# 興奮性のスパイクは合計で発火率 $R_e$、抑制性のスパイクは合計で発火率 $R_i$ のポアソン過程とします。跳びの大きさは、どちらも同じとします。
#
# 202のキャンベルの定理（Campbell's theorem）を使うと、しきい値がない場合の平均と分散が求まります。
#
# $$
# \mu = E_L + \tau J (R_e - R_i), \qquad
# \sigma^2 = \frac{\tau J^2}{2} (R_e + R_i)
# $$
#
# 平均は興奮と抑制の差で、分散は和で決まります。
#
# ### 3.2 白色雑音に置き換える
#
# 同じ $\mu$ と $\sigma$ になる、連続的な変動に置き換えます。これが拡散近似です。
#
# $$
# \tau \frac{dV}{dt} = -(V - \mu) + \sigma \sqrt{2 \tau}\, \xi(t)
# $$
#
# 302で集団に与えたノイズ（noise）も、この形でした。
# $J$ が小さく、スパイクが多いほど、元の入力に近づきます。近似が合わなくなる条件は、5.3節で調べます。
#
# ### 3.3 Fokker-Planck方程式
#
# 膜電位の動きはランダムなので、1本の軌跡の代わりに、確率密度 $P(V, t)$ を考えます。
# 短い時間 $dt$ の間に、膜電位は平均 $(\mu - V)\, dt / \tau$ だけ動き、分散 $2\sigma^2 dt / \tau$ だけ広がります。
# この2つの働きが、確率の流れ $S$ を作ります。
#
# $$
# S(V, t) = \frac{\mu - V}{\tau} P - \frac{\sigma^2}{\tau} \frac{\partial P}{\partial V}
# $$
#
# 第1項は、$\mu$ に向かう動きです。第2項は、確率密度の高いほうから低いほうへ広がる動きです。
# ある範囲の確率は、流れ込む量と流れ出る量の差だけ変わります。これを式にしたものが、Fokker-Planck方程式です。
#
# $$
# \frac{\partial P}{\partial t} = -\frac{\partial S}{\partial V}
# $$
#
# 発火は、次の2つの条件で表します。
#
# - $P(V_{th}) = 0$ とする。白色雑音による変動は、短い時間では $\mu$ に向かう動きよりずっと大きい。
#   しきい値のすぐ下まで来た膜電位は、ほぼ確実に、すぐにしきい値に届いてリセットされる。
# - しきい値を通る確率の流れが、発火率 $\nu$ になる。同じ量が、不応期の後に $V_{reset}$ から戻る。
#
# ### 3.4 膜電位の分布、発火率、CV
#
# 十分に時間がたつと、分布は変化しなくなります。このとき、確率の流れは、$V_{reset}$ と $V_{th}$ の間では $\nu$、$V_{reset}$ より下では0です。
# これを $S$ の式に入れ、$P(V_{th}) = 0$ から解くと、分布が求まります。
#
# $$
# P(V) = \frac{\sqrt{2}\, \nu \tau}{\sigma}\, e^{-y^2} \int_{\max(y,\, y_r)}^{y_{th}} e^{u^2} du,
# \qquad y = \frac{V - \mu}{\sqrt{2}\, \sigma}
# $$
#
# $y_{th}$ と $y_r$ は、$V$ に $V_{th}$ と $V_{reset}$ を入れたときの $y$ です。
#
# 残る未知数は $\nu$ です。不応期にある確率は $\nu t_{ref}$ なので、$P(V)$ の積分は $1 - \nu t_{ref}$ になります。ここから発火率が決まります。
#
# $$
# \frac{1}{\nu} = t_{ref} + \tau \sqrt{\pi} \int_{y_r}^{y_{th}} e^{u^2} \left( 1 + \mathrm{erf}(u) \right) du
# $$
#
# $\mathrm{erf}$ は誤差関数（error function）です。右辺はISIの平均で、第2項は、リセット電位から出発してしきい値に届くまでの平均時間です。
#
# 届くまでの時間の分散も、同じように積分で表せます。導出は省き、結果だけを示します。
#
# $$
# C_V^2 = 2 \pi \nu^2 \tau^2 \int_{y_r}^{y_{th}} e^{x^2} \int_{-\infty}^{x} e^{z^2} \left( 1 + \mathrm{erf}(z) \right)^2 dz\, dx
# $$
#
# どちらの式でも、入力は $\mu$ と $\sigma$ としてだけ現れます。

# %% [markdown]
# ## 4. 実装
#
# この回で比べる2つのモデルは、次のとおりです。
#
# ```mermaid
# flowchart LR
#     e["興奮性のスパイク<br>（乱数で作成）"] -->|"+J"| v1(["膜電位<br>（元の入力）"])
#     i["抑制性のスパイク<br>（乱数で作成）"] -->|"−J"| v1
#     v1 --> s1["出力のスパイク"]
#     m["一定の入力 μ"] --> v2(["膜電位<br>（拡散近似）"])
#     w["白色雑音 σ<br>（乱数で作成）"] --> v2
#     v2 --> s2["出力のスパイク"]
# ```
#
# 丸い箱は計算する膜電位、四角い箱は入力と出力です。矢印は、影響の向きを表します。ラベルは、スパイクが1つ届いたときの膜電位の変化です。
# 入力元のニューロンは計算せず、届くスパイクと白色雑音を乱数で作ります。
#
# 単位は ms と mV です。発火率は、計算の中では 1/ms、表示では Hz を使います。グラフ内の文字は英語にしています。
# LIFモデルのパラメータは101と同じで、静止膜電位とリセット電位は −65 mV、しきい値は −50 mV です。
#
# まず、3.4節の式を計算する関数を用意します。
# 式の $e^{u^2}$ は大きくなりすぎることがあるので、`erfcx` を使います。$e^{u^2}(1 + \mathrm{erf}(u))$ は `erfcx(-u)` に等しくなります。

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import dawsn, erfcx

from neurons.lif import LIFParams
from neurons.plotting import BLUE, GRAY, INK, ORANGE, apply_style

apply_style()
p = LIFParams()


def scaled(v, mu, sigma):
    """膜電位 [mV] を、3.4節の y に変換する。"""
    return (v - mu) / (np.sqrt(2) * sigma)


def theory_rate(mu, sigma):
    """発火率 [1/ms] を求める。"""
    y_r, y_th = scaled(p.v_reset, mu, sigma), scaled(p.v_th, mu, sigma)
    integral = quad(lambda u: erfcx(-u), y_r, y_th)[0]
    return 1 / (p.t_ref + p.tau * np.sqrt(np.pi) * integral)


def theory_cv(mu, sigma):
    """CVを求める。"""
    y_r, y_th = scaled(p.v_reset, mu, sigma), scaled(p.v_th, mu, sigma)

    def inner(x):
        return quad(lambda z: np.exp(x**2 - z**2) * erfcx(-z) ** 2, -np.inf, x)[0]

    nu = theory_rate(mu, sigma)
    return nu * p.tau * np.sqrt(2 * np.pi * quad(inner, y_r, y_th)[0])


def theory_density(v, mu, sigma):
    """不応期を除いた膜電位の確率密度 [1/mV] を求める。"""
    y, y_r, y_th = (scaled(x, mu, sigma) for x in (v, p.v_reset, p.v_th))
    lower = np.maximum(y, y_r)
    # exp(u^2) の積分は、ドーソン関数 dawsn で exp(u^2) * dawsn(u) と表せる
    integral = np.exp(y_th**2 - y**2) * dawsn(y_th) - np.exp(lower**2 - y**2) * dawsn(
        lower
    )
    nu = theory_rate(mu, sigma)
    return np.sqrt(2) * nu * p.tau / sigma * integral / (1 - nu * p.t_ref)


# %% [markdown]
# 次に、2つのモデルを計算する関数を用意します。どちらも、独立なニューロンをまとめて計算します。
#
# **元の入力**は、次のスパイクが届くまでの時間を乱数で決め、その間の膜電位の変化を式で求めます。
# 一定の時間刻み（time step）を使わないので、刻みによる誤差がありません。
# 膜電位の分布には、スパイクが届く直前の値を使います。ポアソン過程では、届く時刻が膜電位と無関係なので、時間で平均した分布と同じになります。
#
# **白色雑音**は、0.1 msごとに計算します。ただし、膜電位は刻みの途中でしきい値に届き、次の時刻までに下がることがあります。
# これを見落とすと発火率が低くなるので、途中で届いた確率を、刻みの両端の膜電位 $V_0$、$V_1$ から求めて補います。
# 刻みの間の変化の分散を $s^2$ とすると、この確率は $\exp\left( -2 (V_{th} - V_0)(V_{th} - V_1) / s^2 \right)$ です。


# %%
def input_rates(mu, sigma, j):
    """平均が mu、標準偏差が sigma になる、興奮と抑制のスパイクの発火率 [1/ms] を求める。"""
    difference = (mu - p.e_l) / (p.tau * j)
    total = 2 * sigma**2 / (p.tau * j**2)
    return (total + difference) / 2, (total - difference) / 2


def simulate_spikes(mu, sigma, j, duration, n, rng, every=100):
    """元の入力を受ける n 個のニューロンを、不応期を除いて平均 duration [ms] だけ計算する。

    発火時刻 [ms]、ニューロンの番号、計算した時間 [ms]、
    スパイクが every 回届くごとの時刻 [ms] と膜電位 [mV] を返す。
    """
    r_e, r_i = input_rates(mu, sigma, j)
    total = r_e + r_i
    t = np.zeros(n)
    v = np.full(n, p.v_reset)
    times, ids, t_record, v_record = [], [], [], []
    for k in range(round(duration * total)):
        wait = rng.exponential(1 / total, n)
        t += wait
        v = p.e_l + (v - p.e_l) * np.exp(-wait / p.tau)
        if k % every == 0:
            t_record.append(t.copy())
            v_record.append(v)
        v = v + np.where(rng.random(n) * total < r_e, j, -j)
        fired = np.flatnonzero(v >= p.v_th)
        if len(fired):
            times.append(t[fired])
            ids.append(fired)
            v[fired] = p.v_reset
            t[fired] += p.t_ref  # 不応期に届いたスパイクは、膜電位を変えない
    return (
        np.concatenate(times),
        np.concatenate(ids),
        t,
        np.array(t_record),
        np.array(v_record),
    )


def simulate_white(mu, sigma, duration, n, rng, every=10, dt=0.1):
    """白色雑音を受けるニューロンを、条件ごとに n 個ずつ、duration [ms] だけ計算する。

    mu と sigma には、条件を並べた配列も渡せる。返す値は simulate_spikes と同じ。
    不応期と、発火した時刻の膜電位は NaN とする。
    """
    mu, sigma = (np.repeat(x, n) for x in np.broadcast_arrays(mu, sigma))
    decay = np.exp(-dt / p.tau)
    step_sd = sigma * np.sqrt(1 - decay**2)
    n_ref = round(p.t_ref / dt)
    v = np.full(len(mu), p.v_reset)
    refractory = np.zeros(len(mu), dtype=int)
    times, ids, t_record, v_record = [], [], [], []
    for k in range(round(duration / dt)):
        active = refractory == 0
        new = mu + (v - mu) * decay + step_sd * rng.standard_normal(len(mu))
        distance = (p.v_th - v) * np.maximum(p.v_th - new, 0)
        # new がしきい値以上なら確率は1、そうでなければ途中で届いた確率
        crossed = rng.random(len(mu)) < np.exp(-2 * distance / step_sd**2)
        fired = np.flatnonzero(active & crossed)
        v = np.where(active, new, p.v_reset)
        refractory[~active] -= 1
        if len(fired):
            times.append(np.full(len(fired), (k + 1) * dt))
            ids.append(fired)
            v[fired] = p.v_reset
            refractory[fired] = n_ref
        if k % every == 0:
            t_record.append(np.full(len(mu), (k + 1) * dt))
            v_record.append(np.where(active & ~crossed, v, np.nan))
    return (
        np.concatenate(times),
        np.concatenate(ids),
        np.full(len(mu), duration),
        np.array(t_record),
        np.array(v_record),
    )


def intervals(times, ids):
    """ニューロンごとのISIを求め、1つの配列にまとめて返す。"""
    order = np.lexsort((times, ids))
    same_neuron = np.diff(ids[order]) == 0
    return np.diff(times[order])[same_neuron]


# %% [markdown]
# ゆらぎ駆動の条件（$\mu$ = −55 mV、$\sigma$ = 3 mV）で、1つのニューロンの膜電位を比べます。シナプス強度は $J$ = 0.3 mV とします。

# %%
rng = np.random.default_rng(0)
j = 0.3
mu, sigma = -55.0, 3.0
r_e, r_i = input_rates(mu, sigma, j)
print(f"届くスパイク: 興奮性 {r_e:.1f} 回/ms、抑制性 {r_i:.1f} 回/ms")

traces = {
    "Spike input": simulate_spikes(mu, sigma, j, 400, 1, rng, every=1),
    "White noise": simulate_white(mu, sigma, 400, 1, rng, every=1),
}
fig, axes = plt.subplots(
    2, 1, figsize=(7, 3.8), sharex=True, sharey=True, layout="constrained"
)
for ax, (name, (times, _, _, t, v)) in zip(axes, traces.items()):
    ax.plot(t[:, 0], v[:, 0], color=BLUE, lw=0.9)
    ax.vlines(times, p.v_th, -42, color=BLUE, lw=1.2)
    ax.axhline(p.v_th, color=GRAY, lw=1, ls="--")
    ax.axhline(mu, color=ORANGE, lw=1, ls="--")
    ax.set_title(name)
    ax.set_ylabel("V (mV)")
axes[-1].set_xlim(0, 400)
axes[-1].set_xlabel("Time (ms)")
plt.show()

# %% [markdown]
# 灰色の破線はしきい値、オレンジの破線は $\mu$、しきい値から上に伸びる縦線は発火時刻の目印です。
# 下の段で線が途切れている部分は不応期です。
# 乱数が違うので、2つの軌跡は一致しません。比べるのは、分布や発火率のような統計です。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 元の入力、白色雑音、理論値は一致するか
#
# $\sigma$ を 3 mV にそろえ、平均駆動（$\mu$ = −45 mV）とゆらぎ駆動（$\mu$ = −55 mV）で、膜電位の分布を比べます。

# %%
conditions = {"Mean-driven": -45.0, "Fluctuation-driven": -55.0}
edges = np.arange(-70, -49.9, 0.5)
v_line = np.linspace(-70, p.v_th, 400)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True, layout="constrained")
for ax, (name, mu) in zip(axes, conditions.items()):
    spike_result = simulate_spikes(mu, sigma, j, 4000, 200, rng)
    white_result = simulate_white(mu, sigma, 4000, 200, rng)
    ax.hist(
        spike_result[4].ravel(),
        bins=edges,
        density=True,
        color="#84b9f3",
        label="Spike input",
    )
    v = white_result[4][~np.isnan(white_result[4])]
    density = np.histogram(v, bins=edges, density=True)[0]
    ax.plot(
        (edges[:-1] + edges[1:]) / 2,
        density,
        "o",
        color=ORANGE,
        ms=4,
        label="White noise",
    )
    ax.plot(
        v_line, theory_density(v_line, mu, sigma), color=INK, lw=1.5, label="Theory"
    )
    ax.axvline(p.v_th, color=GRAY, lw=1, ls="--")
    ax.set_title(f"{name} (μ = {mu:.0f} mV)")
    ax.set_xlabel("V (mV)")
    ax.set_xticks(range(-70, -49, 5))

    expected = 1000 * theory_rate(mu, sigma), theory_cv(mu, sigma)
    print(f"μ = {mu:.0f} mV、理論値: 発火率 {expected[0]:.1f} Hz、CV {expected[1]:.2f}")
    for label, result in [("元の入力", spike_result), ("白色雑音", white_result)]:
        times, ids, elapsed = result[:3]
        isi = intervals(times, ids)
        rate, c_v = 1000 * len(times) / elapsed.sum(), isi.std() / isi.mean()
        print(f"  {label}: 発火率 {rate:.1f} Hz、CV {c_v:.2f}")
        assert abs(rate / expected[0] - 1) < 0.06
        assert abs(c_v - expected[1]) < 0.03
axes[0].set_ylabel("Probability density (1/mV)")
axes[0].legend(fontsize=9, loc="upper left")
plt.show()

# %% [markdown]
# 分布、発火率、CVのどれも、元の入力、白色雑音、理論値でほぼ一致します。
# 1ミリ秒に約20回届くスパイクを、2つの数にまとめても、結果はほとんど変わりません。
#
# 分布の形は、発火の起こり方を表します。
#
# - **平均駆動**: 膜電位は、変動しながらもリセット電位からしきい値へ向かって上がるので、分布は広い範囲に広がる。
#   $\mu$ に近づくほど上がり方が遅くなるので、しきい値寄りで高くなる。
# - **ゆらぎ駆動**: 膜電位は $\mu$ の近くで上下している時間が長く、分布は $\mu$ の近くで高くなる。
#   しきい値の近くには、まれにしか来ない。
#
# 理論値の確率密度は、3.3節の条件のとおり、しきい値で0になります。
# 元の入力では跳びの大きさが有限なので、0にはならず、小さな値が残ります。
#
# ### 5.2 平均と変動は、発火率とCVをどう決めるか
#
# 白色雑音のモデルで、$\mu$ と $\sigma$ を変えます。点はシミュレーション、線は理論値です。
# 元の入力が3.1節のどの $R_e$、$R_i$ であっても、$J$ が小さければ、結果はこの2つの数で決まります。

# %%
mus = np.arange(-65, -34.9, 2.5)
sigmas = [1.0, 3.0, 5.0]
colors = [GRAY, BLUE, ORANGE]
# 膜電位は使わないので、every を大きくして記録を省く
n = 40
duration = 6000.0
mu_grid, sigma_grid = (x.ravel() for x in np.meshgrid(mus, sigmas))
times, ids, *_ = simulate_white(mu_grid, sigma_grid, duration, n, rng, every=10**9)
counts = np.bincount(ids // n, minlength=len(mu_grid))
rates = 1000 * counts / (n * duration)
cvs = np.full(len(mu_grid), np.nan)
for c in np.flatnonzero(rates > 10):  # 発火が少ない条件では、CVを正しく測れない
    chosen = ids // n == c
    isi = intervals(times[chosen], ids[chosen])
    cvs[c] = isi.std() / isi.mean()

expected_rates = np.array(
    [1000 * theory_rate(m, s) for m, s in zip(mu_grid, sigma_grid)]
)
expected_cvs = np.array([theory_cv(m, s) for m, s in zip(mu_grid, sigma_grid)])
assert np.abs(rates - expected_rates).max() < 1.5
assert np.nanmax(np.abs(cvs - expected_cvs)) < 0.05

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6), sharex=True, layout="constrained")
mu_line = np.linspace(-65, -35, 41)
for s, color in zip(sigmas, colors):
    chosen = sigma_grid == s
    axes[0].plot(mus, rates[chosen], "o", color=color, ms=5)
    axes[0].plot(
        mu_line,
        [1000 * theory_rate(m, s) for m in mu_line],
        color=color,
        lw=1.5,
        label=f"σ = {s:.0f} mV",
    )
    axes[1].plot(mus, cvs[chosen], "o", color=color, ms=5)
    axes[1].plot(mu_line, [theory_cv(m, s) for m in mu_line], color=color, lw=1.5)
for ax in axes:
    ax.axvline(p.v_th, color=GRAY, lw=1, ls="--")
    ax.set_xlabel("Mean input μ (mV)")
axes[0].set_ylabel("Firing rate (Hz)")
axes[0].legend(fontsize=9)
axes[1].set_ylabel("CV")
axes[1].set_ylim(0, 1.05)
plt.show()

for m in (-55.0, -45.0):
    values = "、".join(f"{1000 * theory_rate(m, s):.1f}" for s in sigmas)
    print(f"μ = {m:.0f} mV の発火率（σ = 1、3、5 mV）: {values} Hz")

# %% [markdown]
# 縦の破線はしきい値です。発火が少ない条件ではCVを正しく測れないので、CVの点は、発火率が 10 Hz を超えた条件だけに描きました。
#
# **発火率**は、$\mu$ と $\sigma$ のどちらを上げても増えます。ただし、変動の影響の大きさは、$\mu$ によって違います。
#
# - $\mu$ がしきい値より低い場合: 発火するかどうかを変動が決める。$\mu$ = −55 mV では、$\sigma$ を 1 mV から 5 mV に上げると、
#   発火率はほぼ 0 Hz から約 27 Hz に増える。
# - $\mu$ がしきい値より高い場合: 変動がなくても発火するので、影響は小さい。$\mu$ = −45 mV では、約 64 Hz から約 74 Hz に増えるだけである。
#
# **CV**は、$\mu$ が低いほど1に近づきます。発火がまれになると、前の発火からの時間と関係なく起こるようになり、ポアソン過程に似てくるためです。
# 変動の影響は、しきい値の上と下で逆になります。
#
# - しきい値より高い場合: 変動が大きいほど、CVも大きい。規則的な発火の時刻がばらつくためである。
# - しきい値より十分に低い場合: 変動が大きいほど、CVは小さい。発火がまれではなくなるためである。
#
# 発火率が違うままでは、CVの違いが発火率によるものかもしれません。
# そこで、発火率が 40 Hz になる $\mu$ を理論値から求め、変動が小さい場合と大きい場合を比べます。

# %%
target = 40.0  # [Hz]


def excess_rate(mu, sigma):
    """発火率の理論値と target の差 [Hz] を求める。"""
    return 1000 * theory_rate(mu, sigma) - target


fig, axes = plt.subplots(
    1, 2, figsize=(9, 3.2), sharex=True, sharey=True, layout="constrained"
)
matched = {}
for ax, s in zip(axes, [1.0, 5.0]):
    mu = brentq(excess_rate, -65, -45, args=(s,))
    times, ids, *_ = simulate_white(mu, s, 3000, 200, rng, every=10**9)
    isi = intervals(times, ids)
    matched[s] = isi.std() / isi.mean()
    rate = 1000 * len(times) / (200 * 3000)
    assert abs(rate / target - 1) < 0.05
    ax.hist(isi, bins=np.arange(0, 101, 4), density=True, color=BLUE, ec="white")
    ax.set_title(f"μ = {mu:.1f} mV, σ = {s:.0f} mV: CV = {matched[s]:.2f}")
    ax.set_xlabel("ISI (ms)")
    print(f"σ = {s:.0f} mV: μ = {mu:.1f} mV、発火率 {rate:.1f} Hz、CV {matched[s]:.2f}")
axes[0].set_ylabel("Probability density (1/ms)")
plt.show()

assert matched[5.0] > matched[1.0] + 0.3

# %% [markdown]
# 発火率は同じでも、平均駆動（左）ではISIが狭い範囲に集まり、ゆらぎ駆動（右）では広くばらつきます。
# CVを決めるのは発火率だけではなく、**その発火率が平均と変動のどちらから生まれたか**です。
#
# ### 5.3 拡散近似はどこで合わなくなるか
#
# $\mu$ と $\sigma$ を保ったまま、シナプス強度 $J$ を大きくします。同じ分散を、少数の大きな跳びで作ることになります。
# 理論値は $J$ によらないので、元の入力の発火率との比が1から離れるほど、近似が合っていません。

# %%
fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
ratios = {}
# 発火が少ない条件では、ニューロンを増やしてスパイク数を確保する
for mu, duration, n, color in [(-55.0, 4000, 200, BLUE), (-60.0, 4000, 1000, ORANGE)]:
    largest = 2 * sigma**2 / (mu - p.e_l)  # 抑制性のスパイクが0になる J
    js = np.linspace(0.3, largest, 6)
    expected = 1000 * theory_rate(mu, sigma)
    ratio = []
    for j_large in js:
        times, _, elapsed, *_ = simulate_spikes(mu, sigma, j_large, duration, n, rng)
        ratio.append(1000 * len(times) / elapsed.sum() / expected)
    ratios[mu] = np.array(ratio)
    ax.plot(js, ratio, "o-", color=color, ms=5, label=f"μ = {mu:.0f} mV")
    print(f"μ = {mu:.0f} mV、理論値 {expected:.2f} Hz")
    for j_large, x in zip(js, ratio):
        print(f"  J = {j_large:.2f} mV: 発火率は理論値の {x:.2f} 倍")
ax.axhline(1, color=GRAY, lw=1, ls="--")
ax.set_ylim(0, None)
ax.set_xlabel("Synaptic weight J (mV)")
ax.set_ylabel("Rate / diffusion theory")
ax.legend()
plt.show()

assert np.abs(ratios[-55.0] - 1).max() < 0.12
assert abs(ratios[-60.0][0] - 1) < 0.12
assert ratios[-60.0][-1] > 4

# %% [markdown]
# 発火率への影響は、$\mu$ としきい値の距離で大きく違います。
#
# - **$\mu$ = −55 mV**: $J$ を 1.8 mV まで大きくしても、ずれは1割以内に収まる。
# - **$\mu$ = −60 mV**: $J$ が 1 mV ほどになると理論値より高くなり、3.6 mV では約5倍になる。
#
# $J$ を大きくすると、$\mu$ を保つために、興奮性のスパイクの割合が増えます。
# 大きな上向きの跳びが多くなるので、膜電位の分布は正規分布からずれ、高いほうに長く伸びます。
# $\mu$ がしきい値から遠いと、発火は分布の端で決まるので、この違いが発火率に大きく現れます。
#
# $J$ が 0.3 mV のときは、どちらの条件でも理論値より1割以内の範囲で低くなりました。
# 元の入力では膜電位が $J$ ずつ跳ぶので、しきい値のすぐ手前まで来ても届かないことがあるためです。この差は、$J$ を小さくするほど縮まります。
#
# つまり、**拡散近似は、1つのスパイクによる変化が小さいほどよく合います**。
# $\mu$ がしきい値から遠く、発火がまれな場合ほど、変化がより小さくなければ合いません。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **釣り合った入力の追加**: $\mu$ = −55 mV、$\sigma$ = 3 mV、$J$ = 0.3 mV の条件に、興奮と抑制のスパイクを、1 msあたり10回ずつ加えてください。
#    $\mu$ は変わりません。発火率とCVはどう変わるでしょうか。
# 2. **時間刻みによる誤差**: `simulate_white` から、刻みの途中でしきい値に届いた確率を補う計算を外してください。
#    $\mu$ = −55 mV、$\sigma$ = 3 mV で、`dt` が 0.1 ms と 0.01 ms の場合の発火率を、理論値と比べてください。
# 3. **リセット電位とCV**: リセット電位を −65 mV から −52 mV に上げてください。
#    $\mu$ = −55 mV、$\sigma$ = 5 mV のとき、CVは1を超えるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. 3.1節の式で新しい $\sigma$ を求め、`theory_rate` と `theory_cv` に入れます。`theory_rate` の単位は 1/ms です。
# 2. `crossed` を `new >= p.v_th` に置き換えます。0.01 msの計算には、1分ほどかかることがあります。
#    どちらの方向にずれるか、刻みを細かくするとずれがどう変わるかに注目してください。
# 3. `from dataclasses import replace` を実行し、`p = replace(p, v_reset=-52.0)` とします。
#    リセットされた直後の膜電位が、しきい値と $\mu$ のどちらに近いかを考えてください。
#
# 試した後は、変更を元に戻してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **入力の変動は、発火率と発火の不規則さをどう決めるか。**
# 平均の入力がしきい値より低いときは、変動が発火を起こし、発火率を大きく左右します。このとき、発火は不規則になります。
# 平均の入力がしきい値より高いときは、変動は発火率をあまり変えず、発火の時刻をばらつかせます。
#
# - 多数の小さなスパイクの入力は、平均 $\mu$ と変動 $\sigma$ の2つの数にまとめられます。
# - Fokker-Planck方程式を使うと、膜電位の分布、発火率、CVを、シミュレーションなしで求められます。
# - 1つのスパイクによる変化が大きく、平均の入力がしきい値から遠いと、拡散近似は発火率を低く見積もります。
#
# この回のモデルでは、スパイクが届くと膜電位がすぐに跳びます。
# 202のように入力が時間をかけて減る場合は、異なる時刻の変動が無関係ではなくなるので、白色雑音への置き換えにも誤差が生じます。
#
# 次の205では、直前の活動によって、シナプス（synapse）が伝える強さが一時的に変わる短期可塑性（short-term plasticity）を扱います。
#
# ### 参考文献
#
# - Gerstner et al., *Neuronal Dynamics*,
#   [8.2 Stochastic spike arrival](https://neuronaldynamics.epfl.ch/online/Ch8.S2.html)、
#   [8.4 Diffusion limit and Fokker-Planck equation](https://neuronaldynamics.epfl.ch/online/Ch8.S4.html)、
#   [13.4 Networks of leaky integrate-and-fire neurons](https://neuronaldynamics.epfl.ch/online/Ch13.S4.html)
# - Siegert, "On the first passage time probability problem", *Physical Review*, 81(4), 1951
# - Stein, "A theoretical analysis of neuronal variability", *Biophysical Journal*, 5(2), 1965
# - Brunel, "Dynamics of sparsely connected networks of excitatory and inhibitory spiking neurons",
#   *Journal of Computational Neuroscience*, 8(3), 2000
# - Richardson and Swarbrick, "Firing-rate response of a neuron receiving excitatory and inhibitory synaptic shot noise",
#   *Physical Review Letters*, 105(17), 2010
