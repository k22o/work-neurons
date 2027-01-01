# %% [markdown]
# # 104 Izhikevichモデル
#
# **問い: 多様な発火パターンを少ない変数で再現できるか**
#
# 実際のニューロンに同じ電流を流しても、発火（firing）の仕方は種類によって違います。
# 一定の間隔で発火するものもあれば、数発をまとめて発火しては休むものもあります。
# 102のHodgkin-Huxleyモデルでも、イオンチャネル（ion channel）を加えれば表せますが、変数が増えて計算が重くなります。
# このノートブックでは、Izhikevichモデルを使い、2つの変数と4つのパラメータだけで、さまざまな発火パターンを作り分けます。
#
# Izhikevichモデルは、**膜電位（membrane potential）と回復変数（recovery variable）の2つの式に、リセット（reset）の規則を組み合わせたモデル**です。
# スパイク（spike）の立ち上がりは式から生じ、頂点に達したら、2つの変数を決まった規則で書き換えます。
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
# | 膜電位 | membrane potential | $v$ | 細胞膜の外側を基準にした、内側の電位。単位は mV |
# | 静止膜電位 | resting membrane potential | | 入力がないときに落ち着く膜電位 |
# | 過分極 | hyperpolarization | | 膜電位が静止膜電位より下がること |
# | 回復変数 | recovery variable | $u$ | 膜電位を遅れて引き戻す働きをまとめた変数。103の $w$ に当たる |
# | スパイク | spike | | 膜電位が急に上がり、すぐに戻る変化 |
# | リセット | reset | | スパイクの頂点に達したとき、変数を決まった規則で書き換えること |
# | ISI | Interspike Interval、スパイク間隔 | | 隣り合うスパイクの時間間隔 |
# | 順応 | adaptation | | 一定の電流を流し続けると、ISIがしだいに延びること |
# | バースト | burst | | 短い間隔で続く数発のスパイク。その後にしばらく休む |
# | 固定点 | fixed point | | どの変数も変化せず、止まったままになる状態 |
#
# **発火パターン**
#
# | 略称 | 英語 | 発火の仕方 | 見られる場所の例 |
# | --- | --- | --- | --- |
# | RS | Regular Spiking、規則的発火 | 始めは速く、順応して一定の間隔になる | 大脳皮質（cerebral cortex）の興奮性ニューロン（excitatory neuron） |
# | IB | Intrinsically Bursting、内因性バースト | 始めに1回バーストし、その後は1発ずつ発火する | 大脳皮質の興奮性ニューロン |
# | CH | Chattering、チャタリング | バーストを繰り返す | 大脳皮質の興奮性ニューロン |
# | FS | Fast Spiking、高速発火 | 始めの数発で一定の間隔になり、速く発火し続ける | 大脳皮質の抑制性ニューロン（inhibitory neuron） |
# | TC | Thalamo-Cortical、視床皮質 | 過分極から解放された直後にバーストする | 視床（thalamus）から大脳皮質へ信号を送るニューロン |
#
# 発火パターンは、この5つだけではありません。大脳皮質の抑制性ニューロンだけでも、次のようなパターンが知られています。
#
# - **LTS**（Low-Threshold Spiking、低しきい値発火）: 弱い電流でも発火し、順応する。
# - **遅延発火**（delayed firing）: 電流を流してから、しばらく遅れて発火し始める。
# - **スタッタリング**（stuttering）: 速い発火のかたまりと休みを、不規則に繰り返す。
#
# 分類の数は決まっていません。注目する性質や、分ける細かさによって変わるためです。
# また、同じニューロンでも、膜電位のわずかな違いで発火パターンが変わることがあります。
# 詳しい一覧は、参考文献のPetilla Interneuron Nomenclature Group（2008）と、Izhikevich（2004）にあります。

# %% [markdown]
# ## 2. 考え方
#
# 発火パターンの違いは、主に**スパイクの後に何が起こるか**で決まります。
#
# - スパイクの後に引き戻す働きが強く残れば、次の発火まで時間がかかる。
# - 引き戻す働きがすぐに消えれば、速く発火し続けられる。
# - スパイクの後も膜電位が高いままなら、すぐに次のスパイクが出る。
#   引き戻す働きが何発分もたまって、ようやく休む。これがバーストになる。
#
# そこでこのモデルでは、スパイクの後の状態をリセットの規則で直接決めます。
#
# 101のLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルも、リセットを使いました。違いは次の2つです。
#
# - LIFは膜電位だけをリセットする。このモデルは、回復変数も変える。その影響は、次のスパイクより後まで残る。
# - LIFは、しきい値（threshold）を人の手で決める。このモデルでは、膜電位の急な立ち上がりが式から生じる。
#   リセットは、スパイクの頂点に達した後の処理に過ぎない。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 N字形の曲線の、左の谷だけを使う
#
# 103では、$v$ の変化が0になる線（ヌルクライン、nullcline）がN字形をしていました。
# 発火するかどうかは、左の谷から中央の上り坂にかけての形で決まります。右側の下り坂は、スパイクを終わらせる役割を担います。
#
# そこで、左の谷の近くだけを放物線で近似し、右側の役割はリセットに任せます。
#
# $$
# \frac{dv}{dt} = 0.04 v^2 + 5v + 140 - u + I, \qquad
# \frac{du}{dt} = a (b v - u)
# $$
#
# $$
# v \geq 30 \text{ mV なら} \quad v \to c, \quad u \to u + d
# $$
#
# 時間の単位は ms です。係数の 0.04、5、140 は、膜電位の変化が実際のニューロンに合うように選ばれた値です。
# $I$ は入力電流（input current）に当たりますが、電流の単位は持たず、膜電位を変える速さを表します。
#
# 30 mV は、発火するかどうかの境目ではなく、スパイクの頂点です。
# 膜電位が十分に高くなると、$v^2$ の項のために一気に上がるので、頂点の値を少し変えても結果はあまり変わりません。
#
# ### 3.2 4つのパラメータの意味
#
# | パラメータ | 意味 | 大きくすると |
# | --- | --- | --- |
# | $a$ | 回復変数が変化する速さ | 引き戻す働きが早く消え、速く発火できる |
# | $b$ | 回復変数が膜電位につられる強さ | 弱い電流で発火しやすくなり、過分極の影響も受けやすい |
# | $c$ | リセット後の膜電位 | スパイクの後も膜電位が高く、すぐに次のスパイクが出やすい |
# | $d$ | スパイクごとの回復変数の増加量 | 1発ごとに引き戻す働きが強まり、順応が強くなる |
#
# ### 3.3 静止状態と、発火に必要な電流
#
# 固定点では $u = bv$ なので、$dv/dt = 0$ に代入すると、$v$ の2次方程式になります。
#
# $$
# 0.04 v^2 + (5 - b) v + 140 + I = 0
# $$
#
# $b = 0.2$、$I = 0$ なら、解は −70 mV と −50 mV です。低いほうが静止膜電位です。
#
# 電流を増やすと、2つの解は近づき、判別式（discriminant）が0になるところで消えます。
#
# $$
# I = \frac{(5 - b)^2}{0.16} - 140
# $$
#
# これより強い電流では固定点がなく、ニューロンは発火し続けます。
# $b = 0.2$ では $I = 4$、$b = 0.25$ では $I \approx 1.0$ です。
#
# ただし、この回で使うパラメータはどれも $b > a$ なので、固定点は消える少し手前で不安定（unstable）になります。
# これは103で見たホップ分岐（Hopf bifurcation）で、RSでは $I \approx 3.80$、FSでは $I \approx 3.94$ で起こります。
# 静止状態から急に電流を流すと、これよりわずかに弱い電流でも発火が続くことがあります。

# %% [markdown]
# ## 4. 実装
#
# この回で使うモデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     input["入力電流 I"] --> v(["膜電位 v"])
#     v -->|"増やす（a、b）"| u(["回復変数 u"])
#     u -->|"引き戻す"| v
#     v --> check{"30 mV に<br>達したか"}
#     check -->|"はい"| spike["スパイクを記録"]
#     spike ==>|"v を c にする"| v
#     spike ==>|"u を d だけ増やす"| u
# ```
#
# 丸い箱は計算する2つの変数、四角い箱は入力と出力です。
# 実線は信号の流れと変数どうしの影響、太い矢印はリセットです。
# 膜電位だけをリセットする101のLIFと違い、回復変数も変えます。
#
# 時間の単位は ms、膜電位の単位は mV です。グラフ内の文字は英語にしています。
#
# パラメータは、Izhikevichが2003年の論文で示した値を使います。

# %%
from dataclasses import dataclass, replace

import matplotlib.pyplot as plt
import numpy as np

from neurons.plotting import BLUE, ORANGE, apply_style
from neurons.spikes import spike_times

apply_style()

V_PEAK = 30.0  # スパイクの頂点 [mV]
dt = 0.02  # [ms]


@dataclass(frozen=True)
class Izhikevich:
    """Izhikevichモデルのパラメータ。配列にすると、複数の条件を同時に計算できる。"""

    a: float
    b: float
    c: float
    d: float

    @property
    def v_rest(self):
        """入力がないときの静止膜電位 [mV]。3.3節の2次方程式の、低いほうの解。"""
        return -((5 - self.b) + np.sqrt((5 - self.b) ** 2 - 0.16 * 140)) / 0.08


CELLS = {
    "RS": Izhikevich(a=0.02, b=0.2, c=-65, d=8),
    "IB": Izhikevich(a=0.02, b=0.2, c=-55, d=4),
    "CH": Izhikevich(a=0.02, b=0.2, c=-50, d=2),
    "FS": Izhikevich(a=0.1, b=0.2, c=-65, d=2),
    "TC": Izhikevich(a=0.02, b=0.25, c=-65, d=0.05),
}


def simulate(p, current, dt=dt):
    """静止状態から始め、オイラー法で解く。current は各ステップの入力。

    各ステップの後の v と u を返す。発火したステップの v は V_PEAK、u はリセット後の値とする。
    """
    shape = np.broadcast_shapes(*(np.shape(x) for x in (p.a, p.b, p.c, p.d)))
    v = np.broadcast_to(p.v_rest, shape).copy()
    u = p.b * v
    vs, us = np.empty((2, len(current), *shape))
    for k, i in enumerate(current):
        dv = 0.04 * v**2 + 5 * v + 140 - u + i
        du = p.a * (p.b * v - u)
        v = v + dt * dv
        u = u + dt * du
        fired = v >= V_PEAK
        u = np.where(fired, u + p.d, u)
        vs[k], us[k] = np.where(fired, V_PEAK, v), u
        v = np.where(fired, p.c, v)
    return vs, us


def step(amp, onset, width, duration, dt=dt):
    """onset から width [ms] の間だけ amp になる入力を作る。"""
    t = np.arange(round(duration / dt)) * dt
    return np.where((t >= onset) & (t < onset + width), amp, 0.0)


# 時間刻みを1/4にしても、ISIがほとんど変わらないことを確かめる
isi_by_dt = []
for step_size in (dt, dt / 4):
    v, _ = simulate(CELLS["FS"], step(10, 0, 100, 100, step_size), step_size)
    isi_by_dt.append(np.diff(spike_times(v, step_size))[-1])
assert abs(isi_by_dt[0] / isi_by_dt[1] - 1) < 0.02

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 同じ電流でも、発火パターンが変わる
#
# RS、IB、CH、FSの4種類に、同じ強さの電流（$I = 10$）を流します。式は同じで、違うのは4つのパラメータだけです。

# %%
onset, duration = 50, 450
current = step(10, onset, duration, duration)
t = np.arange(len(current)) * dt

fig, axes = plt.subplots(
    4, 2, figsize=(10, 7), sharex=True, sharey="col", layout="constrained"
)
isis = {}
for (left, right), name in zip(axes, ["RS", "IB", "CH", "FS"]):
    v, u = simulate(CELLS[name], current)
    isis[name] = np.diff(spike_times(v, dt))
    left.plot(t, v, color=BLUE, lw=1)
    left.set_title(name)
    left.set_ylabel("v (mV)")
    right.plot(t, u, color=ORANGE, lw=1.5)
    right.set_ylabel("u")
    first = "、".join(f"{x:.1f}" for x in isis[name][:4])
    print(f"{name}: 始めのISI {first} ms、最後のISI {isis[name][-1]:.1f} ms")
axes[0, 1].set_title("Recovery variable")
for ax in axes[-1]:
    ax.set_xlabel("Time (ms)")
plt.show()

assert isis["RS"][0] < isis["RS"][-1] / 2  # 順応する
assert isis["IB"][0] < 5 and isis["IB"][-1] > 20  # 始めだけバーストする
assert isis["CH"][-20:].max() > 10 * isis["CH"][-20:].min()  # バーストを繰り返す
assert isis["FS"][-1] < 10  # 速く発火し続ける

# %% [markdown]
# 左の列が膜電位、右の列が回復変数です。回復変数は、スパイクのたびに $d$ だけ上がり、その後ゆっくり下がります。
#
# - **RS**: 1発ごとに回復変数が大きく上がる（$d = 8$）。2発目からは、これが下がるのを待つので間隔が延びる。
# - **IB**: リセット後の膜電位が高く（$c = -55$）、始めの数発が続けて出る。回復変数がたまった後は、1発ずつになる。
# - **CH**: リセット後の膜電位がさらに高く（$c = -50$）、1発ごとの増加は小さい（$d = 2$）。数発続けては休むことを繰り返す。
# - **FS**: 回復変数が速く変化する（$a = 0.1$）。引き戻す働きがすぐに消えるので、速く発火し続ける。
#
# 102では、バーストの仕組みを、スパイクのたびにたまるカルシウムと、それで開くカリウムのチャネルで説明しました。
# このモデルでは、たまる量が $u$、1発ごとの増加が $d$、減る速さが $a$ に当たります。
# 分子の仕組みは表しませんが、「たまると止まり、減ると再開する」という筋書きは同じです。
#
# ### 5.2 発火パターンの地図
#
# $a$ と $b$ をRSと同じ値にして、$c$ と $d$ だけを変えます。
# 発火が落ち着いた後の、最も長いISIと最も短いISIの比を色で表します。
# 比が1に近ければ一定の間隔の発火、大きければバーストの繰り返しです。

# %%
c_values = np.arange(-66, -44, 1.0)
d_values = np.arange(0.5, 9, 0.5)
c_grid, d_grid = np.meshgrid(c_values, d_values)
coarse_dt = 0.05
grid = replace(CELLS["RS"], c=c_grid.ravel(), d=d_grid.ravel())
v, _ = simulate(grid, np.full(round(800 / coarse_dt), 10.0), coarse_dt)

ratio = np.empty(c_grid.size)
for j in range(c_grid.size):
    spikes = spike_times(v[:, j], coarse_dt)
    late_isi = np.diff(spikes[spikes > 300])
    ratio[j] = late_isi.max() / late_isi.min()
ratio = ratio.reshape(c_grid.shape)

fig, ax = plt.subplots(figsize=(6.5, 4), layout="constrained")
image = ax.pcolormesh(c_values, d_values, ratio, cmap="Blues", norm="log", vmin=1)
fig.colorbar(image, label="Longest ISI / shortest ISI")
for name in ["RS", "IB", "CH"]:
    p = CELLS[name]
    ax.plot(p.c, p.d, "o", color=ORANGE, mec="white", ms=9)
    ax.annotate(name, (p.c, p.d), xytext=(7, 5), textcoords="offset points")
ax.set_xlabel("c (mV)")
ax.set_ylabel("d")
plt.show()

is_burst = ratio > 3
print(f"バーストを繰り返す条件: {is_burst.sum()} / {is_burst.size}")
assert is_burst[(c_grid == -50) & (d_grid == 2)].all()
assert not is_burst[c_grid <= -60].any()

# %% [markdown]
# バーストを繰り返すのは、$c$ が高い条件です。
# ただし、$c$ が高くても、$d$ が大きすぎたり小さすぎたりするとバーストになりません。
#
# - **$d$ が大きすぎる**: 1発だけで引き戻す働きが強くなるので、1発ごとに休む。$c$ が高いほど、この境目の $d$ も大きくなる。
# - **$d$ が小さすぎる**: 回復変数がたまらず、休みなく発火し続ける。
#
# IBは色の薄い場所にあります。始めにバーストした後は、一定の間隔で発火するためです。
#
# 発火パターンは、はっきり分かれた「種類」に見えますが、モデルの中では連続したパラメータの違いです。
# 実際のニューロンにも、中間の性質を持つものがあります。
#
# ### 5.3 抑制から解放された直後のバースト
#
# 102で、視床のニューロンは、過分極が続いた後にバーストすることを紹介しました。
# TCとRSに負の電流（$I = -10$）を200 ms流し、その後で0に戻します。発火を促す正の電流は、一度も与えません。

# %%
current = step(-10, 100, 200, 500)
t = np.arange(len(current)) * dt

fig, axes = plt.subplots(2, 2, figsize=(9, 4.6), sharex=True, sharey="row")
rebound = {}
for (top, bottom), name in zip(axes.T, ["RS", "TC"]):
    v, u = simulate(CELLS[name], current)
    rebound[name] = spike_times(v, dt)
    for ax in (top, bottom):
        ax.axvspan(100, 300, color="#e7e7e7", lw=0)
    top.plot(t, v, color=BLUE, lw=1.2)
    top.set_title(name)
    bottom.plot(t, u, color=ORANGE)
    bottom.set_xlabel("Time (ms)")
    print(f"{name}: 発火 {len(rebound[name])} 回")
axes[0, 0].set_ylabel("v (mV)")
axes[1, 0].set_ylabel("u")
fig.tight_layout()
plt.show()

assert len(rebound["RS"]) == 0
assert len(rebound["TC"]) >= 3 and rebound["TC"].min() > 300

# %% [markdown]
# 灰色の帯は、負の電流を流した期間です。TCだけが、電流を止めた直後に数発続けて発火します。
#
# 過分極が続くと、回復変数も膜電位につられて下がります。
# 電流を止めると、膜電位はすぐに戻りますが、回復変数は遅れて戻ります。
# 引き戻す働きが弱い間に、膜電位が行き過ぎて発火します。
#
# TCで起こりやすいのは、$b$ が大きいためです。
# 回復変数が膜電位に強くつられて下がるうえ、3.3節の式のとおり、発火に必要な電流も小さくなります。
# 1発で終わらず数発続くのは、$d$ が 0.05 と小さいためです。発火しても回復変数がほとんど増えず、次のスパイクが続きます。
#
# 102で述べた、過分極によってT型カルシウムチャネル（T-type calcium channel）が再び開けるようになる仕組みを、$u$ の低下で代わりに表しています。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **発火の始まり方**: RSとFSで、電流を 3.5 から 5 まで少しずつ変え、発火が続く最も低い発火率（firing rate）を調べてください。
#    103で見た、クラス1の興奮性（class 1 excitability）とクラス2の興奮性（class 2 excitability）は、発火率が0から連続的に増えるか、跳ぶかの違いでした。
#    RSとFSでは、どちらがよりクラス1に近いでしょうか。
# 2. **過分極の深さ**: 5.3節のTCで、負の電流の強さを −2、−5、−10、−20 に変えてください。
#    止めた後のスパイクの数は、どう変わるでしょうか。抑制（inhibition）の強さを、次のニューロンに伝えられるでしょうか。
# 3. **バーストの休み**: CHの $a$ を半分の 0.01 にしてください。
#    バーストの間の休みは、長くなるでしょうか、短くなるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `simulate(CELLS["RS"], np.full(round(1500 / dt), amp))` で計算し、最後のISIの逆数から発火率を求めます。
#    発火が始まる電流の近くは、0.05 刻みで調べてください。
#    3.3節のとおり、固定点は消える前に不安定になるので、どちらの発火率も0からは連続しません。跳びの大きさを比べてください。
# 2. `step(-20, 100, 200, 500)` のように、最初の引数を変えます。
#    負の電流が強いほど、止める直前の $u$ がどうなるかを確かめてください。
# 3. `replace(CELLS["CH"], a=0.01)` を使います。休みは、たまった $u$ が十分に下がると終わります。$a$ が $u$ の下がる速さを決めることに注目してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **多様な発火パターンを少ない変数で再現できるか。**
# できます。2つの変数と4つのパラメータだけで、一定の間隔の発火、バースト、速い発火、過分極の後の発火を作り分けられます。
#
# - 発火パターンの違いは、主にスパイクの後の状態の違いから生まれます。
# - リセット後の膜電位が高いと、続けて発火します。回復変数が何発分かたまって休みに入ると、バーストになります。
# - 過分極で回復変数が下がると、正の電流がなくても、解放された直後に発火することがあります。
#
# このモデルが表すのは、発火の仕方だけです。パラメータはイオンチャネルの量と直接は対応しないので、
# 「あるチャネルを止めたらどうなるか」という問いには、102のHodgkin-Huxleyモデルが向いています。
#
# 101からこの回までの4つのモデルは、ニューロンを1つの点とみなし、形を考えませんでした。
# 次の105では、細胞体（soma）から伸びる樹状突起（dendrite）を加え、入力が届く位置と突起の太さが発火にどう影響するかを調べます。
#
# ### 参考文献
#
# - Connors and Gutnick, "Intrinsic firing patterns of diverse neocortical neurons", *Trends in Neurosciences*, 13(3), 1990
# - Izhikevich, "Simple model of spiking neurons", *IEEE Transactions on Neural Networks*, 14(6), 2003
# - Izhikevich, "Which model to use for cortical spiking neurons?", *IEEE Transactions on Neural Networks*, 15(5), 2004
# - Steriade, "Neocortical cell classes are flexible entities", *Nature Reviews Neuroscience*, 5(2), 2004
# - Petilla Interneuron Nomenclature Group, "Petilla terminology: nomenclature of features of GABAergic interneurons
#   of the cerebral cortex", *Nature Reviews Neuroscience*, 9(7), 2008
# - Izhikevich, *Dynamical Systems in Neuroscience*, MIT Press, 2007
# - Gerstner et al., *Neuronal Dynamics*, [Chapter 6](https://neuronaldynamics.epfl.ch/online/Ch6.html)
