# %% [markdown]
# # 05 スパイク統計
#
# **問い: 発火はどれくらいランダムか**
#
# 01と02では、一定の電流を流すとニューロンが規則的に発火（firing）しました。
# ところが、生きた動物の大脳皮質（cerebral cortex）で記録すると、同じ刺激（stimulus）を繰り返しても、発火の時刻は毎回変わります。
# このノートブックでは、最も単純な「完全にランダムな発火」を作り、ランダムさを測る物差しを用意します。
#
# 1. 主要な用語
# 2. 直感的な説明
# 3. 数式の導出
# 4. 実装
# 5. 理論値との比較
# 6. パラメータを変える実験
# 7. 演習問題、まとめ、参考文献

# %% [markdown]
# ## 1. 主要な用語
#
# 必要になったら戻って確認してください。
#
# **発火の記録**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | スパイク | spike | | 膜電位（membrane potential）が十分に上がったときに生じる、約1 msの鋭いパルス |
# | 発火 | firing | | スパイクが生じること |
# | スパイク列 | spike train | | 1つのニューロンの発火時刻を順に並べたもの |
# | 発火率 | firing rate | $r$ | 1秒あたりの発火の回数。単位は Hz |
# | 不応期 | refractory period | $t_{ref}$ | 発火の直後に、次の発火が起こらない期間 |
# | 試行 | trial | | 同じ条件で繰り返す実験の1回分 |
#
# **ランダムさの物差し**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | ISI | Interspike Interval、スパイク間隔 | $\Delta$ | 隣り合うスパイクの時間間隔 |
# | 時間窓 | time window | $T$ | スパイクを数えるために区切った、決まった長さの区間 |
# | スパイク数 | spike count | $N$ | 時間窓に入ったスパイクの数 |
# | CV | Coefficient of Variation、変動係数 | $C_V$ | ISIの標準偏差を平均で割った値 |
# | Fano因子 | Fano factor | $F$ | スパイク数の分散を平均で割った値 |
#
# **確率の用語**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | ポアソン過程 | Poisson process | | どの瞬間も、過去と無関係に同じ確率で出来事が起こるモデル |
# | ポアソン分布 | Poisson distribution | | ポアソン過程で、一定時間に起こる回数が従う確率分布 |
# | 指数分布 | exponential distribution | | ポアソン過程の間隔が従う確率分布 |

# %% [markdown]
# ## 2. 直感的な説明
#
# ポアソン過程は、発火率のほかに何の構造も仮定しないモデルです。
# 実際の発火をこのモデルと比べることには、次の意義があります。
#
# - 発火の仕組みを絞り込める。一定の電流では発火が規則的になるので、不規則な発火には別の説明が必要だと分かる。
# - 情報をどれだけ正確に伝えられるかを見積もれる。スパイク数が毎回ばらつくほど、刺激の違いを読み取りにくい（11で扱う）。
# - 意味のある変化を見分けられる。偶然のばらつきの大きさが分かるので、それを超える変化に気づける。
# - 大きなモデルの部品になる。多数のニューロンから届く入力を、発火率を決めるだけで作れる（06と07で使う）。
#
# ポアソン過程に従って、ランダムに発火するスパイク列を考えます。
# どの瞬間の発火しやすさも同じで、直前に発火したかどうかは次の発火に影響しません。
#
# このようなスパイク列は、等間隔に近い列にはなりません。短い間隔が続いたり、長く途切れたりします。
#
# ランダムさは、2つの見方で測れます。
#
# | 物差し | 見るもの | 完全に規則的 | ポアソン過程 |
# | --- | --- | --- | --- |
# | CV | 1つのスパイク列の中で、ISIがどれだけばらつくか | 0 | 1 |
# | Fano因子 | 時間窓や試行ごとに、スパイク数がどれだけばらつくか | ほぼ 0 | 1 |
#
# ポアソン過程の値である**1が、比較の基準**になります。
# 基準より小さければ規則的で、大きければポアソン過程にはない変動が加わっています。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 スパイク数の分布
#
# 長さ $T$ の時間窓を、幅 $\Delta t = T/n$ の区間に分けます。
# 各区間で独立に確率 $r \Delta t$ で発火するとき、$k$ 回発火する確率は二項分布（binomial distribution）に従います。
#
# $$
# P(N = k) = \binom{n}{k} \left( \frac{rT}{n} \right)^k \left( 1 - \frac{rT}{n} \right)^{n-k}
# $$
#
# 区間を細かくして $n \to \infty$ とすると、ポアソン分布になります。
#
# $$
# P(N = k) = \frac{(rT)^k}{k!} e^{-rT}
# $$
#
# この分布では、平均と分散がどちらも $rT$ です。したがって、Fano因子は時間窓の長さによらず1です。
#
# $$
# F = \frac{\mathrm{Var}(N)}{\mathrm{E}[N]} = \frac{rT}{rT} = 1
# $$
#
# ### 3.2 ISIの分布
#
# ISIが $\Delta$ より長いとは、長さ $\Delta$ の間に一度も発火しないことです。
# その確率は、上の式で $k = 0$、$T = \Delta$ とした $e^{-r\Delta}$ です。
# これを $\Delta$ で微分して符号を変えると、ISIの確率密度が得られます。
#
# $$
# p(\Delta) = r e^{-r\Delta}
# $$
#
# これが指数分布です。平均と標準偏差はどちらも $1/r$ なので、CVは発火率によらず1です。
#
# $$
# C_V = \frac{\mathrm{SD}(\Delta)}{\mathrm{E}[\Delta]} = \frac{1/r}{1/r} = 1
# $$
#
# ### 3.3 不応期を加える
#
# 実際のニューロンには不応期があります。
# そこで、発火の後に $t_{ref}$ だけ必ず休み、その後は一定の確率で発火するとします。
# ISIは、固定の $t_{ref}$ と、不応期が終わってから次に発火するまでの待ち時間の和になります。
# 待ち時間は指数分布に従います。
#
# 平均の発火率を $r$ とすると、ISIの平均は $1/r$、待ち時間の平均は $1/r - t_{ref}$ です。
# ばらつくのは待ち時間だけなので、標準偏差も $1/r - t_{ref}$ です。
#
# $$
# C_V = \frac{1/r - t_{ref}}{1/r} = 1 - r\, t_{ref}
# $$
#
# 不応期が平均のISIに占める割合だけ、発火は規則的になります。
#
# また、ISIが互いに独立なら、時間窓を十分に長くしたとき、Fano因子はCVの2乗に近づきます。
#
# $$
# F \to C_V^2 \quad (T \to \infty)
# $$
#
# ### 3.4 発火率が試行ごとに変わる場合
#
# 各試行の中ではポアソン過程でも、発火率 $r$ が試行ごとに変わることがあります。
# 発火率が $r$ の試行では、スパイク数の平均も分散も $rT$ です。
# 全分散の公式（law of total variance）より、試行全体の分散は「試行内の分散 $rT$ の平均」と「試行ごとの平均 $rT$ の分散」の和になります。
#
# $$
# \mathrm{Var}(N) = \bar{r} T + T^2\, \mathrm{Var}(r)
# $$
#
# $\bar{r}$ は発火率の平均です。両辺を平均 $\bar{r}T$ で割ると、Fano因子が得られます。
#
# $$
# F = 1 + T\, \frac{\mathrm{Var}(r)}{\bar{r}}
# $$
#
# Fano因子は1を超え、時間窓が長いほど大きくなります。

# %% [markdown]
# ## 4. 実装
#
# 時刻の単位は ms、発火率の単位は Hz です。グラフ内の文字は英語にしています。
#
# スパイク列は、2つの方法で作れます。
#
# - **区間ごとに判定する方法**: 時間を短い区間に分け、区間ごとに確率 $r \Delta t$ で発火させる。
# - **ISIを足し合わせる方法**: 指数分布に従うISIを作り、順に足して発火時刻にする。

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()


# %%
def bernoulli_train(rate, duration, dt, rng):
    """区間ごとに発火を判定して、スパイク列 [ms] を作る。"""
    n_bins = round(duration / dt)
    return np.flatnonzero(rng.random(n_bins) < rate * dt / 1000) * dt


def poisson_train(rate, duration, rng, t_ref=0.0):
    """ISIを足し合わせて、スパイク列 [ms] を作る。

    rate は不応期 t_ref [ms] を含めた平均の発火率 [Hz]。
    """
    wait = 1000 / rate - t_ref  # 不応期の後の、平均の待ち時間
    if wait <= 0:
        raise ValueError("t_ref は平均のISI（1000 / rate）より短くしてください")
    # duration に確実に届くように、ISIを多めに作る
    expected = rate * duration / 1000
    n = int(expected + 10 * np.sqrt(expected) + 10)
    spikes = np.cumsum(t_ref + rng.exponential(wait, n))
    return spikes[spikes < duration]


# %% [markdown]
# 物差しも関数にします。

# %%
def cv(spikes):
    """スパイク列のCVを求める。"""
    isi = np.diff(spikes)
    return isi.std() / isi.mean()


def count_spikes(spikes, window, duration):
    """記録を長さ window の時間窓に区切り、窓ごとのスパイク数を返す。"""
    n_windows = int(duration / window)
    edges = np.arange(n_windows + 1) * window
    return np.histogram(spikes, bins=edges)[0]


def fano(counts):
    """スパイク数のFano因子を求める。"""
    return counts.var(ddof=1) / counts.mean()


# %% [markdown]
# 規則的なスパイク列と、2つの方法で作ったランダムなスパイク列を並べます。
# 発火率はどれも 20 Hz です。

# %%
rng = np.random.default_rng(0)
rate = 20.0
trains = {
    "Regular": np.arange(25, 1000, 1000 / rate),
    "Bernoulli": bernoulli_train(rate, 1000, 1.0, rng),
    "Exponential ISI": poisson_train(rate, 1000, rng),
}

fig, ax = plt.subplots(figsize=(7, 2.2))
ax.eventplot(list(trains.values()), lineoffsets=[2, 1, 0], linelengths=0.7, colors=BLUE)
ax.set_yticks([2, 1, 0], list(trains))
ax.set_xlim(0, 1000)
ax.set_xlabel("Time (ms)")
ax.set_title("Spike trains at 20 Hz")
fig.tight_layout()
plt.show()

# %% [markdown]
# ランダムな2つの列では、スパイクが固まる場所と途切れる場所があります。
# 固まって見えても、前のスパイクが次を引き起こしたわけではありません。
#
# 区間ごとの方法は、1区間に最大1回しか発火しません。そのため、CVとFano因子は1よりわずかに小さくなります。
# 以降は、時間を区切らないISIの方法を使います。

# %% [markdown]
# ## 5. 理論値との比較
#
# ### 5.1 ISIとスパイク数の分布
#
# 20 Hz で 1000秒分のスパイク列を作り、ISIとスパイク数の分布を理論式と比べます。
# スパイク数は、500 ms の時間窓ごとに数えます。

# %%
duration = 1_000_000.0  # 1000秒 [ms]
window = 500.0
spikes = poisson_train(rate, duration, rng)
isi = np.diff(spikes)
counts = count_spikes(spikes, window, duration)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
axes[0].hist(
    isi,
    bins=np.arange(0, 301, 10),
    # 範囲外のISIも含めた全体で割り、確率密度にする
    weights=np.full(len(isi), 1 / (len(isi) * 10)),
    color=BLUE,
    ec="white",
    label="Simulation",
)
x = np.linspace(0, 300, 300)
axes[0].plot(x, rate / 1000 * np.exp(-rate * x / 1000), color=ORANGE, label="Theory")
axes[0].set_xlabel("ISI (ms)")
axes[0].set_ylabel("Probability density (1/ms)")
axes[0].set_title("ISI distribution")

k = np.arange(counts.max() + 1)
observed = np.bincount(counts) / len(counts)
expected = stats.poisson.pmf(k, rate * window / 1000)
axes[1].bar(k, observed, color=BLUE, label="Simulation")
axes[1].plot(k, expected, "o-", color=ORANGE, mec="white", label="Theory")
axes[1].set_xlabel("Spike count in 500 ms")
axes[1].set_ylabel("Probability")
axes[1].set_title("Spike count distribution")
for ax in axes:
    ax.legend()
fig.tight_layout()
plt.show()

assert np.abs(observed - expected).max() < 0.03
print(f"ISIの平均: {isi.mean():.1f} ms、標準偏差: {isi.std():.1f} ms")
print(f"スパイク数の平均: {counts.mean():.2f}、分散: {counts.var(ddof=1):.2f}")

# %% [markdown]
# どちらの分布も理論式と重なります。
# ISIは平均と標準偏差が、スパイク数は平均と分散がほぼ等しくなり、CVとFano因子が1になる理由を確かめられます。
#
# 最も起こりやすいISIは、平均の 50 ms ではなく0の近くです。
#
# ### 5.2 発火率を変えても1か
#
# 発火率を変えて、CVとFano因子を測ります。
# 有限のデータから求めた値は、理論値の周りでばらつきます。このばらつきの大きさを標準誤差（standard error）と呼びます。
# ポアソン過程では、およその標準誤差は次の式で表せます。
# $n$ はISIの数、$M$ は時間窓の数です。
#
# $$
# \mathrm{SE}(C_V) \approx \frac{1}{\sqrt{n}}, \qquad \mathrm{SE}(F) \approx \sqrt{\frac{2}{M - 1}}
# $$

# %%
rates = np.array([5, 10, 20, 40, 80])
cvs, fanos, cv_se = [], [], []
for r in rates:
    s = poisson_train(r, duration, rng)
    cvs.append(cv(s))
    cv_se.append(1 / np.sqrt(len(s) - 1))
    fanos.append(fano(count_spikes(s, window, duration)))
cvs, fanos, cv_se = map(np.array, (cvs, fanos, cv_se))
fano_se = np.sqrt(2 / (duration / window - 1))

fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharex=True, sharey=True)
for ax, values, se, name in zip(
    axes, [cvs, fanos], [cv_se, fano_se], ["CV", "Fano factor"]
):
    ax.axhline(1, color=GRAY, lw=1, ls="--")
    ax.errorbar(rates, values, yerr=2 * se, fmt="o", color=BLUE, ms=6)
    ax.set_xscale("log")
    ax.set_xticks(rates, rates)
    ax.set_xticks([], minor=True)
    ax.set_ylim(0.8, 1.2)
    ax.set_xlabel("Firing rate (Hz)")
    ax.set_title(f"{name} (bars: 2 SE)")
fig.tight_layout()
plt.show()

assert (np.abs(cvs - 1) < 4 * cv_se).all()
assert (np.abs(fanos - 1) < 4 * fano_se).all()
for r, c, f in zip(rates, cvs, fanos):
    print(f"{r:2d} Hz: CV = {c:.3f}, Fano因子 = {f:.3f}")

# %% [markdown]
# 点線は理論値の1です。発火率を16倍に変えても、CVとFano因子は誤差の範囲で1のままです。
# そのため、発火率の違うニューロンにも、1という同じ基準を使えます。
# ただし不応期があると、値は発火率にも左右されます（6.1節）。
#
# 一方、記録が短いと推定値は大きくばらつきます。
# たとえば試行が20回なら、Fano因子の標準誤差は約0.3です。1.2という値が出ても、1より大きいとは言い切れません。

# %% [markdown]
# ## 6. パラメータを変える実験
#
# ### 6.1 不応期は発火を規則的にする
#
# 発火率を 50 Hz に保ったまま、不応期を長くします。
# 右の図では、時間窓の長さも変えてFano因子を測ります。

# %%
rate = 50.0
t_refs = np.arange(0, 17, 2)
cvs = np.array([cv(poisson_train(rate, duration, rng, t_ref)) for t_ref in t_refs])
cv_theory = 1 - rate * t_refs / 1000

windows = np.array([2, 5, 10, 20, 50, 100, 200, 500, 1000])
fano_by_ref = {}
for t_ref in (0, 10):
    s = poisson_train(rate, duration, rng, t_ref)
    fano_by_ref[t_ref] = np.array([fano(count_spikes(s, w, duration)) for w in windows])

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
axes[0].plot(t_refs, cv_theory, color=ORANGE, label="Theory")
axes[0].plot(t_refs, cvs, "o", color=BLUE, ms=7, mec="white", label="Simulation")
axes[0].set_ylim(0, 1.1)
axes[0].set_xlabel("Refractory period (ms)")
axes[0].set_ylabel("CV")
axes[0].set_title("CV at 50 Hz")
axes[0].legend()

for (t_ref, values), color in zip(fano_by_ref.items(), [BLUE, ORANGE]):
    axes[1].semilogx(
        windows,
        values,
        "o-",
        color=color,
        mec="white",
        label=f"$t_{{ref}}$ = {t_ref} ms",
    )
    axes[1].axhline((1 - rate * t_ref / 1000) ** 2, color=GRAY, lw=1, ls="--")
axes[1].text(2, 0.3, "$C_V^2$", color=GRAY)
axes[1].set_ylim(0, 1.2)
axes[1].set_xlabel("Window length (ms)")
axes[1].set_ylabel("Fano factor")
axes[1].set_title("Fano factor at 50 Hz")
axes[1].legend(loc="center right")
fig.tight_layout()
plt.show()

assert np.abs(cvs - cv_theory).max() < 0.03
assert abs(fano_by_ref[10][-1] - 0.25) < 0.05
print(f"不応期 2 ms: CV = {cvs[1]:.2f}（理論値 {cv_theory[1]:.2f}）")
print(
    f"不応期 10 ms、時間窓 1000 ms: Fano因子 = {fano_by_ref[10][-1]:.2f}（理論値 0.25）"
)

# %% [markdown]
# 不応期が長いほど、CVは理論どおり直線的に下がります。
# ただし、現実的な 2 ms の不応期では、50 Hz でもCVは0.9までしか下がりません。
# **不応期があっても、発火率が低ければポアソン過程に近い**と言えます。
#
# 右の図では、不応期が 10 ms のとき、Fano因子が時間窓の長さで変わります。
#
# - **短い時間窓**: 発火はあるかないかのどちらかなので、不応期があっても1に近い値になります。
# - **長い時間窓**: 規則性が現れ、$C_V^2$ = 0.25 に近づきます。
#
# Fano因子を比べるときは、時間窓の長さをそろえる必要があります。
#
# ### 6.2 試行ごとの変動はFano因子を大きくする
#
# 注意（attention）や覚醒（arousal）の度合いが変わると、同じ刺激でも発火率が試行ごとに変わることがあります。
# 発火率を平均 20 Hz、標準偏差 5 Hz のガンマ分布（gamma distribution）から試行ごとに選び、発火率を固定した場合と比べます。

# %%
n_trials = 2000
trial_duration = 10_000.0
mean_rate, sd_rate = 20.0, 5.0
shape = (mean_rate / sd_rate) ** 2
trial_rates = {
    "Fixed rate": np.full(n_trials, mean_rate),
    "Variable rate": rng.gamma(shape, mean_rate / shape, n_trials),
}
trials = {
    name: [poisson_train(r, trial_duration, rng) for r in values]
    for name, values in trial_rates.items()
}

windows = np.array([50, 100, 200, 500, 1000, 2000])
fig, ax = plt.subplots(figsize=(6.5, 3.8))
for (name, trains), color, var_rate in zip(
    trials.items(), [BLUE, ORANGE], [0, sd_rate**2]
):
    # 各試行の先頭から各時間窓の終わりまでのスパイク数を、試行の間で比べる
    counts = np.array([np.searchsorted(s, windows) for s in trains])
    fanos = np.array([fano(c) for c in counts.T])
    theory = 1 + windows / 1000 * var_rate / mean_rate
    ax.plot(windows, theory, color=color, lw=1.5)
    ax.plot(windows, fanos, "o", color=color, ms=7, mec="white", label=name)
    assert np.abs(fanos / theory - 1).max() < 0.15

    mean_cv = np.mean([cv(s) for s in trains])
    print(
        f"{name}: CV = {mean_cv:.2f}, Fano因子（1000 ms）= {fanos[windows == 1000][0]:.2f}"
    )
ax.set_ylim(0, 4)
ax.set_xlabel("Window length (ms)")
ax.set_ylabel("Fano factor across trials")
ax.set_title("Dots: simulation, lines: theory")
ax.legend(loc="upper left")
fig.tight_layout()
plt.show()

# %% [markdown]
# 表示したCVは、試行ごとに求めて平均した値です。
#
# 発火率を固定すると、Fano因子は時間窓によらず1付近です。
# 発火率が試行ごとに変わると、Fano因子は理論どおり時間窓とともに大きくなります。
# 一方、CVはどちらもほぼ1です。1つの試行の中では、どちらもポアソン過程だからです。
#
# **CVとFano因子を組み合わせると、変動の原因を区別する手がかりになります。**
#
# | CV | Fano因子 | 考えられる状態 |
# | --- | --- | --- |
# | 1未満 | 1未満 | 不応期などで、発火が規則的になっている |
# | ほぼ1 | ほぼ1 | ポアソン過程に近い |
# | ほぼ1 | 1より大きい | 発火率が試行ごとに変わっている |
#
# ### 6.3 実際のニューロンとの比較
#
# 大脳皮質のニューロンでは、発火率をほぼ一定とみなせる区間のCVが0.5から1程度、Fano因子が1から1.5程度という報告が多くあります。
# 値は、脳の領域や刺激、時間窓の長さによって変わります。
#
# つまり、大脳皮質の発火は不規則で、その程度はポアソン過程に近いと言えます。
# ただし、値が1に近いだけでは、ポアソン過程だとは言い切れません。不応期があるうえ、異なる仕組みでも同じ値になりうるためです。

# %% [markdown]
# ## 7. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **区間の幅の影響**: `bernoulli_train` で発火率を 50 Hz とし、`dt` を 1、5、10 ms に変えてください。
#    500 ms の時間窓で数えたFano因子は、いくつになるでしょうか。二項分布の平均と分散からも求めてください。
# 2. **発火率が時間で変わる場合**: 1秒ごとに、発火率を 5 Hz と 50 Hz で交互に切り替えてください。
#    全体のCVは1より大きいでしょうか。切り替えの時刻がどの試行でも同じとき、試行の間のFano因子はどうなるでしょうか。
# 3. **LIFモデルのランダムさ**: 01の演習問題3で、ノイズを加えたLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルのCVを求めてください。
#    平均の電流が、発火に必要な最小の電流 $I_{th}$（01では 1.5 nA）より小さいときと大きいときで、どちらが不規則でしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. 二項分布の平均は $np$、分散は $np(1-p)$ です。$p = r \Delta t$ を代入します。
# 2. 1秒ずつ `poisson_train(r, 1000, rng)` で作り、開始時刻を足してから `np.concatenate` でつなぎます。
#    Fano因子は、同じ手順で多数の試行を作り、試行の全体で数えたスパイク数から求めます。
# 3. 01のノートブックに `cv` 関数を写して使います。平均 1.4 nA と 3.0 nA を比べてください。
#    ノイズの標準偏差はそろえます。CVの推定には多くのスパイクが必要なので、10秒以上計算してください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **発火はどれくらいランダムか。**
# 大脳皮質の発火は不規則で、その程度は、過去と無関係に発火するポアソン過程に近いものです。
#
# - ポアソン過程では、発火率によらずCVもFano因子も1です。この1が、ランダムさを測る基準になります。
# - 不応期があると、CVもFano因子も1より小さくなります。ただし、発火率が低ければ影響はわずかです。
# - 発火率が試行ごとに変わると、CVが1付近のままFano因子だけが1を超えます。
#
# では、一定の電流には規則的に発火するニューロンが、なぜ脳の中では不規則に発火するのでしょうか。
# 次の06では、多数のシナプス（synapse）から届く入力を加え、興奮（excitation）と抑制（inhibition）の釣り合いから考えます。
#
# ### 参考文献
#
# - Gerstner et al., *Neuronal Dynamics*,
#   [7.1 Spike train variability](https://neuronaldynamics.epfl.ch/online/Ch7.S1.html)、
#   [7.3 Interval distribution and coefficient of variation](https://neuronaldynamics.epfl.ch/online/Ch7.S3.html)、
#   [7.5 Renewal statistics](https://neuronaldynamics.epfl.ch/online/Ch7.S5.html)
# - Softky and Koch, "The highly irregular firing of cortical cells is inconsistent with temporal integration
#   of random EPSPs", *Journal of Neuroscience*, 13(1), 1993
# - Shadlen and Newsome, "The variable discharge of cortical neurons: implications for connectivity,
#   computation, and information coding", *Journal of Neuroscience*, 18(10), 1998
# - Goris, Movshon and Simoncelli, "Partitioning neuronal variability", *Nature Neuroscience*, 17(6), 2014
# - Dayan and Abbott, *Theoretical Neuroscience*, Chapter 1
