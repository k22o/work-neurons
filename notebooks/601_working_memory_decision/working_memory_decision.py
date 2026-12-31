# %% [markdown]
# # 601 ワーキングメモリと意思決定
#
# **問い: 回路はどう情報を保持し、選択するのか**
#
# 501では、刺激（stimulus）を与えている間の発火から、刺激を推定しました。
# このノートブックでは、刺激が消えた後も情報を保ち、それを使って2つの候補から1つを選ぶ回路を扱います。
# 回路の活動を表すアトラクターモデルと、証拠の合計だけを表すドリフト拡散モデルを作り、選択の正しさと速さを比べます。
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
# **課題**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | ワーキングメモリ | working memory | | 必要な情報を、数秒程度の間だけ保持して使う働き |
# | 意思決定 | decision making | | 複数の候補から1つを選ぶこと。この回では、候補を2つとする |
# | 証拠 | evidence | | どちらの候補が正しいかを示す、刺激の情報 |
# | コヒーレンス | coherence | $c$ | 証拠の強さ。0ならどちらの候補も同等で、大きいほど候補1が正しいことがはっきりする |
# | 決定時間 | decision time | | 刺激を与えてから、選択が決まるまでの時間 |
# | 試行 | trial | | 同じ条件で繰り返す実験の1回分 |
#
# **アトラクターモデル**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | アトラクターモデル | attractor model | | 回路の安定な状態で、情報の保持と選択を表すモデル |
# | 発火率 | firing rate | $r_i$ | 集団 $i$ のニューロンが、1秒あたりに発火する回数の平均。単位は Hz |
# | シナプス変数 | synaptic gating variable | $s_i$ | 集団 $i$ から送る信号を受けて、開いているシナプスのチャネル（ion channel）の割合。0から1の値をとる |
# | 再帰結合 | recurrent connection | $J_s$ | 集団の活動が、同じ集団に戻る結合。$J_s$ はその強さ |
# | 相互抑制 | mutual inhibition | $J_c$ | 2つの集団が、互いの活動を弱めること。$J_c$ はその強さ |
# | 相平面 | phase plane | | $s_1$ と $s_2$ を横軸と縦軸にとった平面。1つの点が、ある瞬間の状態を表す |
# | ヌルクライン | nullcline | | 片方の変数の変化が0になる点を結んだ線 |
# | 固定点 | fixed point | | 2本のヌルクラインの交点。どちらの変数も変化しない状態 |
# | 安定 | stable | | 固定点から少しずれても、元に戻る性質。戻らずに離れる場合は不安定（unstable）と呼ぶ |
#
# **ドリフト拡散モデル**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | ドリフト拡散モデル | drift diffusion model | | 証拠の合計が境界に達したときに、選択が決まるとみなすモデル |
# | 証拠の合計 | accumulated evidence | $x$ | 候補1を支持する証拠を正、候補2を支持する証拠を負として足した値 |
# | ドリフト率 | drift rate | $A$ | $x$ が1秒あたりに増える量の平均 |
# | 境界 | bound | $B$ | $x$ が $B$ に達すると候補1、$-B$ に達すると候補2を選ぶ |

# %% [markdown]
# ## 2. 直感的な説明
#
# ### 2.1 意思決定の神経科学的証拠
#
# 意思決定の実験では、多数の動く点を見せて、全体がどちらに動くかを答えさせる課題がよく使われます。
# 一部の点だけが同じ向きに動き、残りは無作為に動きます。同じ向きに動く点の割合がコヒーレンスです。
#
# サルの脳の記録から、判断の間と、判断に使う情報を保つ間の活動が調べられています。
#
# - **判断の間に、発火率が少しずつ変わる**: RoitmanとShadlenは2002年に、動く点の課題を行うサルの頭頂葉（parietal lobe）で、
#   LIP野（lateral intraparietal area、外側頭頂間野）を記録した。発火率の変化から、サルがどちらを選ぶかを予測できた。
# - **選択が決まるころに、発火率が一定の高さに達する**: 同じ論文は、これを判断の終わりの目印と解釈している。
# - **刺激が消えた後も、発火が続く**: FusterとAlexanderは1971年に、少し待ってから反応する課題をサルに行わせ、前頭前野（prefrontal cortex）を記録した。
#   反応を待つ間も、発火が増えたままのニューロンが見つかった。
#
# 最初の2つは、証拠をためて選ぶ働きに対応します。最後の1つは、情報を保持する働きに対応します。
#
# ### 2.2 モデル
#
# これらの働きを、2つのモデルで表します。
#
# **アトラクターモデル**は、回路の活動を計算します。候補ごとに1つの集団を用意し、2種類の結合を入れます。
#
# - **再帰結合**: 集団の発火が、同じ集団への入力になる。十分に強ければ、刺激が消えても発火が続く。
# - **相互抑制**: 片方の集団の活動が高くなると、もう片方の活動が下がる。このため、どちらか一方が選ばれる。
#
# **ドリフト拡散モデル**は、回路を考えず、証拠の合計だけを計算します。
# 合計は、証拠の強さに応じて増減しながら、不規則にも変動します。境界に達したときに、選択が決まります。
#
# | | アトラクターモデル | ドリフト拡散モデル |
# | --- | --- | --- |
# | 計算するもの | 2つの集団の活動 | 証拠の合計 |
# | 選択の決まり方 | 片方の集団の活動が高くなり、もう片方を抑える | 証拠の合計が境界に達する |
# | 選択した後 | 高い活動が続き、選択を保持する | 計算を終える。保持の仕組みは含まない |
# | 向いている用途 | 回路の仕組みを調べる | 選択の正しさと速さを、少ないパラメータで説明する |

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 アトラクターモデル
#
# WongとWangが2006年に発表したモデルを使います。
# Wangが2002年に発表した、多数のニューロンからなる回路を、2つの変数に簡略化したものです。
#
# 集団1は候補1、集団2は候補2を支持する証拠を受け取ります。
# 集団 $i$ のシナプス変数 $s_i$ は、発火率 $r_i$ に応じて増え、時定数（time constant）$\tau_s$ で減ります。
#
# $$
# \frac{d s_i}{dt} = -\frac{s_i}{\tau_s} + (1 - s_i)\, \gamma\, r_i
# $$
#
# $\gamma$ は、発火によって $s_i$ が増える割合です。$(1 - s_i)$ があるので、$s_i$ は1を超えません。
#
# 発火率は、集団が受け取る電流 $I_i$ で決まります。集団1の電流は次の式です。集団2では、1と2を入れ替えます。
#
# $$
# I_1 = J_s s_1 - J_c s_2 + I_0 + u_1 + \eta_1
# $$
#
# - $J_s s_1$: 再帰結合による入力。自分の活動が高いほど増える。
# - $-J_c s_2$: 相互抑制。相手の活動が高いほど減る。実際の回路では抑制性ニューロン（inhibitory neuron）を経由するが、このモデルでは直接の影響としてまとめる。
# - $I_0$: 刺激によらない一定の入力。
# - $u_1$: 刺激による入力。
# - $\eta_1$: 不規則に変動する入力、つまりノイズ（noise）。
#
# ノイズは、次の式で変動させます。$\xi_i(t)$ は、時刻ごとに独立な乱数です。
#
# $$
# \tau_\eta \frac{d \eta_i}{dt} = -\eta_i + \sigma \sqrt{\tau_\eta}\, \xi_i(t)
# $$
#
# $\tau_\eta$ は、ノイズが変わる速さを決める時定数、$\sigma$ はノイズの大きさを決める係数です。
#
# 刺激による入力は、コヒーレンス $c$ で差をつけます。
#
# $$
# u_1 = u_0 (1 + c), \qquad u_2 = u_0 (1 - c)
# $$
#
# たとえば、動く点の課題で、候補1を右、候補2を左とします。
# $c = 0.1$ は、10%の点が右へ動き、残りは無作為に動く映像に当たります。集団1への入力は $u_0$ の1.1倍、集団2への入力は0.9倍です。
# このように、集団1への入力のほうが大きい刺激を、「候補1を支持する刺激」と呼びます。
# 無作為に動く点には左へ動くものも含まれるので、集団2への入力も0にはなりません。
#
# 電流を発火率に変える関数には、次の式を使います。
#
# $$
# r = \frac{a I - b}{1 - \exp\left[ -d (a I - b) \right]}
# $$
#
# 電流が大きいと、$r$ は $a I - b$ に近づき、電流とともに直線的に増えます。電流が小さいと、0に近づきます。
#
# ### 3.2 ドリフト拡散モデル
#
# 証拠の合計 $x$ は0から始まり、次の式で変わります。
#
# $$
# dx = A\, dt + dW
# $$
#
# $dW$ は、時間 $dt$ の間に加わる、平均0、分散 $dt$ の乱数です。ドリフト率は、コヒーレンスに比例すると仮定し、$A = k c$ とします。
# $x$ が $B$ か $-B$ に達したときに、選択が決まります。
#
# $c > 0$ なら、候補1を選ぶことが正解です。正答率と、境界に達するまでの時間の平均は、次の式になることが知られています。
#
# $$
# P_{\text{正解}} = \frac{1}{1 + e^{-2AB}}, \qquad
# \langle t \rangle = \frac{B}{A} \tanh(AB)
# $$
#
# $A$ が0に近づくと、時間の平均は $B^2$ に近づきます。
# 境界 $B$ を大きくすると、正答率は上がりますが、時間は長くなります。
#
# 実際の反応の時間を説明するときは、証拠をためる以外の時間 $t_0$ を加え、$t_0 + \langle t \rangle$ とします。
# この回では、2つのモデルの決定時間を合わせるための定数として使います。

# %% [markdown]
# ## 4. 実装
#
# アトラクターモデルの構成は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     u1["候補1の証拠 u₁"] --> s1(["集団1の活動 s₁"])
#     u2["候補2の証拠 u₂"] --> s2(["集団2の活動 s₂"])
#     s1 -->|"+J_s"| s1
#     s1 --->|"−J_c"| s2
#     s2 --->|"−J_c"| s1
#     s2 -->|"+J_s"| s2
# ```
#
# ドリフト拡散モデルの構成は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     c["証拠の差<br>ドリフト率 A"] --> x(["証拠の合計 x"])
#     noise["ノイズ dW"] --> x
#     x -->|"B か −B に達する"| out["選択"]
# ```
#
# 丸い箱は計算する変数、四角い箱は入力と、結果として決まる選択です。
# 上の図の矢印のラベルは結合の強さで、＋は相手の活動を強め、−は弱めることを表します。
# 一定の入力 $I_0$ とノイズ $\eta_i$ は、上の図では省きました。
# どちらのモデルも、ニューロンを1個ずつ計算することはありません。
#
# アトラクターモデルのパラメータは、WongとWangの2006年の論文の値です。
# ノイズは、$\sigma$ = 0.02 nA、$\tau_\eta$ = 2 ms とします。
# 発火率は細かく変動するので、直前の 50 ms で平均します。これを移動平均（moving average）と呼びます。
# 論文と同じく、どちらかの集団の移動平均が 15 Hz を超えた時点で、選択が決まったとみなします。
#
# 時間の単位は s、電流は nA、発火率は Hz です。グラフ内の文字は英語にしています。

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares, root

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()

DT = 0.001  # 時間の刻み [s]
TAU_S, GAMMA = 0.1, 0.641
J_SELF, J_CROSS, I_0 = 0.2609, 0.0497, 0.3255  # [nA]
U_0 = 5.2e-4 * 30  # 刺激による入力 [nA]
NOISE, TAU_NOISE = 0.02, 0.002
THRESHOLD = 15  # 選択が決まる発火率 [Hz]
WINDOW = 50  # 発火率を平均する時刻の数（50 ms）


def firing_rate(s, u, j_self=J_SELF):
    """シナプス変数 s と、刺激などの入力 u から、発火率 [Hz] を返す。先頭の軸が集団。"""
    current = j_self * s - J_CROSS * s[::-1] + I_0 + u
    x = 270 * current - 108
    return x / (1 - np.exp(-0.154 * x))


def drift(s, u, j_self=J_SELF):
    """シナプス変数の変化の速さ ds/dt を返す。"""
    return -s / TAU_S + (1 - s) * GAMMA * firing_rate(s, u, j_self)


def evidence(coherence):
    """各時刻のコヒーレンスから、2つの集団への入力を返す。形は（時刻、集団）。"""
    return U_0 * np.stack([1 + coherence, 1 - coherence], axis=-1)


def simulate_attractor(inputs, n_trials, rng, j_self=J_SELF):
    """アトラクターモデルを解き、発火率を返す。形は（時刻、集団、試行）。

    j_self を長さ n_trials の配列にすると、試行ごとに再帰結合の強さを変える。
    """
    s = np.full((2, n_trials), 0.1)
    eta = np.zeros((2, n_trials))
    rates = np.empty((len(inputs), 2, n_trials))
    for k, u in enumerate(inputs):
        rates[k] = firing_rate(s, u[:, None] + eta, j_self)
        s = s + DT * drift(s, u[:, None] + eta, j_self)
        kick = rng.standard_normal((2, n_trials))
        eta += -eta * DT / TAU_NOISE + NOISE * np.sqrt(DT / TAU_NOISE) * kick
    return rates


def moving_average(rates):
    """直前の WINDOW 個の時刻で平均する。先頭の要素は、時刻 WINDOW * DT の値になる。"""
    total = np.cumsum(rates, axis=0)
    total[WINDOW:] -= total[:-WINDOW].copy()
    return total[WINDOW - 1 :] / WINDOW


def decide(rates):
    """選んだ集団の番号（0か1）と決定時間 [s] を、試行ごとに返す。"""
    average = moving_average(rates)
    crossed = (average > THRESHOLD).any(axis=1)
    assert crossed.any(axis=0).all()  # 全試行で選択が決まる
    first = crossed.argmax(axis=0)
    choice = average[first, :, np.arange(len(first))].argmax(axis=1)
    return choice, (first + WINDOW) * DT


def simulate_diffusion(drift_rates, bound, n_trials, rng):
    """ドリフト拡散モデルを解き、各時刻の x を返す。境界に達した後は x を変えない。"""
    x = np.zeros(n_trials)
    path = np.empty((len(drift_rates), n_trials))
    for k, a in enumerate(drift_rates):
        step = a * DT + np.sqrt(DT) * rng.standard_normal(n_trials)
        x = np.where(np.abs(x) < bound, x + step, x)
        path[k] = x
    return path


rng = np.random.default_rng(0)
time = np.arange(0, 3, DT)
shown = (time >= 0.5) & (time < 1.5)
rates = simulate_attractor(evidence(np.full(len(time), 0.1)) * shown[:, None], 1, rng)
path = simulate_diffusion(np.full(1000, 2.5), 0.5, 8, rng)

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
average = moving_average(rates[:, :, 0])
for i, color in enumerate([BLUE, ORANGE]):
    axes[0].plot(
        time[WINDOW - 1 :],
        average[:, i],
        color=color,
        lw=1.5,
        label=f"Population {i + 1}",
    )
axes[0].axvspan(0.5, 1.5, color=GRAY, alpha=0.12, lw=0)
axes[0].axhline(THRESHOLD, color=GRAY, ls=":", lw=1.2)
axes[0].text(0.52, 37, "Stimulus", color=GRAY, fontsize=9)
axes[0].set_ylim(0, 40)
axes[0].set_xlabel("Time (s)")
axes[0].set_ylabel("Firing rate (Hz)")
axes[0].set_title("Attractor model, one trial")
axes[0].legend(fontsize=9, loc="upper right")
for trial in path.T:
    ended = np.abs(trial) >= 0.5
    end = ended.argmax() + 1 if ended.any() else len(trial)
    axes[1].plot(
        time[:end], trial[:end], color=BLUE if trial[end - 1] > 0 else ORANGE, lw=0.9
    )
for bound in [-0.5, 0.5]:
    axes[1].axhline(bound, color=GRAY, ls=":", lw=1.2)
axes[1].set_xlabel("Time from stimulus (s)")
axes[1].set_ylabel("Accumulated evidence x")
axes[1].set_title("Drift diffusion model, 8 trials")
plt.show()

delay = rates[time >= 2.5].mean(axis=0)[:, 0]
print(
    f"刺激が消えて1秒以上たった後の発火率: 集団1 {delay[0]:.1f} Hz、集団2 {delay[1]:.1f} Hz"
)
assert delay[0] > THRESHOLD > 5 > delay[1]

# %% [markdown]
# 左の図は、アトラクターモデルの1回の試行です。灰色の範囲で、候補1をわずかに支持する刺激を与えました。
# 線は、直前の 50 ms で平均した発火率です。点線は、選択が決まったとみなす 15 Hz です。
#
# 刺激を与えると、初めは2つの集団の発火率がともに上がります。その後、集団1が上がり続け、集団2は下がります。
# 刺激が消えた後も、集団1の発火率は約 20 Hz に保たれます。
# 選択と保持を、同じ回路が行っています。
#
# 右の図は、ドリフト拡散モデルの8回の試行です。点線は境界です。
# 青は候補1、オレンジは候補2を選んだ試行です。証拠は候補1を支持していますが、ノイズによって候補2を選ぶこともあります。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 再帰結合が適度に強いと、選択を保持できる
#
# 回路の状態は、相平面の1点 $(s_1, s_2)$ で表せます。ノイズがなければ、状態は安定な固定点に落ち着きます。
# そのため、保持と選択ができるかどうかは、安定な固定点の配置で決まります。
#
# まず、相平面で固定点の配置を調べます。
# 次に、再帰結合の強さ $J_s$ を変え、刺激が消えた後に選択が残るかを調べます。
# 1秒待ってから、コヒーレンス0.3の刺激を1秒間与えます。消えてから2秒以上たった後も、集団1の発火率が集団2より 10 Hz 以上高ければ、保持できたとみなします。
# 比較のため、刺激を与えない場合も計算します。


# %%
def fixed_points(u, j_self=J_SELF):
    """固定点と、それが安定かどうかを、組のリストで返す。"""
    found = []
    for start in np.stack(
        np.meshgrid(*[np.linspace(0.02, 0.9, 12)] * 2), axis=-1
    ).reshape(-1, 2):
        solution = root(drift, start, args=(u, j_self))
        s = solution.x
        if not solution.success or any(np.allclose(s, t, atol=1e-4) for t, _ in found):
            continue
        jacobian = np.transpose(
            [
                (drift(s + h, u, j_self) - drift(s - h, u, j_self)) / 2e-6
                for h in 1e-6 * np.eye(2)
            ]
        )
        found.append((s, np.linalg.eigvals(jacobian).real.max() < 0))
    return found


time = np.arange(0, 4.5, DT)
shown = (time >= 1) & (time < 2)
strengths = np.arange(0.20, 0.321, 0.01)
each = np.repeat(strengths, 200)  # J_s ごとに200回試行する


def late_difference(inputs):
    """最後の 0.5 秒の、集団1と集団2の発火率の差を返す。形は（J_s、試行）。"""
    rates = simulate_attractor(inputs, len(each), rng, each)
    first, second = rates[time >= 4].mean(axis=0)
    return (first - second).reshape(len(strengths), -1)


stimulus = evidence(np.full(len(time), 0.3)) * shown[:, None]
held = (late_difference(stimulus) > 10).mean(axis=1)
spontaneous = (np.abs(late_difference(0 * stimulus)) > 10).mean(axis=1)

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
axis = np.linspace(0.001, 0.8, 200)
grid = np.stack(np.meshgrid(axis, axis))
counts = []
for ax, u, title in zip(
    axes[:2], [0, U_0], ["No stimulus", "Stimulus, c = 0"], strict=True
):
    change = drift(grid, u)
    for i, color in enumerate([BLUE, ORANGE]):
        ax.contour(axis, axis, change[i], levels=[0], colors=color, linewidths=1.5)
        ax.plot([], [], color=color, lw=1.5, label=f"$ds_{i + 1}/dt = 0$")
    points = fixed_points(u)
    counts.append(sum(stable for _, stable in points))
    for s, stable in points:
        ax.plot(*s, "o", ms=7, color="black", mfc="black" if stable else "white")
    ax.set_xlabel("$s_1$")
    ax.set_ylabel("$s_2$")
    ax.set_title(title)
    ax.set_aspect("equal")
    ax.legend(fontsize=9)
axes[2].plot(strengths, held, "o-", color=BLUE, ms=4, lw=1.2, label="Choice 1 held")
axes[2].plot(
    strengths,
    spontaneous,
    "o-",
    color=GRAY,
    ms=4,
    lw=1.2,
    label="Choice without stimulus",
)
axes[2].axvline(J_SELF, ymax=0.79, color=GRAY, ls=":", lw=1.2)
axes[2].set_xlabel("Recurrent strength $J_s$ (nA)")
axes[2].set_ylabel("Fraction of trials")
axes[2].set_ylim(-0.03, 1.3)
axes[2].set_yticks([0, 0.5, 1])
axes[2].legend(fontsize=9, loc="upper left")
plt.show()

print(f"安定な固定点の数: 刺激なし {counts[0]} 個、刺激あり {counts[1]} 個")
for k in [4, 6, 8, 12]:
    print(
        f"J_s = {strengths[k]:.2f}: 保持 {held[k]:.2f}、刺激なしで選択 {spontaneous[k]:.2f}"
    )
assert counts == [3, 2]
assert (
    held[4] < 0.05 and held[6] > 0.95 and spontaneous[6] < 0.05 and spontaneous[9] > 0.9
)

# %% [markdown]
# 左と中央の図は相平面です。黒い点は安定な固定点、白い点は不安定な固定点です。
#
# - **刺激がないとき（左）**: 安定な固定点が3つあります。左下は「どちらも低い」、右下は「集団1だけ高い」、左上は「集団2だけ高い」です。
#   刺激が消えた時点で集団1の活動が十分に高ければ、状態は右下の固定点へ落ち着きます。このため、選択が残ります。
# - **刺激があるとき（中央）**: 「どちらも低い」がなくなり、安定な固定点は2つになります。中央の固定点は不安定です。
#   証拠に差がなくても、状態はどちらかの安定な固定点へ向かいます。
#
# 右の図は、$J_s$ を変えた結果です。縦の点線は、これまで使ってきた値です。
#
# - **弱い（0.24以下）**: 刺激が消えると、2つの集団の差もなくなります。
# - **適度（0.26付近）**: 刺激を与えたときだけ選択し、消えた後も保持します。
# - **強い（0.29以上）**: 刺激がなくても、ノイズだけで片方の集団の活動が高くなります。
#   刺激を与える前に選択が決まる試行が増えるので、証拠に基づいて選べる割合が下がります。
#
# 証拠に基づく選択と、その保持を両立できるのは、$J_s$ が狭い範囲にあるときだけです。
#
# ### 5.2 どちらのモデルも、選択の正しさと速さを同じように説明する
#
# コヒーレンスを変え、正答率と決定時間を調べます。
# アトラクターモデルは、各条件で2000回試行します。
# ドリフト拡散モデルは、3.2節の式の $k$、$B$、$t_0$ を調整し、アトラクターモデルの結果に合わせます。

# %%
coherences = np.array([0, 0.032, 0.064, 0.128, 0.256, 0.512])
accuracy, decision_time = [], []
for coherence in coherences:
    rates = simulate_attractor(evidence(np.full(3000, coherence)), 2000, rng)
    choice, times = decide(rates)
    accuracy.append((choice == 0).mean())
    decision_time.append(times.mean())


def diffusion_theory(coherence, k, bound, t_0):
    """ドリフト拡散モデルの正答率と、決定時間の平均 [s] を返す。"""
    a = k * np.maximum(coherence, 1e-6)  # 0で割らないようにする
    return 1 / (1 + np.exp(-2 * a * bound)), t_0 + bound / a * np.tanh(a * bound)


def residual(parameters):
    p, t = diffusion_theory(coherences, *parameters)
    return np.concatenate([p - accuracy, t - decision_time])


k_fit, bound_fit, t0_fit = least_squares(residual, [10, 0.5, 0.1]).x

fine = np.linspace(0, 0.55, 200)
curves = diffusion_theory(fine, k_fit, bound_fit, t0_fit)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
for ax, points, curve in zip(axes, [accuracy, decision_time], curves, strict=True):
    ax.plot(fine, curve, color=ORANGE, label="Drift diffusion (fit)")
    ax.plot(coherences, points, "o", color=BLUE, label="Attractor")
    ax.set_xlabel("Coherence c")
axes[0].set_ylabel("Fraction of choice 1")
axes[0].set_ylim(0.45, 1.03)
axes[1].set_ylabel("Mean decision time (s)")
axes[1].set_ylim(0, 0.8)
axes[0].legend(fontsize=9)
plt.show()

print(f"調整した値: k = {k_fit:.1f}、B = {bound_fit:.2f}、t0 = {t0_fit:.2f} s")
for k in [0, 2, 5]:
    print(
        f"c = {coherences[k]}: 正答率 {accuracy[k]:.2f}、決定時間 {decision_time[k]:.2f} s"
    )
errors = np.abs(residual([k_fit, bound_fit, t0_fit]))
print(f"最大のずれ: 正答率 {errors[:6].max():.3f}、決定時間 {errors[6:].max():.3f} s")
assert errors.max() < 0.04

# 3.2節の式が、シミュレーションと合うことを確かめる。
# 1 ms ごとに境界と比べるので、シミュレーションの時間は式より少し長くなる
path = simulate_diffusion(np.full(3000, 2.0), bound_fit, 5000, rng)
theory = diffusion_theory(2.0, 1, bound_fit, 0)
np.testing.assert_allclose((path[-1] > 0).mean(), theory[0], atol=0.03)
np.testing.assert_allclose(
    (np.abs(path) < bound_fit).sum(axis=0).mean() * DT, theory[1], rtol=0.12
)

# %% [markdown]
# 点がアトラクターモデル、線がドリフト拡散モデルです。左の図の縦軸は候補1を選んだ割合で、$c > 0$ では正答率を表します。
#
# 証拠が強いほど、選択は正しく、速くなります。どちらのモデルも、この傾向を同じように表します。
# 決定時間には、最大で 0.03 s ほどのずれが残ります。
# ドリフト拡散モデルのパラメータは3つだけですが、正答率と決定時間の両方をおおまかに説明できます。
#
# そのため、正答率と決定時間の平均だけを見ても、どちらのモデルが実際の仕組みに近いかは判断しにくいことになります。
# 誤った試行の決定時間を分けて調べると、違いが見えます。演習2で確かめます。
#
# ### 5.3 早い時刻の証拠ほど、選択に影響する
#
# 5.2節では、選択が決まるまでの時間を調べました。次は、刺激を必ず1秒間与え、終わった時点の選択を調べます。
# コヒーレンスは0とし、途中の 0.1 秒間だけ0.3に上げます。上げる時刻を変え、候補1を選ぶ割合がどれだけ増えるかを比べます。
#
# ドリフト拡散モデルは、5.2節で調整した $k$ と $B$ を使います。
# 境界がある場合と、境界をなくして1秒間すべての証拠を足す場合の2通りを計算します。
# 境界がない場合は、最後の $x$ の正負で選びます。
# 選択の時刻は比べないので、$t_0$ は使いません。

# %%
onsets = np.arange(0, 1, 0.1)
time = np.arange(0, 1, DT)
effect = {
    "Attractor": [],
    "Drift diffusion, bound": [],
    "Drift diffusion, no bound": [],
}
for onset in onsets:
    pulse = 0.3 * ((time >= onset - 1e-9) & (time < onset + 0.1 - 1e-9))
    rates = simulate_attractor(evidence(pulse), 2000, rng)
    first, second = rates[-100:].mean(axis=0)
    effect["Attractor"].append((first > second).mean())
    for name, bound in [("bound", bound_fit), ("no bound", np.inf)]:
        path = simulate_diffusion(k_fit * pulse, bound, 5000, rng)
        effect[f"Drift diffusion, {name}"].append((path[-1] > 0).mean())

fig, ax = plt.subplots(figsize=(6.5, 3.8), layout="constrained")
for (name, values), color in zip(effect.items(), [BLUE, ORANGE, GRAY], strict=True):
    ax.plot(onsets, values, "o-", color=color, ms=5, lw=1.2, label=name)
ax.axhline(0.5, color=GRAY, ls=":", lw=1.2)
ax.set_xlabel("Pulse onset (s)")
ax.set_ylabel("Fraction of choice 1")
ax.set_ylim(0.45, 1)
ax.legend(fontsize=9)
plt.show()

for name, values in effect.items():
    print(f"{name}: 最初 {values[0]:.2f}、0.5 s {values[5]:.2f}、最後 {values[-1]:.2f}")
attractor, bounded, unbounded = effect.values()
for values in [attractor, bounded]:
    assert values[0] > values[4] + 0.1 > values[-1] + 0.1
assert np.ptp(unbounded) < 0.05

# %% [markdown]
# 縦軸が0.5なら、途中で加えた証拠は選択に影響していません。
#
# - **境界がない場合（灰色）**: どの時刻の証拠も同じように足すので、効果は時刻によりません。
# - **境界がある場合（オレンジ）**: 遅い時刻ほど、すでに選択が決まった試行が増えます。決まった後の証拠は使われないので、効果は小さくなります。
# - **アトラクターモデル（青）**: 早い時刻には、2つの集団の活動にまだ差がなく、状態は $s_1 = s_2$ の線の近くにあります。
#   この線は、どちらの安定な固定点へ向かうかの境目です。ここで生じたわずかな差は、再帰結合と相互抑制で広がります。
#   遅い時刻には、状態が安定な固定点の近くにあり、少しずれても元に戻るので、効果は小さくなります。
#
# アトラクターモデルには、計算を止める規則を入れていません。
# それでも、境界のあるドリフト拡散モデルとよく似た結果になります。安定な固定点に落ち着くことが、境界と似た働きをするためです。
#
# Kianiらは2008年に、サルの実験で、早い時刻に加えた証拠ほど選択への影響が大きいことを報告しました。
# 証拠を足し続けるだけのモデルでは、この傾向を説明できません。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **保持を妨げる刺激**: コヒーレンス0.3の刺激を1秒間与えて候補1を選ばせ、その1秒後に、集団2だけに 0.3 秒間の入力を加えてください。
#    入力の大きさを $u_0$ の2倍、3倍、4倍にすると、選択はどうなるでしょうか。
# 2. **誤った選択の速さ**: 5.2節で、コヒーレンスを0.128とし、正しく選んだ試行と誤った試行に分けて、決定時間の平均を比べてください。
#    ドリフト拡散モデルでも、同じ比較をしてください。
# 3. **速さと正しさのどちらを優先するか**: ドリフト拡散モデルで、コヒーレンスを0.064とし、境界 $B$ を0.25、0.5、1.0と変えてください。
#    正答率と決定時間はどう変わるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `time = np.arange(0, 4, DT)` とし、`inputs = evidence(np.full(len(time), 0.3)) * (time < 1)[:, None]` を作ります。
#    次に、`inputs[(time >= 2) & (time < 2.3), 1] = 2 * U_0` のように、集団2の入力を加えます。
#    `simulate_attractor(inputs, 500, rng)` で500回試行し、最後の 0.5 秒の発火率を平均します。差が 10 Hz を超えるかどうかで、「候補1のまま」「候補2に変わった」「どちらも低い」の3つに分けてください。
#    左の相平面の、3つの安定な固定点と比べてみましょう。
# 2. 誤りは少ないので、試行を5000回に増やし、
#    `choice, times = decide(simulate_attractor(evidence(np.full(3000, 0.128)), 5000, rng))` を計算します。
#    `times[choice == 0]` と `times[choice == 1]` の平均を比べてください。
#    ドリフト拡散モデルでは、`path = simulate_diffusion(np.full(3000, k_fit * 0.128), bound_fit, 5000, rng)` を計算します。
#    境界に達するまでの時間は `(np.abs(path) < bound_fit).sum(axis=0) * DT` です。`path[-1]` の正負で分けて平均してください。
# 3. `diffusion_theory(0.064, k_fit, bound, t0_fit)` で計算できます。
#    正答率の伸びと、時間の伸びを比べてください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **回路はどう情報を保持し、選択するのか。**
# アトラクターモデルでは、再帰結合と相互抑制が作る安定な状態によって、選択と保持の両方を行えます。
#
# - 刺激を与えると、「どちらも低い」状態が安定でなくなり、2つの集団のどちらかの活動が高くなります。これが選択です。
# - 刺激が消えても、片方の集団だけが高い状態は安定なままです。これが保持です。両立するのは、再帰結合の強さが適度なときです。
# - ドリフト拡散モデルは、証拠の合計と境界だけで、正答率と決定時間をおおまかに説明します。ただし、回路の仕組みや、選択した後の保持は表しません。
# - 選択が決まった後の証拠は、どちらのモデルでもほとんど影響しません。アトラクターモデルでは、安定な状態が境界と似た働きをします。
#
# この回のモデルが保持できるのは、2つの候補のどちらを選んだかだけです。
# また、ワーキングメモリの仕組みには、発火を続ける以外の説明も提案されています。
#
# 次の602では、選択の結果として得られる報酬（reward）から学ぶ仕組みを扱います。
#
# ### 参考文献
#
# - Fuster and Alexander, "Neuron activity related to short-term memory", *Science*, 173(3997), 1971
# - Ratcliff, "A theory of memory retrieval", *Psychological Review*, 85(2), 1978
# - Roitman and Shadlen, "Response of neurons in the lateral intraparietal area during a combined visual discrimination reaction time task",
#   *The Journal of Neuroscience*, 22(21), 2002
# - Wang, "Probabilistic decision making by slow reverberation in cortical circuits", *Neuron*, 36(5), 2002
# - Wong and Wang, "A recurrent network mechanism of time integration in perceptual decisions",
#   *The Journal of Neuroscience*, 26(4), 2006
# - Bogacz et al., "The physics of optimal decision making: A formal analysis of models of performance in two-alternative forced-choice tasks",
#   *Psychological Review*, 113(4), 2006
# - Kiani, Hanks and Shadlen, "Bounded integration in parietal cortex underlies decisions even when viewing duration is dictated by the environment",
#   *The Journal of Neuroscience*, 28(12), 2008
