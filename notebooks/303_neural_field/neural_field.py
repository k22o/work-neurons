# %% [markdown]
# # 303 神経場モデル
#
# **問い: 活動の空間的なまとまりは、どのように生まれ、保たれるか**
#
# 302では、集団の活動を1つの変数で表しました。集団の中のどのニューロン（neuron）が活動しているかは、区別しませんでした。
# このノートブックでは、位置ごとの活動を計算する神経場モデル（neural field model）を使い、一部の位置だけで活動が高い状態を調べます。
#
# ### 神経場モデルとは
#
# 神経場モデルは、**多数のニューロンの活動を、位置と時間の関数として表すモデル**です。
# 位置ごとに値が決まる量を場（field）と呼ぶので、この名前があります。
#
# - **計算するもの**: それぞれの位置にあるニューロンの集団の、平均の活動。302と同じく、スパイク（spike）を1つずつ計算することはない。
# - **活動の決まり方**: 各位置の集団は、ほかのすべての位置から入力を受ける。入力の強さは、2つの位置の距離で決まる。
# - **調べられること**: 活動が、どの位置に生じ、どう広がり、いつまで続くか。
#
# 位置は、脳の中の場所とは限りません。「右向きの刺激（stimulus）によく反応する」のような、ニューロンの反応の特徴の順に並べることもあります。
# この回では、覚える刺激の位置の順に、集団を並べます。
#
# 近くへの興奮（excitation）と、遠くへの抑制（inhibition）を生む結合を加えると、一部の位置だけで活動が高い状態が生まれます。
# この状態は、刺激が消えた後も続き、刺激の位置を覚える働きをします。
#
# ### 位置を覚えるニューロン
#
# Funahashiらは1989年に、画面のどこに光が出たかを覚えておく課題をサルに行わせ、前頭前野（prefrontal cortex）を記録しました。
# 光が消えた後の待ち時間にも発火（firing）が変化するニューロンが見つかり、その多くで、変化の大きさが光の位置によって違いました。
#
# このモデルでは、この活動を、光の位置に対応する集団だけが活動している状態として表します。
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
# ### モデル
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 神経場モデル | neural field model | | 多数のニューロンの活動を、位置と時間の関数として表すモデル |
# | 入力の合計 | total input | $u(x, t)$ | 位置 $x$ の集団が受け取る入力を合計し、時間方向にならした値 |
# | 応答関数 | response function | $f(u)$ | 入力の合計と、活動の強さ（0から1）との関係 |
# | しきい値 | threshold | $\theta$ | 活動が 0.5 になる入力の合計 |
# | 時定数 | time constant | $\tau$ | $u$ が、受け取る入力で決まる値に近づく速さの目安 |
# | 結合関数 | connectivity kernel | $w(d)$ | 距離 $d$ だけ離れた集団から受ける影響の大きさ。正なら興奮、負なら抑制 |
# | 側抑制 | lateral inhibition | | 活動している集団が、離れた位置の集団を抑制すること |
#
# ### 活動と記憶
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | バンプ | bump | | 一部の位置だけで活動が高い、活動のまとまり |
# | バンプの幅 | bump width | $a$ | 入力の合計がしきい値を超えている範囲の長さ |
# | 手がかり刺激 | cue | | 覚える位置を示すために、短い時間だけ与える刺激 |
# | 安定 | stable | | 状態が少しずれても、元に戻る性質。戻らずに離れる場合は不安定（unstable）と呼ぶ |

# %% [markdown]
# ## 2. 考え方
#
# 位置の順に並んだ集団の一部に、手がかり刺激を短い時間だけ与えるとします。刺激が消えた後の活動は、2つの影響の釣り合いで決まります。
#
# - **近くへの興奮**: 活動している集団が互いを興奮させるので、刺激が消えても活動が続く。ただし、興奮は隣にも届くので、活動の範囲は外へ広がろうとする。
# - **遠くへの抑制**: 活動の範囲が広いほど抑制が強くなり、広がりを止める。
#
# このため、抑制の強さによって、結果は3通りに分かれると予想できます。
#
# | 抑制 | 刺激が消えた後の活動 |
# | --- | --- |
# | 弱すぎる | 広がりが止まらず、すべての位置が活動する |
# | 適度 | 決まった幅で止まり、バンプになる |
# | 強すぎる | 活動を保てず、消える |
#
# また、どの位置でも結合の仕方が同じなら、バンプはどの位置にも同じように作れます。つまり、刺激の位置を覚えられます。
#
# 予想を3.3節で式にし、5節で確かめます。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 空間に広げた発火率の式
#
# 302では、集団の活動の変化を $\tau \frac{dr}{dt} = -r + F(x)$ と表しました。
# ここでは、活動の代わりに、入力の合計 $u$ を変数にします。活動は $f(u)$ で求めます。
#
# 位置 $x$ の集団は、すべての位置 $y$ の活動 $f(u(y, t))$ を、結合関数で重みをつけて受け取ります。
#
# $$
# \tau \frac{\partial u(x, t)}{\partial t} = -u(x, t) + \int w(x - y)\, f(u(y, t))\, dy + s(x, t)
# $$
#
# $s(x, t)$ は手がかり刺激です。Amariは1977年に、この形の式で、近くを興奮させ遠くを抑制する場合の活動を調べました。
#
# 位置は、円の上の角度 $-180°$ から $180°$ で表します。両端はつながっているので、端の影響を考えずに済みます。
# 距離 $d$ は、円に沿って近いほうを測ります。最も遠い位置までの距離は 180° です。
#
# ### 3.2 結合関数
#
# 近くへの興奮をガウス関数（Gaussian function）で、抑制を、距離によらない一定の値で表します。
#
# $$
# w(d) = \frac{J}{\sqrt{2\pi}\,\sigma} \exp\left( -\frac{d^2}{2\sigma^2} \right) - \frac{g}{360}
# $$
#
# $J$ は興奮の強さ、$\sigma$ は興奮が届く範囲、$g$ は抑制の強さです。
# 近くでは興奮が抑制を上回り、遠くでは抑制だけが残るので、合計は側抑制になります。
#
# 実際の回路では、抑制は抑制性ニューロン（inhibitory neuron）を経由します。このモデルでは、集団から集団への直接の影響としてまとめます。
#
# ### 3.3 バンプの幅が決まる条件
#
# 計算を簡単にするため、応答関数を、しきい値を超えたら1、それ以外は0の階段関数（step function）とします。
#
# 刺激が消えた後に、幅 $a$ の範囲だけが活動しているとします。時間がたって $u$ が変わらなくなると、3.1節の式の左辺は0です。
# このとき、範囲の端が受け取る入力の合計は、端から距離 $0$ から $a$ までの集団の影響を足したものです。これを $W(a)$ とします。
#
# $$
# W(a) = \int_0^a w(d)\, dd
# $$
#
# $a$ が 180° を超える部分では、反対側から測った近いほうの距離を $d$ に使います。
#
# 端は、活動する範囲としない範囲の境目なので、入力の合計がしきい値に等しくなります。
#
# $$
# W(a) = \theta
# $$
#
# この条件を満たす幅のうち、安定なのは $w(a) < 0$ のものです。範囲が少し広がったときの端の入力は、$W(a)$ の傾き $w(a)$ で決まるためです。
# $a$ が 180° を超えるときは、$w$ の距離にも近いほうを使います。
#
# - **$w(a) < 0$**: 広がると、端の入力がしきい値を下回る。端の活動が止まり、範囲は元の幅に戻る。狭まったときは、逆に広がって戻る。
# - **$w(a) > 0$**: 広がると、端の入力がしきい値を上回り、さらに広がる。狭まると、さらに狭まる。このため不安定である。
#
# $g$ を大きくすると、$W(a)$ は全体に下がります。$W(a)$ がどの幅でも $\theta$ に届かなければ、バンプは存在しません。
# 逆に $g$ が小さく、幅を広げても $W(a)$ が $\theta$ を下回らなければ、広がりは止まりません。

# %% [markdown]
# ## 4. 実装
#
# 円を 2° ごとに区切り、180個の集団を並べます。構成は次のとおりです。
#
# ```mermaid
# flowchart LR
#     cue["手がかり刺激<br>（0.25 秒だけ）"] --> near(["位置 x の集団"])
#     near <-->|"近い: 興奮"| next(["近くの集団"])
#     near <-->|"遠い: 抑制"| far(["離れた集団"])
# ```
#
# 丸い箱は計算する集団、四角い箱は外から与える入力です。両向きの矢印は、互いに影響し合うことを表します。
# 図では位置 $x$ から見た結合だけを描きましたが、180個の集団のすべてが同じ結合を持ちます。
# 抑制は近くの集団からも届きますが、近くでは興奮が上回るので、図では省きました。
# 手がかり刺激は、覚える位置に近い集団ほど強く与えます。ニューロンを1個ずつ計算することはありません。
#
# 応答関数には、302と同じくシグモイド関数（sigmoid function）を使います。階段関数に近づけるため、しきい値の近くで急に立ち上がる形にします。
#
# 3.1節の式は、101と同じくオイラー法（Euler method）で解きます。抑制はどの距離でも同じ強さなので、全体の活動の平均に $g$ を掛けるだけで求められます。
#
# 単位は、時間が ms、位置が度です。$u$ と活動には単位がありません。グラフ内の文字は英語にしています。
# パラメータは、仕組みを見やすくするために選んだ値です。

# %%
import matplotlib.pyplot as plt
import numpy as np

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()

DX = 2.0  # 位置の刻み [度]
X = np.arange(-180, 180, DX)  # 集団の位置 [度]
DT, TAU = 1.0, 10.0  # 時間の刻みと時定数 [ms]
J, SIGMA = 10.0, 20.0  # 興奮の強さと、届く範囲 [度]
G = 24.0  # 抑制の強さ
THETA, SLOPE = 1.0, 0.2  # しきい値と、応答関数の立ち上がりの幅
CUE_TIME = 250  # 手がかり刺激を与える時間 [ms]
EVERY = 10  # 活動を記録する間隔（ステップ数）


def distance(x, y):
    """円に沿って測った、y から x への符号つきの距離 [度]。"""
    return (x - y + 180) % 360 - 180


def excitation(d):
    """距離 d [度] の集団から受ける興奮の大きさ。"""
    return J / (np.sqrt(2 * np.pi) * SIGMA) * np.exp(-(d**2) / (2 * SIGMA**2))


def response(u):
    """応答関数 f(u)。"""
    return 1 / (1 + np.exp((THETA - u) / SLOPE))


def cue(center):
    """center [度] を中心とする手がかり刺激。配列を渡すと、形は（条件、位置）になる。"""
    d = distance(X, np.asarray(center)[..., None])
    return 3 * np.exp(-(d**2) / (2 * SIGMA**2))


EXCITATION = excitation(distance(X[:, None], X)) * DX


def simulate(stimuli, duration, g=G):
    """神経場モデルをオイラー法で解き、活動を返す。形は（時刻、条件、位置）。

    stimuli は（始まりの時刻、終わりの時刻、位置ごとの強さ）のリスト。時刻の単位は ms。
    強さの形を（条件、位置）にするか、g を長さが条件の数の配列にすると、
    複数の条件を同時に計算する。
    """
    g = np.reshape(g, (-1, 1))
    shape = np.broadcast_shapes(g.shape, *[np.shape(s) for _, _, s in stimuli])
    u = np.zeros((shape[0], len(X)))
    record = []
    for k in range(round(duration / DT)):
        activity = response(u)
        if k % EVERY == 0:
            record.append(activity)
        total = activity @ EXCITATION - g * activity.mean(axis=1, keepdims=True)
        for start, end, strength in stimuli:
            if start <= k * DT < end:
                total = total + strength
        u = u + DT / TAU * (total - u)
    return np.array(record)


def width(activity):
    """活動が 0.5 を超えている範囲の長さ [度]。"""
    return (activity > 0.5).sum(axis=-1) * DX


def bump_center(activity):
    """活動を重みとして位置を平均し、バンプの中心 [度] を求める。"""
    # 円の上の位置なので、長さ1のベクトルに変えて足し、合計の向きを求める
    return np.degrees(np.angle(activity @ np.exp(1j * np.radians(X))))


# %% [markdown]
# 位置 0° に手がかり刺激を 0.25 秒だけ与え、その後の活動を見ます。
# 続いて、手がかり刺激の位置を7通りに変え、1.5 秒後のバンプの中心を求めます。

# %%
activity = simulate([(0, CUE_TIME, cue([0.0]))], 1500)[:, 0]
time = np.arange(len(activity)) * EVERY * DT / 1000  # [s]

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
image = axes[0].imshow(
    activity.T,
    origin="lower",
    aspect="auto",
    extent=(0, 1.5, -180, 180),
    cmap="Blues",
    vmin=0,
    vmax=1,
)
fig.colorbar(image, ax=axes[0], label="Activity")
axes[0].axvline(CUE_TIME / 1000, color=ORANGE, ls="--", lw=1.5)
axes[0].text(CUE_TIME / 1000 + 0.03, 145, "Cue off", color=ORANGE, fontsize=9)
axes[0].set_xlabel("Time (s)")
axes[0].set_ylabel("Position (deg)")
d = np.linspace(-180, 180, 721)
axes[1].plot(d, excitation(d) - G / 360, color=BLUE)
axes[1].axhline(0, color=GRAY, lw=1)
axes[1].set_xlabel("Distance d (deg)")
axes[1].set_ylabel("w(d)")
axes[1].set_title("Connectivity")
axes[0].set_yticks([-180, -90, 0, 90, 180])
axes[1].set_xticks([-180, -90, 0, 90, 180])
plt.show()

print(f"1.5 秒後のバンプの幅: {width(activity[-1]):.0f}°")
positions = np.arange(-150, 151, 50.0)
kept = bump_center(simulate([(0, CUE_TIME, cue(positions))], 1500)[-1])
print(
    f"手がかり刺激の位置とバンプの中心の差: 最大 {np.abs(kept - positions).max():.2f}°"
)
quiet = simulate([], 1500)
print(f"刺激を与えない場合の活動の最大値: {quiet.max():.3f}")

assert width(activity[-1]) == width(activity[len(activity) // 2])
assert np.abs(kept - positions).max() < 0.5
assert quiet.max() < 0.01

# %% [markdown]
# 左の図は、位置ごとの活動の時間変化です。右の図は、3.2節の結合関数です。
#
# - 刺激が消えた後も、0° の周りの約 60° の範囲だけで、活動が高いまま続きます。これがバンプです。
# - 刺激の位置を変えると、バンプはその位置に残ります。つまり、刺激の位置を覚えています。
# - 刺激を与えなければ、どの位置の活動もほぼ0のままです。
#
# 同じ回路に「どの位置の活動もほぼ0の状態」と「バンプがある状態」があり、手がかり刺激が、前者から後者へ切り替えました。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 抑制の強さで、活動は3通りに分かれる
#
# 抑制の強さ $g$ を4、24、48に変え、同じ手がかり刺激を与えます。
# 活動する範囲の幅の時間変化を調べ、3.3節の $W(a)$ を使って、違いが生じる理由を考えます。

# %%
strengths = np.array([4.0, 24.0, 48.0])
widths = width(simulate([(0, CUE_TIME, cue([0.0]))], 1500, g=strengths))

da = 0.5
a = np.arange(0, 360 + da, da)
middle = a[1:] - da / 2  # 積分の各区間の中央
W_exc = np.append(0, np.cumsum(excitation(distance(middle, 0)) * da))
W = W_exc - strengths[:, None] * a / 360
stop = a[W[1] > THETA].max()  # g = 24 で、広がりが止まる幅

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.7), layout="constrained")
for k, color in enumerate([ORANGE, BLUE, GRAY]):
    label = f"g = {strengths[k]:.0f}"
    axes[0].plot(time, widths[:, k], color=color, label=label)
    axes[1].plot(a, W[k], color=color, label=label)
axes[0].axvline(CUE_TIME / 1000, color=GRAY, ls="--", lw=1.2)
axes[0].text(CUE_TIME / 1000 + 0.03, 200, "Cue off", color=GRAY, fontsize=9)
axes[0].set_yticks([0, 90, 180, 270, 360])
axes[0].set_xlabel("Time (s)")
axes[0].set_ylabel("Active width (deg)")
axes[0].legend(fontsize=9, loc="center right")
axes[1].axhline(THETA, color=GRAY, ls=":", lw=1.2)
axes[1].plot(stop, THETA, "o", color="black", ms=7)
axes[1].set_xlim(0, 360)
axes[1].set_xticks([0, 90, 180, 270, 360])
axes[1].set_ylim(-2, 7)
axes[1].set_xlabel("Width a (deg)")
axes[1].set_ylabel("W(a)")
axes[1].legend(fontsize=9)
plt.show()

assert widths[-1, 0] == 360 and widths[-1, 2] == 0
assert abs(widths[-1, 1] - stop) <= 2 * DX
assert W[0, a > 90].min() > THETA > W[2].max()

# %% [markdown]
# 左の図は、活動する範囲の幅の時間変化です。$g = 4$ では、刺激を与えている間に全体へ広がり、刺激が消えても元に戻りません。
# $g = 24$ では、刺激が消えた後に約 60° に保たれます。$g = 48$ では、刺激が消えるとすぐに活動も消えます。
#
# 右の図は、3.3節の $W(a)$ です。幅が $a$ のときに、範囲の端が受け取る入力の合計を表します。点線はしきい値 $\theta$ です。
#
# - **$g = 4$**: $W(a)$ は、一度しきい値を超えると、幅をどれだけ広げても下回りません。広がりが止まらず、すべての位置が活動します。
# - **$g = 24$**: $W(a)$ は、一度しきい値を超えた後、黒い点で再び下回ります。広がりは、この約 60° の幅で止まります。
# - **$g = 48$**: $W(a)$ は、どの幅でもしきい値に届きません。このため、活動を保てません。
#
# 抑制が強いほど $W(a)$ は下がり、しきい値を下回る幅が狭くなるので、残るバンプも狭くなります。
# バンプの幅を決めているのは、手がかり刺激ではなく、結合です。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **2つの位置**: 0° と 60° に、同時に手がかり刺激を与えてください。2つの位置を覚えられるでしょうか。0° と 120° ではどうなるでしょうか。
# 2. **途中で加わる刺激**: 0° のバンプができた後、1 秒の時点で、別の位置に同じ強さの刺激を 0.25 秒だけ与えてください。
#    位置を 60° と 135° にすると、バンプの中心はそれぞれどうなるでしょうか。2つ目の刺激の強さを半分にすると、どうなるでしょうか。
# 3. **位置による違い**: すべての時刻に、位置によってわずかに違う入力 $0.05 \cos(3x)$ を加えてください。
#    4節の7つのバンプは、手がかり刺激の位置にとどまるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. 刺激は `cue([0.0]) + cue([60.0])` で作れます。最後の活動を、位置 `X` を横軸にして描いてください。
#    2つの活動の範囲は、近ければ重なって1つにまとまります。離れていれば、互いを抑制します。
#    同じ幅のバンプが2つあると、抑制は1つのときの2倍になります。5節の $g = 48$ の結果と比べてください。
#    また、`cue([0.0]) + 0.98 * cue([120.0])` のように、片方をわずかに弱くすると、どうなるでしょうか。
# 2. `simulate([(0, 250, cue([0.0])), (1000, 1250, cue([60.0]))], 2500)` で計算し、`bump_center` で中心を調べます。
#    0° のバンプは、どちらの刺激の位置も抑制しています。刺激がこの抑制を上回れるかを考えてください。
#    また、刺激はガウス関数の形に広がっています。バンプの端（約 ±30°）に届くのは、どちらの刺激でしょうか。
#    強さを半分にするには、`0.5 * cue([60.0])` とします。
# 3. `simulate([(0, 250, cue(positions)), (0, 4250, 0.05 * np.cos(np.radians(3 * X)))], 4250)` で計算します。
#    バンプが集まる位置と、加えた入力が最も大きい位置を比べてください。
#    実際の回路では、結合や入力が位置によって少しずつ違うと考えられます。その場合、どの位置も同じ正確さで覚えられるでしょうか。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **活動の空間的なまとまりは、どのように生まれ、保たれるか。**
# 近くへの興奮が活動を保ち、遠くへの抑制が広がりを止めることで、決まった幅のバンプが生まれ、保たれます。
#
# - バンプの幅は、端が受け取る入力の合計がしきい値に等しくなる条件で決まります。
# - 抑制が弱すぎると活動は全体に広がり、強すぎると消えます。バンプが残るのは、抑制が適度なときです。
# - どの位置でも結合が同じなら、バンプはどの位置にもとどまれるので、刺激の位置を覚えられます。
#
# この回のモデルは、抑制を直接の影響としてまとめ、スパイクも計算しません。
# Compteらは2000年に、スパイクを1つずつ計算する回路で、位置を覚える課題の間の活動を再現しました。
#
# 次の401では、ニューロンの活動によって結合の強さが変わる仕組みを調べます。
#
# ### 参考文献
#
# - Amari, "Dynamics of pattern formation in lateral-inhibition type neural fields", *Biological Cybernetics*, 27(2), 1977
# - Funahashi, Bruce and Goldman-Rakic, "Mnemonic coding of visual space in the monkey's dorsolateral prefrontal cortex",
#   *Journal of Neurophysiology*, 61(2), 1989
# - Compte, Brunel, Goldman-Rakic and Wang, "Synaptic mechanisms and network dynamics underlying spatial working memory in a cortical network model",
#   *Cerebral Cortex*, 10(9), 2000
