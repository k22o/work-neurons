# %% [markdown]
# # 205 短期可塑性
#
# **問い: 直前の活動によって、シナプスが伝える情報はどう変わるか**
#
# 202や203では、シナプス（synapse）が1つのスパイク（spike）で伝える量を、いつも同じとしました。
# 実際には、短い間にスパイクが続くと、伝わる量は弱まったり強まったりし、休むと数百ミリ秒から数秒で元に戻ります。
# この一時的な変化を、短期可塑性（short-term plasticity）と呼びます。
#
# ### なぜ短期可塑性を考えるのか
#
# 伝わる量がいつも同じなら、受け手に届く入力は、送り手の発火率（firing rate）に比例します。シナプスは、発火率をそのまま伝えるだけです。
# 伝わる量が直前の活動で変わると、同じスパイク列でも、シナプスによって違う情報が届きます。
# たとえば、発火率が変わった直後だけを強く伝えたり、スパイクが続いたときだけを強く伝えたりできます。
#
# 実際に、大脳皮質（cerebral cortex）の1つの錐体細胞（pyramidal cell）から出た信号が、別の錐体細胞へは弱まりながら、ある介在ニューロン（interneuron）へは強まりながら伝わることが報告されています（Markramほか、1998）。
#
# ### 学習で生じる変化との違い
#
# シナプスの伝わりやすさには、学習によって生じ、長く残る変化もあります。
# この変化を表す規則には、Hebb則（Hebbian rule）やSTDP（Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性）があり、401で詳しく扱います。
# 短期可塑性とは、変化のきっかけと、続く時間が違います。
#
# | | 短期可塑性 | 学習で生じる変化（Hebb則、STDP） |
# | --- | --- | --- |
# | きっかけ | 送り手の活動だけ | 送り手と受け手の両方の活動 |
# | 続く時間 | 数百ミリ秒から数秒で元に戻る | 長く残る |
# | 役割 | 今の信号の伝え方を変える | 学習と記憶 |
#
# 2つの変化は、同じシナプスで同時に働きます。大まかには、受け手に伝わる量は、結合の強さ $w$ と、この回で扱う放出量の積で表せます。
# $w$ は学習でゆっくり変わり、放出量は直前の活動ですぐに変わります。この回では、$w$ は変わらないとし、放出量だけを調べます。
#
# ### 目次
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
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 短期抑圧 | short-term depression | | スパイクが続くと、伝わる量が一時的に減ること |
# | 短期促通 | short-term facilitation | | スパイクが続くと、伝わる量が一時的に増えること |
# | 神経伝達物質 | neurotransmitter | | シナプスで信号を伝えるために放出される物質 |
# | 資源 | resources | $x$ | すぐに放出できる神経伝達物質の割合。休んだ後は1 |
# | 利用率 | utilization | $u$ | 1つのスパイクで、残っている資源のうち放出する割合 |
# | 利用率の増分 | utilization increment | $U$ | スパイクが届いたときに $u$ が増える程度。休んだ後の最初のスパイクでは $u = U$ |
# | 回復の時定数 | recovery time constant | $\tau_d$ | 減った資源が元に戻る速さの目安 |
# | 促通の時定数 | facilitation time constant | $\tau_f$ | 増えた利用率が元に戻る速さの目安 |
# | 放出量 | release | $ux$ | 1つのスパイクで伝わる量。資源がすべて放出されると1 |
# | 発火率 | firing rate | $R$ | 送り手のニューロンの、1秒あたりの発火（firing）の回数。単位は Hz |
# | 定常状態 | steady state | | 発火率が一定の入力が続き、平均の放出量が変わらなくなった状態 |
# | ポアソン過程 | Poisson process | | どの瞬間も、過去と無関係に同じ確率でスパイクが生じるモデル |

# %% [markdown]
# ## 2. 考え方
#
# スパイクが届くと、シナプスでは次の2つが同時に起こります。
#
# - **資源 $x$ が減る**: 放出した分だけ、次のスパイクで使える神経伝達物質が少なくなる。これは短期抑圧を生む。
# - **利用率 $u$ が上がる**: シナプス前終末（presynaptic terminal）にカルシウムが残り、次のスパイクで放出されやすくなる。これは短期促通を生む。
#
# どちらが目立つかは、元に戻る速さと、最初の放出の大きさで決まります。
#
# - 1回で多く放出し、資源の回復が遅いシナプスでは、抑圧が目立つ。
# - 1回の放出が少なく、利用率が長く高いまま残るシナプスでは、促通が目立つ。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 Tsodyks-Markramモデル
#
# スパイクがない間、利用率は0へ、資源は1へ戻ります。
#
# $$
# \frac{du}{dt} = -\frac{u}{\tau_f}, \qquad
# \frac{dx}{dt} = \frac{1 - x}{\tau_d}
# $$
#
# スパイクが届くと、まず利用率が上がり、次に、その利用率で資源を放出します。
#
# $$
# u \to u + U (1 - u), \qquad
# \text{放出量} = u x, \qquad
# x \to x - u x
# $$
#
# 放出量の式では、上がった後の $u$ と、減る前の $x$ を使います。
#
# ### 3.2 定常状態の放出量
#
# 発火率 $R$ のポアソン過程の入力を多数考え、平均を求めます。$u$ と $x$ の変動が互いに無関係だと近似すると、平均の変化は次の式になります。
# $u$ はスパイクの直前の値、$u^+ = u + U(1 - u)$ は直後の値です。
#
# $$
# \frac{du}{dt} = -\frac{u}{\tau_f} + U (1 - u) R, \qquad
# \frac{dx}{dt} = \frac{1 - x}{\tau_d} - u^+ x R
# $$
#
# 左辺を0とすると、定常状態の値が求まります。
#
# $$
# u^+ = \frac{U (1 + \tau_f R)}{1 + U \tau_f R}, \qquad
# x = \frac{1}{1 + u^+ \tau_d R}
# $$
#
# 受け手に1秒あたりに伝わる量は $R u^+ x$ です。発火率が高くなると、この値は上限に近づきます。
#
# $$
# R u^+ x = \frac{u^+ R}{1 + u^+ \tau_d R} \;\to\; \frac{1}{\tau_d}
# $$
#
# 資源は時間 $\tau_d$ ほどかけて戻るので、それより速くは放出し続けられないためです。
#
# ### 3.3 抑圧と促通の境目
#
# 1つのスパイクの放出量 $u^+ x$ が発火率とともに増えるなら促通、減るなら抑圧が目立ちます。
# $u^+ x$ を $R$ で微分して0とおくと、放出量が最大になる発火率が求まります。
#
# $$
# R_{peak} = \frac{1}{\tau_f} \left( \sqrt{\frac{\tau_f (1 - U)}{\tau_d U}} - 1 \right)
# $$
#
# この値が正になるのは、$\tau_f (1 - U) > \tau_d U$ のときです。このとき、放出量は $R_{peak}$ まで増え、その後は減ります。
# 条件を満たさなければ、放出量は発火率とともに減り続けます。
#
# ### 3.4 発火率が急に変わった直後
#
# 発火率を $R_0$ から $R_1$ に急に変えます。直後は、$u^+$ と $x$ がまだ変わっていないとみなすと、伝わる量は発火率の比だけ増えます。
#
# $$
# R_1 u_0^+ x_0 = \frac{R_1}{R_0} \left( R_0 u_0^+ x_0 \right)
# $$
#
# 括弧の中は、変わる前の定常状態で伝わる量です。$R_0$ が高ければ、この値は $1 / \tau_d$ に近いので、直後の反応は約 $(R_1 / R_0) / \tau_d$ になります。
# つまり、変える前に伝わる量が上限に近いシナプスでは、反応の大きさは、発火率の差ではなく、ほぼ比で決まります。

# %% [markdown]
# ## 4. 実装
#
# この回で使うモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     s["送り手のスパイク<br>（乱数などで作成）"] -->|"上げる"| u(["利用率 u"])
#     u --> r["放出量 ux"]
#     x(["資源 x"]) --> r
#     r -->|"減らす"| x
# ```
#
# 丸い箱は計算する変数、四角い箱は入力と出力です。矢印は影響の向きを表します。
# 放出は、スパイクが届いた時刻にだけ起こります。送り手と受け手のニューロンの膜電位（membrane potential）は計算しません。
#
# 時間の単位は ms です。発火率は Hz、1秒あたりに伝わる量は 1/s で表します。グラフ内の文字は英語にしています。
# パラメータは、TsodyksとWuの解説（2013）にある、抑圧が目立つシナプスと促通が目立つシナプスの例を使います。

# %%
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()
dt = 1.0  # [ms]


@dataclass(frozen=True)
class Synapse:
    """Tsodyks-Markramモデルのパラメータ。"""

    u_inc: float  # 利用率の増分 U
    tau_f: float  # 促通の時定数 [ms]
    tau_d: float  # 回復の時定数 [ms]

    def steady_state(self, rate):
        """発火率 rate [Hz] の定常状態での、スパイク直後の利用率と、直前の資源を求める。"""
        r = rate / 1000  # [1/ms]
        u = self.u_inc * (1 + self.tau_f * r) / (1 + self.u_inc * self.tau_f * r)
        return u, 1 / (1 + u * self.tau_d * r)


synapses = {
    "Depression": Synapse(u_inc=0.45, tau_f=50.0, tau_d=750.0),
    "Facilitation": Synapse(u_inc=0.15, tau_f=750.0, tau_d=50.0),
}
colors = {"Depression": BLUE, "Facilitation": ORANGE}


def simulate(synapse, spikes):
    """スパイク列を与え、各時刻の利用率、資源、放出量を、全シナプスで平均して返す。

    spikes は（時刻、シナプス）の配列で、スパイクがあれば True とする。
    """
    u = np.zeros(spikes.shape[1])
    x = np.ones(spikes.shape[1])
    result = np.empty((len(spikes), 3))
    for k, spike in enumerate(spikes):
        u = u * np.exp(-dt / synapse.tau_f)
        x = 1 - (1 - x) * np.exp(-dt / synapse.tau_d)
        u = np.where(spike, u + synapse.u_inc * (1 - u), u)
        release = np.where(spike, u * x, 0)
        x = x - release
        result[k] = u.mean(), x.mean(), release.mean()
    return result.T


# %% [markdown]
# 20 Hz で8回のスパイクを与え、1秒休んでから、もう1回スパイクを与えます。

# %%
spike_at = np.append(100 + 50 * np.arange(8), 1450)
train = np.zeros((1700, 1), dtype=bool)
train[spike_at] = True
time = np.arange(len(train)) * dt

fig, axes = plt.subplots(
    2, 2, figsize=(9, 4.4), sharex=True, sharey="row", layout="constrained"
)
for (top, bottom), (name, synapse) in zip(axes.T, synapses.items()):
    u, x, release = simulate(synapse, train)
    top.plot(time, u, color=GRAY, lw=1.5, label="Utilization u")
    top.plot(time, x, color=colors[name], lw=1.5, label="Resources x")
    top.set_title(name)
    top.legend(fontsize=9)
    bottom.vlines(spike_at, 0, release[spike_at], color=colors[name])
    bottom.set_xlabel("Time (ms)")
    first, eighth, rested = release[spike_at[[0, 7, 8]]]
    print(
        f"{name}: 放出量 1回目 {first:.2f}、8回目 {eighth:.2f}、休んだ後 {rested:.2f}"
    )
axes[0, 0].set_ylim(0, 1.05)
axes[1, 0].set_ylabel("Release ux")
plt.show()

# %% [markdown]
# 上の段は利用率と資源、下の段はスパイクごとの放出量です。
#
# - **抑圧が目立つシナプス（左）**: 最初のスパイクで資源の半分近くを使い、次のスパイクまでに少ししか戻らない。放出量は 0.45 から 0.06 まで減る。
# - **促通が目立つシナプス（右）**: 利用率がスパイクのたびに積み重なり、放出量は 0.15 から 0.46 まで増える。
#
# 1秒休むと、放出量は元の値に近づきます。ただし、時定数が 750 ms と長いので、どちらのシナプスにも直前の活動の影響が残っています。
#
# ## 5. パラメータを変える実験
#
# ### 5.1 発火率が一定のとき、何が伝わるか
#
# ポアソン過程の入力を2000本ずつ与え、定常状態での放出量を求めます。線は3.2節の式、点はシミュレーションです。

# %%
rng = np.random.default_rng(0)
n = 2000


def poisson_spikes(rates):
    """各時刻の発火率 [Hz] から、n 本のスパイク列を作る。"""
    probability = 1 - np.exp(-np.asarray(rates) * dt / 1000)
    return rng.random((len(rates), n), dtype=np.float32) < probability[:, None]


rates = np.array([1, 2, 5, 10, 20, 40, 70, 100])
rate_line = np.linspace(0.5, 100, 400)
settled = 2500  # 定常状態になるまでのステップ数

fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), sharex=True, layout="constrained")
inputs = [poisson_spikes(np.full(settled + 1000, r)) for r in rates]
for name, synapse in synapses.items():
    color = colors[name]
    # 1ステップの平均の放出量を、1秒あたりの値に直す
    measured = np.array(
        [simulate(synapse, s)[2][settled:].mean() * 1000 / dt for s in inputs]
    )
    u, x = synapse.steady_state(rate_line)
    axes[0].plot(rate_line, u * x, color=color, label=name)
    axes[0].plot(rates, measured / rates, "o", color=color, ms=5)
    ax = axes[1] if name == "Depression" else axes[2]
    ax.plot(rate_line, rate_line * u * x, color=color)
    ax.plot(rates, measured, "o", color=color, ms=5)
    ax.axhline(1000 / synapse.tau_d, color=GRAY, lw=1, ls="--")
    ax.set_title(name)
    ax.set_ylabel("Total release (1/s)")
    ax.set_ylim(0, 1100 / synapse.tau_d)

    u, x = synapse.steady_state(rates)
    assert np.abs(measured / (rates * u * x) - 1).max() < 0.12
    print(
        f"{name}: 1秒あたりに伝わる量 20 Hz で {measured[4]:.2f}、100 Hz で {measured[-1]:.2f}"
    )
axes[0].set_ylabel("Release per spike ux")
axes[0].set_ylim(0, None)
axes[0].legend(fontsize=9)
for ax in axes:
    ax.set_xlabel("Presynaptic rate R (Hz)")
plt.show()

f = synapses["Facilitation"]
peak = (np.sqrt(f.tau_f * (1 - f.u_inc) / (f.tau_d * f.u_inc)) - 1) / f.tau_f * 1000
u, x = f.steady_state(rate_line)
assert abs(rate_line[np.argmax(u * x)] - peak) < 0.5
print(f"促通が目立つシナプスで、放出量が最大になる発火率: {peak:.1f} Hz")

# %% [markdown]
# 灰色の破線は、3.2節の上限 $1 / \tau_d$ です。中央と右の図では、縦軸の範囲が違います。
#
# 左の図は、1つのスパイクの放出量です。
#
# - **抑圧が目立つシナプス**: 発火率が高いほど減り続ける。
# - **促通が目立つシナプス**: 約 11 Hz で最大になり、その後は減る。発火率が高くなると、資源の回復が追いつかなくなるためである。
#
# 中央と右の図は、1秒あたりに伝わる量です。
#
# - **抑圧が目立つシナプス**: 20 Hz ですでに上限の約9割に達する。20 Hz と 100 Hz で、伝わる量はほとんど変わらない。
#   受け手は、約 20 Hz より高い範囲では、一定の発火率の違いを、この入力の平均からほとんど区別できない。
# - **促通が目立つシナプス**: 上限が高く、100 Hz まで増え続ける。発火率の違いが受け手に伝わる。
#
# ### 5.2 発火率が急に変わると、何が伝わるか
#
# 発火率を、10 → 20 Hz、20 → 40 Hz、40 → 80 Hz と、どれも2倍に上げます。
# 発火率の差は 10、20、40 Hz と違いますが、比は同じです。
# 最後に、抑圧が目立つシナプスで、比を3倍に変えた場合（20 → 60 Hz）も調べます。

# %%
n = 4000
steps = [(10, 20), (20, 40), (40, 80)]
before, after = 2500, 1000  # 発火率を変える前と後のステップ数
bin_steps = 10
time = (np.arange(-before, after).reshape(-1, bin_steps).mean(axis=1) + 0.5) * dt

shown = (time > -200) & (time < 800)

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6), layout="constrained")
onset = {name: [] for name in synapses}
inputs = [
    poisson_spikes(np.repeat([low, high], [before, after])) for low, high in steps
]
for ax, (name, synapse) in zip(axes, synapses.items()):
    print(name)
    for (low, high), spikes, alpha in zip(steps, inputs, [0.35, 0.65, 1.0]):
        release = simulate(synapse, spikes)[2] * 1000 / dt
        ax.plot(
            time[shown],
            release.reshape(-1, bin_steps).mean(axis=1)[shown],
            color=colors[name],
            alpha=alpha,
            lw=1.5,
            label=f"{low} → {high} Hz",
        )
        old = release[before - 1000 : before].mean()
        peak = release[before : before + 20].mean()
        new = release[-400:].mean()
        onset[name].append(peak)
        print(
            f"  {low} → {high} Hz: 変える前 {old:.2f}、直後の20 ms {peak:.2f}、落ち着いた後 {new:.2f}"
        )
    ax.set_ylim(0, None)
    ax.set_title(name)
    ax.set_xlabel("Time from step (ms)")
    ax.legend(fontsize=9)
axes[0].set_ylabel("Total release (1/s)")
plt.show()

spikes = poisson_spikes(np.repeat([20, 60], [before, after]))
release = simulate(synapses["Depression"], spikes)[2] * 1000 / dt
tripled = release[before : before + 20].mean()
print(f"Depression、20 → 60 Hz: 直後の20 ms {tripled:.2f}")

assert tripled > 1.25 * np.mean(onset["Depression"])
assert np.ptp(onset["Depression"]) / np.mean(onset["Depression"]) < 0.15
assert onset["Facilitation"][2] > 2 * onset["Facilitation"][0]

# %% [markdown]
# 横軸の0が、発火率を変えた時刻です。左右の図では、縦軸の範囲が違います。
#
# - **抑圧が目立つシナプス**: 直後に大きく増え、数百ミリ秒以内に元に近い値へ戻る。直後の 20 ms の平均は、3つの条件ともほぼ同じ約 2.1 である。
#   発火率の差は最大で4倍違うのに、反応はほとんど変わらない。一方、比を3倍にすると、約 3.1 に増える。伝わるのは、主に**発火率の比**である。
# - **促通が目立つシナプス**: 直後の大きさも、落ち着いた後の値も、発火率が高い条件ほど大きい。伝わるのは主に**発火率の高さ**である。
#
# 3.4節の式のとおり、抑圧が目立つシナプスでは、変える前に伝わる量が上限の約8割から9割5分で、発火率による違いが小さいので、直後の反応はほぼ比で決まります。
# 発火率の高い入力と低い入力が混ざっていても、同じ割合の変化には、同じ大きさの反応が生じます。
# Abbottら（1997）は、この性質を、大脳皮質で入力の大きさを調整する仕組みとして提案しました。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **最初の放出を減らす**: 抑圧が目立つシナプスの $U$ を、0.45 から 0.15 に下げてください。
#    5.1節の中央の図で、100 Hz で伝わる量と、5 Hz で伝わる量は、それぞれどう変わるでしょうか。
# 2. **発火率を下げる**: 5.2節で、発火率を半分に下げてください（20 → 10 Hz、40 → 20 Hz、80 → 40 Hz）。
#    抑圧が目立つシナプスの反応はどうなるでしょうか。
# 3. **促通が残る時間**: 4節のスパイク列で、休む時間を 100 ms、1秒、3秒と変えてください。
#    促通が目立つシナプスは、直前の活動をどのくらい長く保つでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `Synapse(u_inc=0.15, tau_f=50.0, tau_d=750.0)` の `steady_state` を使うと、式だけで求まります。
#    上限の $1 / \tau_d$ に $U$ が含まれないことに注目してください。
#    `synapses` の値を変えて全体を実行すると、5.2節の検算（`assert`）はエラーになります。
# 2. `steps` を `[(20, 10), (40, 20), (80, 40)]` に変えます。検算（`assert`）はエラーになることがあります。
#    直後に資源がどれだけ残っているかを考えてください。
# 3. `spike_at` の最後の値は、8回目のスパイクの時刻（450 ms）に休む時間を足したものです。`train` の長さも延ばします。
#    最後のスパイクの放出量を、最初のスパイクの 0.15 と比べてください。
#
# 試した後は、変更を元に戻してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **直前の活動によって、シナプスが伝える情報はどう変わるか。**
# 抑圧が目立つシナプスは発火率の変化を、促通が目立つシナプスは続いた活動と発火率の高さを、よく伝えるようになります。
#
# - 短期可塑性は、減った資源の回復と、上がった利用率の減衰という、2つの変数で表せます。
# - 抑圧が目立つと、高い発火率では、1秒あたりに伝わる量がほぼ一定になります。この範囲では、一定の発火率の違いは、ほとんど伝わりません。
# - その代わり、発火率が変わった直後には、変化の比に応じた反応が生じます。
# - 促通が目立つと、低い発火率の範囲では、スパイクが続くほど1つのスパイクで伝わる量が増えます。
#
# 促通は、活動が止まった後も1秒ほど残ります。
# 必要な情報を数秒程度の間だけ保持する働きを、ワーキングメモリ（working memory）と呼びます。
# 促通が残る性質を使えば、発火を続けなくても情報を保てるとする説があります（Mongilloほか、2008）。ワーキングメモリは、601で詳しく扱います。
#
# 第2部では、外から与えた入力に対する反応を調べました。
# 次の301からは第3部に入ります。まず、多数のニューロンを互いにつなぎ、不規則な発火が回路から自然に生じるかを調べます。
#
# ### 参考文献
#
# - Tsodyks and Wu, [Short-term synaptic plasticity](http://www.scholarpedia.org/article/Short-term_synaptic_plasticity),
#   *Scholarpedia*, 8(10), 2013
# - Tsodyks and Markram, "The neural code between neocortical pyramidal neurons depends on neurotransmitter release probability",
#   *Proceedings of the National Academy of Sciences*, 94(2), 1997
# - Tsodyks, Pawelzik and Markram, "Neural networks with dynamic synapses", *Neural Computation*, 10(4), 1998
# - Markram, Wang and Tsodyks, "Differential signaling via the same axon of neocortical pyramidal neurons",
#   *Proceedings of the National Academy of Sciences*, 95(9), 1998
# - Abbott et al., "Synaptic depression and cortical gain control", *Science*, 275(5297), 1997
# - Mongillo, Barak and Tsodyks, "Synaptic theory of working memory", *Science*, 319(5869), 2008
