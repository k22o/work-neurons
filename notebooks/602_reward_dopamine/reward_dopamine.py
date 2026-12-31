# %% [markdown]
# # 602 報酬とドーパミン
#
# **問い: 脳は報酬からどう学ぶのか**
#
# 601では、2つの候補から1つを選ぶ回路を扱いました。どちらを選ぶとよいかは、刺激（stimulus）が示していました。
# このノートブックでは、選んだ結果として得られる報酬（reward）から学ぶ仕組みを扱います。
# 報酬の予測と実際の差を使って学ぶ、TD学習（Temporal Difference learning、時間差分学習）を実装します。
# 次に、この差がドーパミン（dopamine）ニューロンの活動と似た変化をすることを確かめます。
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
# | 報酬 | reward | $r(t)$ | ジュースなど、動物が得ようとするもの。この回では、時刻 $t$ に得た量を数値で表す |
# | 合図 | cue | | 報酬の前に示す光や音 |
# | 試行 | trial | | 合図を示してから報酬が出るまでの、実験の1回分 |
#
# **予測と学習**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 価値 | value | $V(t)$ | 時刻 $t$ より後に得られる報酬の合計の予測。遠い将来の報酬ほど小さく数える |
# | 割引率 | discount factor | $\gamma$ | 報酬が1ステップ遠くなるごとに、価値に掛ける数。0から1の値をとる |
# | 報酬予測誤差 | reward prediction error | $\delta(t)$ | 予測と実際の差。予測よりよければ正、悪ければ負になる |
# | TD学習 | Temporal Difference learning | | 隣り合う時刻の予測の差を使い、価値を更新する方法 |
# | 重み | weight | $w_k$ | 合図から $k$ ステップ後の価値を決める値。学習で変わる |
# | 学習率 | learning rate | $\alpha$ | 1回の更新で、重みをどれだけ変えるか |
#
# **選択**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 選択肢の価値 | action value | $Q_a$ | 選択肢 $a$ を選んだときに得られる報酬の予測 |
# | 逆転 | reversal | | 実験の途中で、よい選択肢と悪い選択肢を入れ替えること |

# %% [markdown]
# ## 2. 直感的な説明
#
# ### 2.1 報酬による学習の神経科学的証拠
#
# ドーパミンニューロンは、中脳（midbrain）にあり、ドーパミンを放出して離れた領域に信号を送ります。主な送り先の1つが線条体（striatum）です。
# 報酬による学習との関係を示す結果が、いくつも報告されています。
#
# - **予測と実際の差に応じて発火が変わる**: SchultzとDayanとMontagueは1997年に、サルの記録を次のようにまとめた。
#   - 予測していない報酬には、発火が増える。
#   - 合図と報酬の関係を学ぶと、合図に対して発火が増え、報酬には反応しなくなる。
#   - 予測した報酬が出ないと、出るはずの時刻に発火が減る。
# - **ドーパミンが、シナプス（synapse）の変化を左右する**: Reynoldsらは2001年に、ラットでドーパミンニューロンのある領域を刺激すると、
#   大脳皮質（cerebral cortex）から線条体へのシナプスが強まることを報告した。この変化には、ドーパミンの受容体（receptor）の活性化が必要だった。
# - **発火を人工的に起こすと、学習が進む**: Steinbergらは2013年に、ラットのドーパミンニューロンを、報酬と同時に光で活動させた。
#   すると、合図に応じて報酬を求める行動が増え、その変化は長く続いた。
#
# 1つ目は、発火の変化が、予測と実際の差に対応することを示しています。残りの2つは、ドーパミンが学習を引き起こす働きを持つことを示しています。
#
# ### 2.2 モデル
#
# 予測と実際の差で学ぶ、という考え方は、1972年のRescorla-Wagnerモデルにもあります。このモデルとTD学習の違いは、時間の扱いです。
#
# | | Rescorla-Wagnerモデル | TD学習 |
# | --- | --- | --- |
# | 予測するもの | その試行の報酬 | その時刻より後の報酬の合計 |
# | 更新の単位 | 試行ごと | 時刻ごと |
# | 誤差が生じる時刻 | 区別しない | 合図の時刻と、報酬の時刻を区別する |
#
# ドーパミンニューロンの反応は、学習によって報酬の時刻から合図の時刻に変わります。これを説明するには、時刻を区別するTD学習が必要です。
#
# TD学習では、報酬が出たときだけでなく、予測が変わったときにも誤差が生じます。
# 合図が示されると、「もうすぐ報酬が出る」と予測が上がるので、まだ報酬がなくても正の誤差が生じます。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 報酬予測誤差
#
# 時間を 0.1 秒ごとのステップに分け、時刻 $t$ の価値を次の式で定義します。$\langle\ \rangle$ は、試行にわたる平均です。
#
# $$
# V(t) = \langle r(t+1) + \gamma\, r(t+2) + \gamma^2 r(t+3) + \cdots \rangle
# $$
#
# 右辺の2項目以降は、1ステップ後の価値 $V(t+1)$ に $\gamma$ を掛けたものです。そこで、$t$ を1つずらすと、次の関係が得られます。
#
# $$
# V(t-1) = \langle r(t) + \gamma V(t) \rangle
# $$
#
# 左辺は1ステップ前の予測、右辺は時刻 $t$ に分かった結果です。正しく予測できていれば、平均して等しくなります。
# 学習の途中の $V$ は予測にすぎず、まだこの関係を満たしません。1回ごとの結果と予測の差が、報酬予測誤差です。
#
# $$
# \delta(t) = r(t) + \gamma V(t) - V(t-1)
# $$
#
# 報酬が1、$\gamma = 0.98$ で、合図の1.5秒後、つまり15ステップ後に報酬が出るとします。学習が終わった後の値は、次のようになります。
#
# | 出来事 | $r(t)$ | $\gamma V(t)$ | $V(t-1)$ | $\delta(t)$ |
# | --- | --- | --- | --- | --- |
# | 学習する前に、報酬が出た | 1 | 0 | 0 | $+1$ |
# | 学習した後に、合図が示された | 0 | 0.74 | 0 | $+0.74$ |
# | 学習した後に、報酬が出た | 1 | 0 | 1 | 0 |
# | 学習した後に、報酬が出なかった | 0 | 0 | 1 | $-1$ |
#
# 0.74は $\gamma^{15}$ です。合図がいつ示されるかは予測できないので、合図の直前の価値は0のままとします。
#
# ### 3.2 価値の学習
#
# 合図からの経過時間ごとに、別の重みを用意します。合図の時刻を $t_c$ とすると、価値は次の式です。
#
# $$
# V(t) = \sum_k w_k\, x_k(t), \qquad
# x_k(t) = \begin{cases} 1 & (t = t_c + k) \\ 0 & (\text{それ以外}) \end{cases}
# $$
#
# $x_k(t)$ は、合図からちょうど $k$ ステップたったときだけ活動する入力を表します。
# 脳が経過時間をどう表しているかには複数の説があり、ここでは最も簡単な形を使います。
#
# 時刻 $t$ に $\delta(t)$ が分かったら、1ステップ前の予測に使った重みを更新します。
#
# $$
# w_k \leftarrow w_k + \alpha\, \delta(t)\, x_k(t-1)
# $$
#
# 予測よりよければ重みを増やし、悪ければ減らします。$\delta = 0$ になると、学習は止まります。
# 直前に活動した入力と、全体に届く $\delta$ の2つで重みが変わります。ドーパミンの量が $\delta$ を伝えるなら、シナプスはこの更新を行えます。
#
# ### 3.3 選択の学習
#
# 同じ考え方で、選択肢の価値も学べます。選択肢 $a$ を選んで報酬 $r$ を得たら、選んだものの価値だけを更新します。
#
# $$
# \delta = r - Q_a, \qquad Q_a \leftarrow Q_a + \alpha\, \delta
# $$
#
# 1回の選択ですぐに結果が出て、その後の予測がないので、$\gamma V(t)$ の項はありません。
# 選択肢1を選ぶ確率は、2つの価値の差で決めます。
#
# $$
# P(1) = \frac{1}{1 + \exp\left[ -\beta (Q_1 - Q_2) \right]}
# $$
#
# $\beta$ が大きいほど、価値の高いほうを確実に選びます。小さいほど、もう一方も試します。

# %% [markdown]
# ## 4. 実装
#
# モデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     cue["合図"] --> x["経過時間を表す入力 x"]
#     x --> v(["価値 V<br>重み w で計算"])
#     v --> d(["報酬予測誤差 δ"])
#     r["報酬 r"] --> d
#     d -.->|"重み w を更新"| v
# ```
#
# 丸い箱は計算する変数、四角い箱は先に決めておく入力です。
# 実線の矢印は、値の計算に使う流れを表します。破線の矢印は、学習で重みが変わる流れを表します。更新には、直前の入力も使います。
# ニューロンの発火は計算しません。$\delta$ を、ドーパミンニューロンの発火率（firing rate）が普段の値からどれだけ変わるかに対応させます。
#
# 1回の試行は3.5秒です。合図を0.5秒、報酬を2.0秒の時刻に示します。グラフ内の文字は英語にしています。

# %%
import matplotlib.pyplot as plt
import numpy as np

from neurons.plotting import BLUE, GRAY, ORANGE, apply_style

apply_style()

DT = 0.1  # 1ステップの長さ [s]
N_STEPS = 35
CUE, REWARD = 5, 20  # 合図と報酬の時刻 [ステップ]
DISCOUNT = 0.98
TIME = np.arange(N_STEPS) * DT


def reward_at(step=REWARD, size=1.0):
    """時刻 step にだけ、大きさ size の報酬がある試行の報酬を返す。"""
    return size * (np.arange(N_STEPS) == step)


def run_trial(x, rewards, weights, rate=0.2, discount=DISCOUNT):
    """1回の試行で weights を直接書き換え、各時刻の報酬予測誤差を返す。"""
    errors = np.zeros(N_STEPS)  # 時刻0には何も起こらない
    for t in range(1, N_STEPS):
        errors[t] = rewards[t] + discount * x[t] @ weights - x[t - 1] @ weights
        weights += rate * errors[t] * x[t - 1]
    return errors


x = np.eye(N_STEPS, k=-CUE)  # 合図からの経過時間を表す入力。形は（時刻、重みの番号）
weights = np.zeros(N_STEPS)
history = np.array([run_trial(x, reward_at(), weights) for _ in range(300)])
value = x @ weights
omitted = run_trial(x, np.zeros(N_STEPS), weights.copy())

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")
image = axes[0].imshow(
    history[:150],
    aspect="auto",
    origin="lower",
    cmap="Blues",
    vmin=0,
    vmax=1,
    extent=(-DT / 2, TIME[-1] + DT / 2, 0.5, 150.5),
)
fig.colorbar(image, ax=axes[0], label="Prediction error")
axes[0].set_ylabel("Trial")
axes[0].set_title("During learning")
axes[1].plot(TIME, value, color=BLUE)
axes[1].set_ylabel("Value V")
axes[1].set_title("After learning")
cases = [
    ("Before learning", history[0]),
    ("After, reward given", history[-1]),
    ("After, reward omitted", omitted),
]
for k, (name, errors) in enumerate(cases):
    axes[2].plot(TIME, errors - 2.5 * k, color=[GRAY, BLUE, ORANGE][k], lw=1.5)
    axes[2].text(3.4, 0.25 - 2.5 * k, name, ha="right", fontsize=9)
axes[2].set_yticks([-6, -5, -4], ["-1", "0", "1"])
axes[2].set_ylabel("Prediction error", loc="bottom")
for ax in axes:
    ax.set_xlabel("Time (s)")
for ax in axes[1:]:
    for step in [CUE, REWARD]:
        ax.axvline(step * DT, color=GRAY, ls=":", lw=1)
plt.show()

for name, errors in cases:
    print(f"{name}: 合図の時刻 {errors[CUE]:+.2f}、報酬の時刻 {errors[REWARD]:+.2f}")
expected = DISCOUNT ** (REWARD - CUE)
np.testing.assert_allclose(history[-1], reward_at(CUE, expected), atol=1e-3)
np.testing.assert_allclose(omitted, reward_at(CUE, expected) - reward_at(), atol=1e-3)

# %% [markdown]
# 左の図は、学習中の誤差です。縦軸は試行の番号、色の濃さは誤差の大きさを表します。
# 最初の試行では、報酬の時刻に誤差が生じます。学習が進むと、誤差は少しずつ早い時刻に移り、最後は合図の時刻に落ち着きます。
# 最初に、報酬の直前の価値が上がります。すると、その1ステップ前に対する誤差が正になり、1つ前の重みも増えます。これを試行ごとに繰り返すためです。
#
# 中央の図は、学習した後の価値です。合図の時刻に上がり、報酬が近づくほど高くなり、報酬を得ると0に戻ります。
#
# 右の図は、3つの場合の誤差を縦にずらして並べたものです。縦の点線は、合図と報酬の時刻です。
#
# - **学習する前（灰色）**: 報酬の時刻に、正の誤差が生じます。
# - **学習した後（青）**: 合図の時刻に正の誤差が生じ、報酬の時刻では0になります。
# - **学習した後に報酬を出さない（オレンジ）**: 出るはずの時刻に、負の誤差が生じます。
#
# これは、2.1節のドーパミンニューロンの反応と同じ特徴です。
#
# ただし、左の図のような少しずつの移動が、実際のドーパミンニューロンでいつも見られるわけではありません。
# 2022年にAmoらは、以前の研究では見つからなかったこの移動が、マウスで見られる場合があることを報告しました。演習3で、移動が目立たなくなる条件を調べます。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 報酬の確率が高いほど、合図への反応が大きく、報酬への反応が小さい
#
# 実際の報酬は、いつも得られるとは限りません。
# 報酬が出る確率 $p$ を合図ごとに変え、学習した後の誤差を、合図の時刻と報酬の時刻に分けて調べます。
#
# 価値は、報酬の平均の予測です。報酬の大きさが1なら、報酬の直前の価値は $p$ になります。そこで、誤差は次のように予想できます。
#
# - 合図の時刻: $\gamma^{15} p$
# - 報酬の時刻: 報酬が出れば $1 - p$、出なければ $-p$

# %%
rng = np.random.default_rng(0)
probabilities = np.array([0, 0.25, 0.5, 0.75, 1])
at_cue, at_reward, at_omission = [], [], []
for p in probabilities:
    weights = np.zeros(N_STEPS)
    given = rng.random(4000) < p
    errors = np.array(
        [run_trial(x, reward_at(size=g), weights, rate=0.03) for g in given]
    )
    # 学習が落ち着いた後の試行だけを平均する
    errors, given = errors[1000:], given[1000:]
    at_cue.append(errors[:, CUE].mean())
    at_reward.append(errors[given, REWARD].mean() if p > 0 else np.nan)
    at_omission.append(errors[~given, REWARD].mean() if p < 1 else np.nan)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
line = np.linspace(0, 1, 2)
axes[0].plot(line, expected * line, color=BLUE, lw=1.2)
axes[0].plot(probabilities, at_cue, "o", color=BLUE)
axes[0].set_title("At the cue")
axes[0].set_ylim(-0.05, 1.05)
axes[1].plot(line, 1 - line, color=BLUE, lw=1.2)
axes[1].plot(probabilities, at_reward, "o", color=BLUE, label="Reward given")
axes[1].plot(line, -line, color=ORANGE, lw=1.2)
axes[1].plot(probabilities, at_omission, "o", color=ORANGE, label="Reward omitted")
axes[1].axhline(0, color=GRAY, ls=":", lw=1)
axes[1].set_title("At the reward time")
axes[1].legend(fontsize=9)
for ax in axes:
    ax.set_xlabel("Reward probability p")
    ax.set_ylabel("Prediction error")
    ax.set_xticks(probabilities)
plt.show()

for k, p in enumerate(probabilities):
    print(
        f"p = {p}: 合図 {at_cue[k]:+.2f}、報酬あり {at_reward[k]:+.2f}、"
        f"報酬なし {at_omission[k]:+.2f}"
    )
np.testing.assert_allclose(at_cue, expected * probabilities, atol=0.03)
np.testing.assert_allclose(at_reward[1:], 1 - probabilities[1:], atol=0.03)
np.testing.assert_allclose(at_omission[:-1], -probabilities[:-1], atol=0.03)

# %% [markdown]
# 点はシミュレーションの平均、線は上で予想した値です。出力の `nan` は、その場合が一度も起こらないことを表します。
#
# 報酬の確率が高いほど、合図の時刻の誤差は大きくなり、報酬が出たときの誤差は小さくなります。
# 同じ量の報酬でも、予測できていた分だけ、誤差は小さくなります。つまり、誤差が表すのは報酬の量そのものではなく、予測との差です。
#
# FiorilloとToblerとSchultzは2003年に、報酬の確率が異なる合図をサルに学習させ、ドーパミンニューロンを記録しました。
# 合図への短い反応は確率が高いほど大きく、報酬への短い反応は確率が高いほど小さいことを報告しています。
# 報酬が出ないときには活動が下がりましたが、確率との関係は、はっきりとは確かめられていません。
#
# 同じ論文では、合図から報酬までの間に少しずつ増える、別の活動も報告されています。この活動は、確率が0.5のときに最大でした。
# この回のモデルは、平均するとこの間の誤差が0になるので、そのままでは説明できません。
#
# ### 5.2 予測誤差を使うと、よい選択肢を選べるようになる
#
# 次に、報酬予測誤差で選択を学びます。2つの選択肢は、それぞれ80%と20%の確率で、大きさ1の報酬を出します。
# 200回選んだところで、2つの確率を入れ替えます。$\beta = 5$ とし、学習率を変えて比べます。
# それぞれの条件で、2000回の独立した実験を平均します。


# %%
N_CHOICES = 400


def learn_choice(rate, beta=5.0, n_agents=2000):
    """各回に、確率の高い選択肢を選んだ割合を返す。"""
    q = np.zeros((n_agents, 2))
    agents = np.arange(n_agents)
    good_fraction = np.empty(N_CHOICES)
    for k in range(N_CHOICES):
        good = 0 if k < N_CHOICES // 2 else 1  # 途中で逆転させる
        p_second = 1 / (1 + np.exp(-beta * (q[:, 1] - q[:, 0])))
        choice = (rng.random(n_agents) < p_second).astype(int)
        rewards = rng.random(n_agents) < np.where(choice == good, 0.8, 0.2)
        q[agents, choice] += rate * (rewards - q[agents, choice])
        good_fraction[k] = (choice == good).mean()
    return good_fraction


rates = [0.03, 0.2, 0.9]
curves = {rate: learn_choice(rate) for rate in rates}

fig, ax = plt.subplots(figsize=(7, 3.8), layout="constrained")
for (rate, curve), color in zip(curves.items(), [GRAY, BLUE, ORANGE], strict=True):
    ax.plot(
        np.arange(N_CHOICES) + 1,
        curve,
        color=color,
        lw=1.5,
        label=f"Learning rate {rate}",
    )
ax.axvline(N_CHOICES // 2 + 0.5, color=GRAY, ls=":", lw=1)
ax.text(N_CHOICES // 2 - 4, 0.5, "Reversal", ha="right", color=GRAY, fontsize=9)
ax.set_xlabel("Choice number")
ax.set_ylabel("Fraction choosing better option")
ax.set_ylim(0, 1.02)
ax.legend(fontsize=9, loc="lower left")
plt.show()

before = {rate: curve[150:200].mean() for rate, curve in curves.items()}
recovery = {
    rate: int(np.argmax(curve[200:] > 0.7)) + 1 for rate, curve in curves.items()
}
for rate in rates:
    print(
        f"学習率 {rate}: 逆転の直前の50回 {before[rate]:.2f}、"
        f"逆転後に0.7を超えるまで {recovery[rate]} 回"
    )
assert before[0.03] > before[0.9] + 0.08 and before[0.2] > before[0.9] + 0.08
assert recovery[0.03] > 3 * recovery[0.2] > 3 * recovery[0.9]

# %% [markdown]
# どの学習率でも、よい選択肢を選ぶ割合が増えます。正解を教えなくても、報酬と予測の差だけで、よい選択肢を見つけられます。
#
# 確率を入れ替えた直後は、これまで選んでいたものを選び続けるので、割合が大きく下がります。
# 予測より報酬が少なくなり、負の誤差が続くと、その価値が下がります。やがて、もう一方を選ぶようになります。
#
# 学習率には、一長一短があります。
#
# - **小さい（灰色）**: 学習が落ち着くと、よい選択肢を選ぶ割合が最も高くなります。ただし、最初の学習にも、逆転した後の回復にも時間がかかります。
# - **大きい（オレンジ）**: 最初の学習も、逆転した後の回復も速くなります。ただし、直前の1回の結果に左右されるので、割合は低いままです。
# - **中間（青）**: 高い割合と速い回復を、ある程度両立します。
#
# 適した学習率は、環境がどれくらい速く変わるかによって異なります。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **阻止（blocking）**: まず、合図Aだけを示して報酬を与え、300回学習させてください。
#    次に、AとBを同時に示して同じ報酬を与え、さらに300回学習させてください。
#    その後、Bだけを示すと、価値はどうなるでしょうか。Aの学習を省いた場合とも比べてください。
# 2. **割引率と待ち時間**: 割引率を0.98と0.9にし、合図から報酬までを0.5秒、1.5秒、2.5秒と変えてください。
#    学習した後の、合図の時刻の誤差を比べてください。
# 3. **適格度トレース（eligibility trace）**: 直前だけでなく、それより前に活動した入力の重みも更新するように、`run_trial` を変えてください。
#    4節の左の図で見た、誤差の移動はどうなるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. 2つの合図に、別々の重みを用意します。`none = np.zeros_like(x)` とすると、
#    Aだけの入力は `np.hstack([x, none])`、同時の入力は `np.hstack([x, x])`、Bだけの入力は `np.hstack([none, x])` です。
#    重みは `np.zeros(2 * N_STEPS)` から始めます。Bだけの価値は、入力と重みの積で求められます。
#    AとBを同時に示す学習が始まったとき、報酬予測誤差がどうなっているかを考えてください。
# 2. 合図の時刻は変えず、報酬を `reward_at(CUE + delay)` で動かします。`delay` は、0.5秒なら5ステップです。
#    割引率は、`run_trial` の引数 `discount` で変えます。重みは、条件ごとに0から始めてください。
#    誤差は、300回の学習の後に、`errors[CUE]` を読みます。
# 3. 過去の入力の記録 `trace` を、試行の初めに `np.zeros(N_STEPS)` とします。
#    各時刻で `trace = discount * decay * trace + x[t - 1]` と更新し、`weights += rate * errors[t] * trace` とします。
#    `decay` を0、0.9、1.0と変えて比べてください。0なら、元の `run_trial` と同じです。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **脳は報酬からどう学ぶのか。**
# 報酬そのものではなく、予測と実際の差を使って学ぶ、という説明が有力です。ドーパミンニューロンの活動は、この差と似た変化をします。
#
# - 予測よりよければ価値を上げ、悪ければ下げます。予測が正しくなると、学習は止まります。
# - TD学習では、隣り合う時刻の予測の差も誤差になります。このため、学習が進むと、誤差は報酬の時刻から合図の時刻に移ります。
# - 誤差は、報酬の確率に応じて変わります。予測できていた分だけ、報酬の時刻の誤差は小さくなります。
# - 同じ誤差で、選択も学べます。正解を教えなくても、よい選択肢を選べるようになります。
#
# この回のモデルは、ドーパミンの働きの一部だけを扱っています。
# ドーパミンは運動や意欲にも関わり、ニューロンによって反応が異なることも報告されています。
#
# 次の701では、報酬も正解も使わず、STDP（Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性）だけで画像の特徴を学びます。
#
# ### 参考文献
#
# - Sutton, "Learning to predict by the methods of temporal differences", *Machine Learning*, 3(1), 1988
# - Montague, Dayan and Sejnowski, "A framework for mesencephalic dopamine systems based on predictive Hebbian learning",
#   *The Journal of Neuroscience*, 16(5), 1996
# - Schultz, Dayan and Montague, "A neural substrate of prediction and reward", *Science*, 275(5306), 1997
# - Reynolds, Hyland and Wickens, "A cellular mechanism of reward-related learning", *Nature*, 413(6851), 2001
# - Fiorillo, Tobler and Schultz, "Discrete coding of reward probability and uncertainty by dopamine neurons",
#   *Science*, 299(5614), 2003
# - Steinberg et al., "A causal link between prediction errors, dopamine neurons and learning",
#   *Nature Neuroscience*, 16(7), 2013
# - Amo et al., "A gradual temporal shift of dopamine responses mirrors the progression of temporal difference error in machine learning",
#   *Nature Neuroscience*, 25, 2022
