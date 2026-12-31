# %% [markdown]
# # 501 エンコーディングとデコーディング
#
# **問い: 発火は刺激の情報をどう運ぶのか**
#
# これまでの回では、発火が生じる仕組みと、結合が変わる仕組みを調べました。
# このノートブックでは、発火が外の世界の何を表すかを扱います。
# 刺激を発火の回数で表す場合と、発火の時刻で表す場合を作り、発火だけを見て刺激をどれだけ正確に推定できるかを比べます。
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
# **刺激と発火**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 刺激 | stimulus | $\theta$ | 感覚を引き起こす外からの入力。この回では、線の傾き（0度以上180度未満）とする |
# | スパイク | spike | | 膜電位（membrane potential）が急に上がってすぐに戻る変化。スパイクが生じることを発火（firing）と呼ぶ |
# | 発火率 | firing rate | $r_i$ | 1秒あたりの発火の回数。単位は Hz |
# | スパイク数 | spike count | $n_i$ | 決まった長さの時間に、ニューロン $i$ が出したスパイクの数 |
# | 試行 | trial | | 同じ条件で繰り返す実験の1回分 |
# | チューニング曲線 | tuning curve | $r_i(\theta)$ | 刺激と、平均の発火率の関係を表す曲線 |
# | 最適方位 | preferred orientation | $\theta_i$ | ニューロン $i$ の発火率が最も高くなる線の傾き |
# | 潜時 | latency | $L_i(\theta)$ | 刺激を与えてから、発火するまでの時間 |
#
# **表し方と読み取り方**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | エンコーディング | encoding | | 刺激を発火に変えること |
# | デコーディング | decoding | | 発火から刺激を推定すること |
# | 発火率符号化 | rate coding | | 発火の回数で情報を表すこと |
# | 時間符号化 | temporal coding | | 発火のタイミングで情報を表すこと |
# | 尤度 | likelihood | $P(\mathbf{n} \mid \theta)$ | 刺激が $\theta$ だったとき、観測した発火が起こる確率。$\theta$ の関数として見る |
# | 最尤推定 | maximum likelihood estimation | $\hat{\theta}$ | 尤度が最大になる刺激を、推定値とする方法 |
# | Fisher情報量 | Fisher information | $I(\theta)$ | 刺激を少し変えたとき、発火の確率がどれだけ変わるかを表す値。大きいほど、正確に推定できる |

# %% [markdown]
# ## 2. 直感的な説明
#
# ### 1つのニューロンでは、刺激が決まらない
#
# 大脳皮質（cerebral cortex）の一次視覚野（primary visual cortex）には、特定の傾きの線を見せると、よく発火するニューロンがあります。
# HubelとWieselは1959年に、ネコの一次視覚野のニューロンで、発火させるには線の傾きが重要であることを報告しました。
#
# ただし、1つのニューロンのスパイク数だけでは、傾きは決まりません。理由は2つあります。
#
# - **同じ発火率になる傾きが複数ある**: 最適方位から右に傾いても左に傾いても、発火率は同じように下がる。
# - **スパイク数がばらつく**: 201で見たように、同じ刺激でも、スパイク数は試行ごとに変わる。
#
# 最適方位が異なる多数のニューロンを合わせて見れば、候補を絞れます。
#
# ### 2種類の表し方
#
# 刺激の情報は、発火の回数だけでなく、発火の時刻にも含まれることがあります。
#
# | | 発火率符号化 | 時間符号化 |
# | --- | --- | --- |
# | 刺激によって変わるもの | 発火の回数 | 発火の時刻 |
# | 読み取りに必要なもの | 一定の時間にわたって数えた回数 | 刺激を与えた時刻や、ほかのニューロンの発火を基準にした時刻 |
# | 精度を下げる主な要因 | 回数のばらつき | 時刻のばらつき |
#
# 時刻に情報が含まれる例も、実験で見つかっています。
#
# - **ヒトの指先**: 2004年に、指先に加わる力の向きと、触れた面の形によって、触覚の神経が最初に発火する時刻の前後関係が変わることが報告された。
# - **サンショウウオの網膜（retina）**: 2008年に、短く見せた画像の空間的な構造が、網膜のニューロンの最初の発火の時刻の差に表れることが報告された。
#
# 2つの表し方は、互いに排他的ではありません。同じ発火の、回数と時刻の両方に情報が含まれることもあります。
# この回では違いを見やすくするため、回数だけが変わる場合と、時刻だけが変わる場合を別々に作ります。
#
# ### デコーディングで分かること
#
# デコーディングは、発火にどれだけの情報が含まれるかを、外から調べる方法です。
# 推定できたとしても、脳が同じ計算をしているとは限りません。
# この回の推定では、各ニューロンの性質を表す式を、あらかじめ知っているものとします。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 発火の回数で表す
#
# ニューロン $i$ のチューニング曲線を、次の式で表します。
#
# $$
# r_i(\theta) = r_0 + r_1 \exp\left( \frac{\cos 2(\theta - \theta_i) - 1}{4 w^2} \right)
# $$
#
# $r_0$ は刺激によらない発火率、$r_1$ は最適方位で増える分、$w$ は曲線の幅です。指数の中では、角度をラジアンで表します。
#
# この式は、特定の傾きの線によく反応する性質、つまり方位選択性（orientation selectivity）を表すために選んだものです。
# 理論から導かれる唯一の式ではありません。各部分には、次の役割があります。
#
# - $\cos$ と2倍: 線を180度回すと元の傾きに戻る。$\cos$ の周期は360度なので、角度の差を2倍して、180度の周期にする。
# - $-1$: 差が0のとき、指数の中が0になる。発火率は最大の $r_0 + r_1$ になる。
# - $4 w^2$: $w$ を、ガウス関数（Gaussian function）の標準偏差と同じ意味にする。
#
# 最後の点は、差 $\Delta = \theta - \theta_i$ が小さいときの近似 $\cos x \approx 1 - x^2 / 2$ から分かります。
#
# $$
# \frac{\cos 2\Delta - 1}{4 w^2} \approx -\frac{(2\Delta)^2 / 2}{4 w^2} = -\frac{\Delta^2}{2 w^2}
# $$
#
# ガウス関数をそのまま使うと、最適方位が0度のニューロンは、175度の線にほとんど反応しないことになります。
# 実際には、175度の線は0度の線から5度傾いただけです。上の式なら、5度の差として計算されます。
#
# ### 3.2 1つのニューロンのスパイク数の確率
#
# 傾きが $\theta$ の線を、時間 $T$ だけ見せるとします。スパイク数の平均は $\mu_i(\theta) = r_i(\theta) T$ です。
# 実際のスパイク数は試行ごとにばらつくので、ちょうど $n_i$ 個になる確率を求めます。以下では、添字 $i$ と $\theta$ を省きます。
#
# どの瞬間も、過去と無関係に、同じ確率で発火すると仮定します。
# 時間 $T$ を短い区間 $M$ 個に分けると、1つの区間で発火する確率は $\mu / M$ です。
# $M$ 個のうち $n$ 個の区間で発火する確率は、区間の選び方の数を掛けて、次のようになります。
#
# $$
# P(n) = \frac{M!}{n! (M - n)!} \left( \frac{\mu}{M} \right)^n \left( 1 - \frac{\mu}{M} \right)^{M - n}
# = \frac{\mu^n}{n!} \cdot \frac{M (M - 1) \cdots (M - n + 1)}{M^n} \cdot \left( 1 - \frac{\mu}{M} \right)^{M - n}
# $$
#
# 区間を限りなく短くすると、$M$ は限りなく大きくなります。右辺の2番目の分数は1に、最後の項は $e^{-\mu}$ に近づきます。
# 添字と $\theta$ を戻すと、次の式になります。これは、平均が $\mu_i(\theta)$ のポアソン分布（Poisson distribution）です。
#
# $$
# P(n_i \mid \theta) = \frac{\mu_i(\theta)^{n_i} e^{-\mu_i(\theta)}}{n_i!}
# $$
#
# ### 3.3 最尤推定
#
# 刺激が決まれば、各ニューロンは独立に発火すると仮定します。すべてのニューロンのスパイク数が観測した値になる確率は、それぞれの確率の積です。
#
# $$
# P(\mathbf{n} \mid \theta) = \prod_i \frac{\mu_i(\theta)^{n_i} e^{-\mu_i(\theta)}}{n_i!}
# $$
#
# スパイク数 $\mathbf{n}$ を観測した値に固定し、$\theta$ の関数として見たものが尤度です。
# ポアソン分布に従うと仮定したのはスパイク数で、尤度を $\theta$ の順に並べたものは、ポアソン分布ではありません。
# また、尤度は「傾きが $\theta$ である確率」ではなく、「傾きが $\theta$ だったとき、この発火が起こる確率」です。
#
# たとえば、最適方位が60度のニューロンAが4個、80度のニューロンBが6個のスパイクを出したとします。
# 4節と同じ発火率で、時間を0.2秒とすると、尤度は次のようになります。
#
# | 傾きの候補 | Aの平均 | Aが4個の確率 | Bの平均 | Bが6個の確率 | 尤度（2つの積） |
# | --- | --- | --- | --- | --- | --- |
# | 40度 | 3.9 | 0.19 | 1.4 | 0.003 | 0.0006 |
# | 60度 | 6.0 | 0.13 | 3.9 | 0.10 | 0.013 |
# | 80度 | 3.9 | 0.19 | 6.0 | 0.16 | 0.031 |
#
# Aだけでは、40度と80度を区別できません。Bの確率を掛けると差がつき、3つの候補の中では80度の尤度が最大になります。
#
# ニューロンが多いと、積は極端に小さい値になります。そこで対数をとり、積を和に変えます。
# 対数をとっても、最大になる $\theta$ は変わりません。$\theta$ によらない $\log n_i!$ をまとめて定数とすると、次の式になります。
#
# $$
# \log P(\mathbf{n} \mid \theta) = \sum_i \left[ n_i \log \mu_i(\theta) - \mu_i(\theta) \right] + \text{定数}
# $$
#
# これを対数尤度（log-likelihood）と呼びます。最大になる $\theta$ が、推定値 $\hat{\theta}$ です。
#
# ### 3.4 発火の時刻で表す
#
# 次に、スパイク数の平均は変えず、潜時だけを刺激によって変えます。
#
# $$
# L_i(\theta) = L_0 + L_1 \frac{1 - \cos 2(\theta - \theta_i)}{2}
# $$
#
# 最適方位に近いほど、早く発火します。発火の時刻は、$L_i(\theta)$ を中心に標準偏差 $\sigma$ でばらつきます。
# ただし、記録する時間の外に出る分は除きます。そのため、$\sigma$ が大きいと、中心は $L_i(\theta)$ から少しずれます。
#
# 時間を短い区間に分け、ニューロンと区間の組ごとにスパイクを数えます。
# 区間 $k$ のスパイク数の平均を $\mu_{ik}(\theta)$ とすると、3.3節の式の添字を $i$ から $(i, k)$ に変えるだけで、同じ方法で推定できます。
# 区間をまとめて数えた $\sum_k \mu_{ik}(\theta)$ は、どの刺激でも同じ値になるように作ります。
#
# ### 3.5 推定の正確さの限界
#
# スパイク数がポアソン分布に従うとき、Fisher情報量は次の式になります。時刻で表す場合は、$(i, k)$ について足します。
#
# $$
# I(\theta) = \sum_i \frac{1}{\mu_i(\theta)} \left( \frac{d \mu_i}{d \theta} \right)^2
# $$
#
# 偏り（bias）のない推定では、どのような方法を使っても、誤差の標準偏差は $1 / \sqrt{I(\theta)}$ より小さくなりません。
# これをCramér-Raoの下限（Cramér-Rao bound）と呼びます。
# 情報が十分に多ければ、最尤推定の誤差はこの下限に近づきます。
#
# 発火率符号化では $\mu_i = r_i T$ なので、$I$ は時間 $T$ に比例します。
# 最適方位を等間隔に並べるなら、ニューロンの数 $N$ にもほぼ比例します。
# したがって、誤差の下限は $1 / \sqrt{NT}$ に比例します。誤差を半分にするには、ニューロンの数か時間を4倍にする必要があります。

# %% [markdown]
# ## 4. 実装
#
# モデルの全体は、次のとおりです。図には3個のニューロンだけを描きました。
#
# ```mermaid
# flowchart LR
#     stim["刺激<br>線の傾き θ"]
#     subgraph pop["ニューロンの集団（最適方位が異なる）"]
#         n1(["ニューロン 1"])
#         n2(["ニューロン 2"])
#         nn(["ニューロン N"])
#     end
#     spikes["発火<br>回数、または時刻"]
#     ml(["最尤推定<br>候補ごとに対数尤度を計算"])
#     out["推定した傾き"]
#
#     stim -->|"すべてに与える"| pop
#     pop -->|"乱数で作る"| spikes
#     spikes --> ml --> out
# ```
#
# 丸い箱は計算するもの、四角い箱は刺激、発火の記録、推定の結果です。
# 矢印は、計算に使う値の流れを表します。ニューロンどうしは結合していません。
# 刺激からスパイク数の平均を計算するまでがニューロンの働きで、膜電位は計算しません。
# 実際のスパイク数は、この平均を持つポアソン分布から乱数で作ります。
#
# 発火率符号化と時間符号化は、スパイク数の平均の表だけが違います。推定には同じ関数を使います。
#
# 単位は、角度が度、発火率が Hz です。時間は、発火率符号化では s、時間符号化では ms とします。グラフ内の文字は英語にしています。
# 発火率や潜時の値は、結果が見やすいように選びました。特定のニューロンの実測値ではありません。

# %%
import matplotlib.pyplot as plt
import numpy as np

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()

STEP = 0.5  # 刺激の候補の間隔 [度]
STIMULI = np.arange(0, 180, STEP)


def preferred_orientations(n):
    """180度に等間隔に並べた、n 個の最適方位 [度] を返す。"""
    return np.arange(n) * 180 / n


def angle_from_preferred(n):
    """刺激と最適方位の差の2倍 [rad] を返す。形は（刺激、ニューロン）。"""
    return np.deg2rad(2 * (STIMULI[:, None] - preferred_orientations(n)))


def rate_code(n, duration, width=20.0, base=2.0, gain=28.0):
    """発火率符号化のスパイク数の平均を返す。形は（刺激、ニューロン）。"""
    exponent = (np.cos(angle_from_preferred(n)) - 1) / (2 * np.deg2rad(width)) ** 2
    return (base + gain * np.exp(exponent)) * duration


def respond(expected, chosen, rng):
    """番号 chosen の刺激に対するスパイク数を、試行ごとにポアソン分布から作る。"""
    return rng.poisson(expected[chosen])


def log_likelihood(counts, expected):
    """刺激によらない項を除いた対数尤度を返す。形は（試行、刺激の候補）。"""
    return counts @ np.log(expected).T - expected.sum(axis=1)


def decode(counts, expected):
    """最尤推定した刺激を、試行ごとに返す。"""
    return STIMULI[log_likelihood(counts, expected).argmax(axis=1)]


def rms_error(estimate, truth):
    """誤差の二乗の平均の平方根 [度] を返す。180度の周期を考える。"""
    error = (estimate - truth + 90) % 180 - 90
    return np.sqrt((error**2).mean())


def error_bound(expected):
    """Fisher情報量から求めた誤差の下限 [度] を、全刺激で平均して返す。"""
    slope = (np.roll(expected, -1, axis=0) - np.roll(expected, 1, axis=0)) / (2 * STEP)
    information = (slope**2 / expected).sum(axis=1)
    return np.sqrt((1 / information).mean())


rng = np.random.default_rng(0)
n = 32
preferred = preferred_orientations(n)
expected = rate_code(n, duration=0.2)
true_index = int(60 / STEP)
counts = respond(expected, [true_index], rng)
curve = log_likelihood(counts, expected)[0]
estimate = decode(counts, expected)[0]

fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), layout="constrained")
rates = rate_code(n, duration=1.0)
for i in range(0, n, 4):
    axes[0].plot(STIMULI, rates[:, i], color=GRAY, lw=1.2)
axes[0].set_ylim(0, None)
axes[0].set_xlabel("Stimulus orientation (deg)")
axes[0].set_ylabel("Firing rate (Hz)")
axes[1].plot(preferred, expected[true_index], color=GRAY, label="Mean")
axes[1].plot(preferred, counts[0], "o", color=BLUE, ms=4, label="One trial")
axes[1].set_xlabel("Preferred orientation (deg)")
axes[1].set_ylabel("Spike count in 0.2 s")
axes[1].legend(fontsize=9)
axes[2].plot(STIMULI, curve - curve.max(), color=BLUE)
axes[2].axvline(60, color=GRAY, ls=":", label="True")
axes[2].axvline(estimate, color=ORANGE, lw=1.2, label="Estimate")
axes[2].set_xlabel("Candidate orientation (deg)")
axes[2].set_ylabel("Log-likelihood (max = 0)")
axes[2].legend(fontsize=9)
for ax in axes:
    ax.set_xticks([0, 60, 120, 180])
plt.show()

print(f"正しい傾き 60 度、推定した傾き {estimate:.1f} 度")
assert abs(estimate - 60) < 12

# %% [markdown]
# 左の図は、32個のうち8個のチューニング曲線です。
# 中央の図は、60度の線を0.2秒だけ見せたときのスパイク数です。1回の試行では、平均の曲線から大きくずれるニューロンもあります。
#
# 右の図は、このスパイク数から計算した対数尤度です。正しい傾きの近くで最大になりました。
# 1つずつのスパイク数はばらついても、全体を合わせると、刺激を絞り込めます。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 発火の回数で表すと、時間とニューロンの数で精度が決まる
#
# スパイクを数える時間とニューロンの数を変え、推定の誤差を調べます。
# 各条件で2000回試行し、刺激は試行ごとに無作為に選びます。

# %%
durations = np.array([0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0])
rate_errors, rate_bounds = {}, {}
for n in [8, 32, 128]:
    rate_errors[n], rate_bounds[n] = [], []
    for duration in durations:
        expected = rate_code(n, duration)
        chosen = rng.integers(len(STIMULI), size=2000)
        estimate = decode(respond(expected, chosen, rng), expected)
        rate_errors[n].append(rms_error(estimate, STIMULI[chosen]))
        rate_bounds[n].append(error_bound(expected))

fig, ax = plt.subplots(figsize=(6, 3.8), layout="constrained")
for n, color in zip(rate_errors, [GRAY, ORANGE, BLUE], strict=True):
    ax.loglog(durations, rate_errors[n], "o", color=color, ms=5, label=f"N = {n}")
    ax.loglog(durations, rate_bounds[n], color=color, lw=1.2)
ax.set_xticks([0.02, 0.1, 0.5, 2], ["0.02", "0.1", "0.5", "2"])
ax.set_yticks([1, 3, 10, 30], ["1", "3", "10", "30"])
ax.minorticks_off()
ax.set_xlabel("Counting time (s)")
ax.set_ylabel("RMS error (deg)")
ax.legend(fontsize=9)
plt.show()

for n, errors in rate_errors.items():
    values = "、".join(f"{durations[k]} s で {errors[k]:.1f} 度" for k in [0, 3, 6])
    print(f"N = {n}: {values}")
np.testing.assert_allclose(rate_errors[32][3:], rate_bounds[32][3:], rtol=0.1)
np.testing.assert_allclose(rate_errors[128][3:], rate_bounds[128][3:], rtol=0.1)
assert rate_errors[8][0] > 1.2 * rate_bounds[8][0]

# %% [markdown]
# 縦軸は、誤差のRMS（Root Mean Square、二乗平均平方根）です。点が最尤推定の誤差、線がFisher情報量から求めた下限です。
# 縦軸も横軸も、対数の目盛りです。
#
# 時間を長くするか、ニューロンを増やすと、誤差が減ります。
# 時間が十分に長ければ、点は線とほぼ重なります。偏りのないどの方法を使っても、これより誤差を大きくは減らせません。
#
# ニューロンが少なく、時間も短いときは、点が線より上に離れます。32個でも、0.02秒では離れています。
# スパイクが少なすぎると、正しい傾きから遠い候補の尤度が偶然に最大となり、大きな誤差が生じるためです。
# 8個で0.02秒の場合は、スパイクが1つも出ない試行もあります。
#
# ニューロンを増やすと、短い時間でも同じ精度が得られます。
# 刺激にすばやく反応する必要があるとき、時間をかけて数える代わりに、多数のニューロンを使えることが分かります。
#
# ### 5.2 スパイク数が変わらなくても、時刻から推定できる
#
# 次に、潜時だけが刺激によって変わるニューロンを32個用意します。
# 潜時は、最適方位の線で 30 ms、最適方位と垂直な線で 80 ms です。
# どの刺激でも、各ニューロンは1回の試行で平均1個のスパイクを、この時刻の前後に出します。これに、刺激と無関係な 1 Hz のスパイクを加えます。
#
# 同じ発火から、2つの方法で刺激を推定します。
#
# - **時刻を使う**: 1 ms ごとの区間に分けたスパイク数から推定する。
# - **回数だけを使う**: 150 ms の間のスパイク数を、ニューロンごとに合計してから推定する。


# %%
TIMES = np.arange(150) + 0.5  # 1 ms ごとの区間の中央 [ms]


def time_code(n, jitter, base=1.0):
    """時間符号化のスパイク数の平均を返す。形は（刺激、ニューロン、時間の区間）。

    jitter は、発火の時刻のばらつき（標準偏差） [ms]。
    """
    latency = 30 + 50 * (1 - np.cos(angle_from_preferred(n))) / 2
    shape = np.exp(-0.5 * ((TIMES - latency[..., None]) / jitter) ** 2)
    # 150 ms の合計を、どの刺激でも1個にそろえる
    return shape / shape.sum(axis=-1, keepdims=True) + base / 1000


n = 32
preferred = preferred_orientations(n)
n_trials = 1000
jitters = np.array([1, 2, 3, 5, 10, 20, 30])
time_errors, time_bounds, count_errors = [], [], []
for jitter in jitters:
    expected = time_code(n, jitter)
    chosen = rng.integers(len(STIMULI), size=n_trials)
    counts = respond(expected, chosen, rng)
    truth = STIMULI[chosen]
    flat = expected.reshape(len(STIMULI), -1)
    time_errors.append(rms_error(decode(counts.reshape(n_trials, -1), flat), truth))
    time_bounds.append(error_bound(flat))

    # 回数だけでは対数尤度がどの候補でも同じになるので、候補から無作為に選ぶ
    total = expected.sum(axis=-1)
    curves = log_likelihood(counts.sum(axis=-1), total)
    assert np.ptp(curves, axis=1).max() < 1e-9
    count_errors.append(rms_error(rng.choice(STIMULI, n_trials), truth))

fig, axes = plt.subplots(1, 2, figsize=(10, 3.7), layout="constrained")
expected = time_code(n, jitter=3)
for angle, color in [(45, BLUE), (135, ORANGE)]:
    counts = respond(expected, int(angle / STEP), rng)
    neuron, k = np.nonzero(counts)
    axes[0].plot(TIMES[k], preferred[neuron], ".", color=color, label=f"{angle} deg")
axes[0].set_xlabel("Time from stimulus (ms)")
axes[0].set_ylabel("Preferred orientation (deg)")
axes[0].set_yticks([0, 45, 90, 135, 180])
axes[0].legend(fontsize=9, title="Stimulus")
axes[1].loglog(jitters, count_errors, "o", color=GRAY, label="Count only")
axes[1].loglog(jitters, time_errors, "o", color=BLUE, label="Spike times")
axes[1].loglog(jitters, time_bounds, color=BLUE, lw=1.2, label="Lower bound")
axes[1].set_xticks([1, 3, 10, 30], ["1", "3", "10", "30"])
axes[1].set_yticks([0.3, 1, 3, 10, 30], ["0.3", "1", "3", "10", "30"])
axes[1].minorticks_off()
axes[1].set_xlabel("Spike time jitter (ms)")
axes[1].set_ylabel("RMS error (deg)")
axes[1].legend(fontsize=9)
plt.show()

print(f"全ニューロンのスパイク数の平均: {total.sum(axis=1).mean():.1f} 個")
for k in [0, 2, 4, 6]:
    print(
        f"時刻のばらつき {jitters[k]} ms: 時刻を使う {time_errors[k]:.1f} 度、"
        f"回数だけ {count_errors[k]:.1f} 度"
    )
np.testing.assert_allclose(time_errors[:5], time_bounds[:5], rtol=0.15)
assert min(count_errors) > 48

# %% [markdown]
# 左の図は、45度と135度の線に対する、1回の試行の発火です。
# スパイク数の平均はどちらも同じですが、早く発火するニューロンが違います。
#
# 右の図は推定の誤差です。青い点が時刻を使った場合、灰色の点が回数だけを使った場合、線が時刻を使う場合の下限を表します。
# 時刻を使えば、刺激を推定できます。発火の時刻が正確なほど、誤差は小さくなります。
# 時刻のばらつきが大きくなると、潜時の違いを見分けにくくなり、誤差が増えます。
#
# 回数だけを使うと、対数尤度がどの候補でも同じになります。
# 候補を1つに絞れないので、無作為に選びました。誤差は約53度で、無作為に答えたときの理論値の約52度に近い値です。
#
# つまり、スパイク数に差がなくても、ニューロンが発火の時刻で情報を運んでいることがあります。
#
# この推定では、刺激を与えた時刻が分かっているとしました。
# 脳はこの時刻を直接には知りません。ただし、ニューロンの間の発火の時刻の差は、刺激を与えた時刻が分からなくても使えます。演習3で確かめます。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **チューニング曲線の幅**: 5.1節で、ニューロンを32個、時間を0.2秒とし、幅を10度、20度、40度と変えてください。
#    誤差はどう変わるでしょうか。次に、ニューロンを4個に減らし、幅が5度と20度の場合を比べてください。
# 2. **集団ベクトル（population vector）**: 最適方位を、スパイク数で重みをつけて平均する方法でも推定してください。
#    ニューロンが32個、時間が0.2秒のとき、幅が10度の場合と40度の場合で、最尤推定との差を比べてください。
# 3. **刺激の時刻が分からない場合**: 5.2節で、発火の時刻のばらつきを 3 ms とし、
#    すべての発火を、試行ごとに0から 40 ms の間で無作為に選んだ同じ時間だけ遅らせてください。
#    遅れを0とみなして推定した場合と、傾きと遅れの両方を推定した場合で、誤差を比べてください。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `rate_code` の引数 `width` を変えます。
#    狭い曲線は傾きが急ですが、反応するニューロンの数は減ります。4個のとき、最適方位の間隔は45度です。
#    4個で幅が5度のときは、`error_bound` が意味のある値になりません。最尤推定の誤差で比べてください。
# 2. 180度の周期を考え、角度を2倍にした向きのベクトルを足し合わせます。
#    発火は、`expected = rate_code(32, 0.2, width=10)`、`chosen = rng.integers(len(STIMULI), size=2000)`、
#    `counts = respond(expected, chosen, rng)` で作り直します。正しい刺激は `STIMULI[chosen]` です。
#    `z = counts @ np.exp(2j * np.deg2rad(preferred_orientations(32)))` を計算すると、推定値は `np.rad2deg(np.angle(z)) / 2` です。
#    最尤推定は、チューニング曲線の形も使います。集団ベクトルは何を使っているでしょうか。
# 3. 2と同じように、`expected = time_code(32, jitter=3)` から1000試行の `counts` を作り直します。
#    `counts` の形は（試行、ニューロン、時間の区間）で、試行 `t` の発火は
#    `np.roll(counts[t], delay, axis=-1)` で `delay` ms だけ遅れます。
#    推定では、`np.roll(expected, d, axis=-1)` を使い、遅れの候補 `d` ごとに対数尤度を計算します。
#    対数尤度を計算する前に、`counts.reshape(1000, -1)` と `expected.reshape(len(STIMULI), -1)` のように2次元にしてください。
#    傾きと遅れの組のうち、対数尤度が最大のものを選んでください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **発火は刺激の情報をどう運ぶのか。**
# 発火の回数でも、時刻でも運べます。どちらも、多数のニューロンの発火を合わせることで、刺激を正確に推定できます。
#
# - 1つのニューロンの発火では刺激が決まらなくても、最適方位の異なるニューロンを合わせると、候補を絞れます。
# - 回数で表す場合、誤差の下限は、ニューロンの数と時間の積の平方根に反比例します。
# - 時刻で表す場合、発火の時刻が正確なほど、誤差が小さくなります。回数だけを数えると、この情報は失われます。
#
# この回では、ニューロンが独立に発火すると仮定しました。
# 実際のニューロンでは、試行ごとの変動が互いに似ることがあります。その場合、ニューロンを増やしても、誤差がこの回の式のとおりに減るとは限りません。
#
# 次の601では、刺激が消えた後も情報を保ち、それを使って選択する回路を扱います。
#
# ### 参考文献
#
# - Hubel and Wiesel, "Receptive fields of single neurones in the cat's striate cortex",
#   *The Journal of Physiology*, 148(3), 1959
# - Seung and Sompolinsky, "Simple models for reading neuronal population codes",
#   *Proceedings of the National Academy of Sciences*, 90(22), 1993
# - Johansson and Birznieks, "First spikes in ensembles of human tactile afferents code complex spatial fingertip events",
#   *Nature Neuroscience*, 7(2), 2004
# - Gollisch and Meister, "Rapid neural coding in the retina with relative spike latencies",
#   *Science*, 319(5866), 2008
# - Dayan and Abbott, *Theoretical Neuroscience*, MIT Press, 2001
