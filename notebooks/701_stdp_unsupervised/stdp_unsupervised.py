# %% [markdown]
# # 701 STDPによる教師なし学習
#
# **問い: 局所的な学習則だけで画像の特徴を獲得できるか**
#
# 401では、受け取る側のニューロンが1個のときに、STDP（Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性）が
# 入力を選び出すことを確かめました。
# このノートブックでは、受け取る側を多数に増やし、手書き数字の画像を見せます。
# どの画像がどの数字かは教えません。ニューロンが数字の形を分担して学ぶかどうかと、そのために何が必要かを調べます。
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
# **回路**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | SNN | Spiking Neural Network、スパイキングニューラルネットワーク | | スパイク（spike）で情報をやりとりするニューラルネットワーク |
# | 発火 | firing | | ニューロンがスパイクを出すこと |
# | 膜電位 | membrane potential | $v_i$ | 出力ニューロン $i$ の電位。しきい値（threshold）に達すると発火する |
# | 重み | weight | $w_{ji}$ | 入力 $j$ から出力ニューロン $i$ への結合の強さ。1回のスパイクで膜電位が上がる量とする |
# | 側抑制 | lateral inhibition | | 発火したニューロンが、同じ層のほかのニューロンの発火を抑える働き |
# | 受容野 | receptive field | | ニューロンが反応する入力の範囲や形。この回では、1個の出力ニューロンの64個の重みを、画像と同じ形に並べたもの |
#
# **学習**
#
# | 用語 | 英語 | 記号 | 説明 |
# | --- | --- | --- | --- |
# | 教師なし学習 | unsupervised learning | | 正解を与えずに、データの特徴を学ぶこと |
# | ラベル | label | | 画像がどの数字かを示す正解。この回では、学習が終わった後にだけ使う |
# | STDP | Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性 | | スパイクの時刻の差によって重みが変わる性質。また、それを表す学習則（learning rule） |
# | 局所的な学習則 | local learning rule | | シナプス（synapse）の両側のニューロンが持つ情報だけで、重みを変える規則 |
# | トレース | trace | $s_j$ | 入力 $j$ の最近のスパイクの記録。スパイクのたびに1増え、時間とともに0に戻る |
# | 重みの正規化 | weight normalization | $W$ | ニューロンごとに、重みの合計を一定の値 $W$ に保つこと |
# | しきい値の調整 | adaptive threshold | $\theta_i$ | 発火するたびに、そのニューロンのしきい値を上げること。記号は上げた量の合計 |
# | 正答率 | accuracy | | 数字を正しく当てた画像の割合 |

# %% [markdown]
# ## 2. 直感的な説明
#
# ### 2.1 1個のニューロンが学ぶこと
#
# 画像の明るい画素（pixel）ほど、多くのスパイクを出すことにします。
# 出力ニューロンが発火したとき、直前には、明るい画素から多くのスパイクが届いています。
# STDPは、発火の直前に届いた入力の重みを増やします。そのため、重みは、発火したときに見ていた画像の形に近づきます。
#
# 重みが画像の形に近づくと、似た画像が来たときに発火しやすくなります。すると、重みはさらにその形に近づきます。
#
# ### 2.2 多数のニューロンで分担する
#
# ニューロンを増やすだけでは、分担は生じません。どのニューロンも同じ画像を見て、同じ規則で学ぶからです。
# そこで、2つの仕組みを加えます。
#
# - **側抑制**: 1個が発火すると、ほかのニューロンの膜電位を下げる。1枚の画像から学ぶニューロンが少数に絞られるので、
#   それぞれが異なる画像を学べる。
# - **しきい値の調整**: 発火するたびに、しきい値を上げる。よく発火するニューロンほど発火しにくくなるので、
#   少数のニューロンがすべての画像に反応するのを防ぐ。
#
# 5.2節で、片方ずつ外して、どちらも必要かどうかを確かめます。
#
# ### 2.3 実際の脳との関係
#
# この回のモデルは、DiehlとCookが2015年に発表したSNNを簡単にしたものです。
# 元のモデルは、28×28画素の手書き数字のデータであるMNIST（Modified National Institute of Standards and Technology）を使います。
# 出力ニューロンが100個のときに82.9%、6400個のときに95.0%の正答率を報告しています。
#
# それぞれの仕組みには、対応する現象が知られています。
#
# - **STDP**: 大脳皮質（cerebral cortex）や海馬（hippocampus）で見つかっている（401）。
# - **重みの正規化**: 大脳皮質のニューロンでは、活動に応じて、シナプスの強さ全体が調整される（401）。
# - **しきい値の調整**: Desaiらは1999年に、培養した大脳皮質のニューロンの活動を2日間止めると、しきい値が下がることを報告した。
#   活動に応じて発火しやすさが変わる点は同じだが、この回では1回の発火ごとに変えるので、ずっと速い。
# - **側抑制**: 大脳皮質では、興奮性ニューロン（excitatory neuron）が抑制性ニューロン（inhibitory neuron）を介して、互いに抑え合う。
#
# ただし、重みの正規化には、そのニューロンが持つ重みの合計が必要です。401のSTDPと違い、1つのシナプスの両側の活動だけでは決まりません。
# それでも、合計は受け取る側のニューロン自身の情報なので、この回では局所的な学習則に含めます。正解や、回路全体の誤差は使いません。

# %% [markdown]
# ## 3. 数式の導出
#
# ### 3.1 入力と出力ニューロン
#
# 画素 $j$ の明るさを $x_j$（0から1）とします。入力 $j$ は、発火率（firing rate）が $x_j$ に比例するポアソン過程（Poisson process）です。
# 1ステップ $\Delta t$ の間にスパイクが届く確率は、$r_{max} x_j \Delta t$ です。$r_{max}$ は、最も明るい画素の発火率です。
#
# 出力ニューロンは、101のLIF（Leaky Integrate-and-Fire、漏れ積分発火）モデルです。
# 時刻 $t$ に入力 $j$ からスパイクが届くと $z_j(t) = 1$、届かなければ0として、膜電位を次のように更新します。
#
# $$
# v_i(t) = E_L + \left[ v_i(t - \Delta t) - E_L \right] e^{-\Delta t / \tau} + \sum_j w_{ji}\, z_j(t)
# $$
#
# $\tau$ は膜時定数（membrane time constant）、$E_L$ は静止膜電位（resting membrane potential）、$V_{th}$ は調整する前のしきい値です。
#
# $v_i$ が $V_{th} + \theta_i$ に達したら発火させ、$E_L$ に戻します。その後の2 msは不応期（refractory period）とし、膜電位を $E_L$ に保ちます。
# 同時に、発火しなかったニューロンの膜電位を、$E_L$ より30 mV低い値にします。これが側抑制です。
#
# ### 3.2 学習則
#
# 401のSTDPには、重みを増やす長期増強（Long-Term Potentiation、LTP）と、減らす長期抑圧（Long-Term Depression、LTD）がありました。
# この回では、長期増強だけを残し、重みを減らす働きは重みの正規化に任せます。
#
# 入力 $j$ のトレースは、次の式で変わります。$\tau_s$ は、トレースが0に戻る速さを決める時定数（time constant）です。
#
# $$
# s_j(t) = s_j(t - \Delta t)\, e^{-\Delta t / \tau_s} + z_j(t)
# $$
#
# 出力ニューロン $i$ が発火したら、次の順に更新します。
#
# $$
# w_{ji} \leftarrow w_{ji} + \eta\, s_j, \qquad
# w_{ji} \leftarrow w_{ji}\, \frac{W}{\sum_k w_{ki}}, \qquad
# \theta_i \leftarrow \theta_i + \theta_+
# $$
#
# $\eta$ は学習率（learning rate）、$\theta_+$ は1回の発火でしきい値を上げる量です。
# 発火しなかったニューロンの重みは変えません。
#
# ### 3.3 重みは何に近づくか
#
# 更新の前は、重みの合計が $W$ です。トレースの合計を $S = \sum_k s_k$ とすると、2つの式をまとめた変化は次のようになります。
# $\eta$ が小さいとして、$\eta^2$ 以上の項は無視します。
#
# $$
# \Delta w_{ji} = (w_{ji} + \eta s_j)\, \frac{W}{W + \eta S} - w_{ji}
# \approx \eta \left( s_j - \frac{S}{W} w_{ji} \right)
# $$
#
# 括弧の中の1項目が増える量、2項目が減る量です。直前にスパイクが届かなかった入力は $s_j = 0$ なので、重みが減ります。
# 増える項と、今の重みに比例して減る項の組み合わせは、401のOja則（Oja's rule）と同じ形です。
#
# 平均の変化が0になるのは、次のときです。$\langle\ \rangle_i$ は、ニューロン $i$ が発火した時点での平均を表します。
#
# $$
# w_{ji} = W \frac{\langle s_j \rangle_i}{\langle S \rangle_i}
# $$
#
# トレース $s_j$ の平均は画素の明るさ $x_j$ に比例するので、重みは、**そのニューロンが発火したときに見ていた画像の平均**に近づきます。
# ただし、1回の発火で、今の重みは約 $\eta S / W$ の割合だけ減ります。古い画像の影響は薄れるので、最近の画像ほど強く残ります。
# 4節で、この予想を確かめます。

# %% [markdown]
# ## 4. 実装
#
# モデルの全体は、次のとおりです。
#
# ```mermaid
# flowchart LR
#     image["画像<br>8×8画素"] --> spikes["入力のスパイク列 64本<br>（乱数で作成）"]
#     spikes -->|"重み w"| out(["出力ニューロン<br>LIF 100個<br>側抑制で抑え合う"])
#     out --> count["スパイク数"]
#     spikes -.->|"トレース"| rule{{"学習による変化<br>w と θ の更新"}}
#     out -.->|"発火"| rule
#     rule ==>|"更新"| out
# ```
#
# 丸い箱は膜電位を計算するニューロン、四角い箱は入力と出力、六角形の箱は学習による変化の計算です。
# 実線の矢印は信号の流れ、点線の矢印は学習に使う情報、太い矢印は重みとしきい値の更新を表します。
# 入力のスパイク列は乱数で作り、ニューロンとしては計算しません。
# 側抑制は、本来は抑制性ニューロンを介します。ここでは、出力ニューロンどうしが直接抑えるように簡単にしています。
#
# 画像は、scikit-learnに付属する8×8画素の手書き数字1797枚です。1297枚を学習に、残りの500枚をテストに使います。
#
# 1枚の画像を50 ms見せ、次の画像に移るときに膜電位とトレースを元に戻します。学習では、1297枚を2回ずつ、順番を変えて見せます。
# 入力の発火率は、最も明るい画素で400 Hzです。実際のニューロン1個としては高いので、1本の入力を、同じ画素を見る数個のニューロンのまとまりとみなします。
#
# 単位は、時間が ms、電位と重みが mV です。グラフ内の文字は英語にしています。

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from neurons.lif import LIFParams
from neurons.plotting import apply_style

apply_style()

LIF = LIFParams()
DT = 1.0  # [ms]
N_STEPS = 50  # 1枚の画像を見せるステップ数
MAX_RATE = 0.4  # 最も明るい画素の発火率 [1/ms]
TAU_S = 20.0  # トレースの時定数 [ms]
W_TOTAL = 15.0  # ニューロンごとの重みの合計 [mV]
V_INHIBITED = LIF.e_l - 30.0  # 側抑制を受けた直後の膜電位 [mV]
ETA = 0.01  # 学習率 [mV]
THETA_PLUS = 0.1  # 1回の発火でしきい値を上げる量 [mV]

images, labels = load_digits(return_X_y=True)
x_train, x_test, y_train, y_test = train_test_split(
    images / 16, labels, test_size=500, stratify=labels, random_state=0
)


def encode(x, rng):
    """画素の明るさ x に比例した確率で、スパイクを作る。形は（時刻、画像、画素）。"""
    return rng.random((N_STEPS, *x.shape)) < MAX_RATE * DT * x


def step(v, refractory, arrived, w, theta, inhibition=True):
    """膜電位 v と不応期の残り refractory を1ステップ進め、発火したかどうかを返す。"""
    v[:] = LIF.e_l + (v - LIF.e_l) * np.exp(-DT / LIF.tau) + arrived @ w
    v[refractory > 0] = LIF.v_reset
    refractory -= DT
    fired = v >= LIF.v_th + theta
    if inhibition:
        v[fired.any(axis=-1)] = V_INHIBITED
    v[fired] = LIF.v_reset
    refractory[fired] = LIF.t_ref
    return fired


def respond(x, w, theta, rng, inhibition=True):
    """重みを変えずに画像を見せ、スパイクを返す。形は（時刻、画像、ニューロン）。"""
    v = np.full((len(x), len(theta)), LIF.e_l)
    refractory = np.zeros_like(v)
    return np.array(
        [
            step(v, refractory, arrived, w, theta, inhibition)
            for arrived in encode(x, rng).astype(float)
        ]
    )


def initial_weights(n_neurons, rng):
    """合計が W_TOTAL になる、乱数の重みを作る。形は（画素、ニューロン）。"""
    w = rng.uniform(0.3, 1.0, (x_train.shape[1], n_neurons))
    return w * W_TOTAL / w.sum(axis=0)


def learn(w, rng, inhibition=True, theta_plus=THETA_PLUS, n_epochs=2):
    """画像を1枚ずつ見せて学習し、重みと、しきい値を上げた量を返す。"""
    w, theta = w.copy(), np.zeros(w.shape[1])
    trace_decay = np.exp(-DT / TAU_S)
    order = np.concatenate([rng.permutation(len(x_train)) for _ in range(n_epochs)])
    for x in x_train[order]:
        v, refractory = np.full(len(theta), LIF.e_l), np.zeros(len(theta))
        trace = np.zeros(len(x))
        for arrived in encode(x, rng).astype(float):
            trace = trace * trace_decay + arrived
            fired = step(v, refractory, arrived, w, theta, inhibition)
            if fired.any():
                grown = w[:, fired] + ETA * trace[:, None]
                w[:, fired] = grown * W_TOTAL / grown.sum(axis=0)
                theta[fired] += theta_plus
    return w, theta


rng = np.random.default_rng(0)
w_before = initial_weights(100, rng)
w_after, theta = learn(w_before, rng)
np.testing.assert_allclose(w_after.sum(axis=0), W_TOTAL)


def tile(w, n_columns=10):
    """各ニューロンの重みを8×8に並べ、余白をはさんで1枚の画像にまとめる。"""
    n_rows = -(-w.shape[1] // n_columns)
    canvas = np.full((n_rows * 9 - 1, n_columns * 9 - 1), np.nan)
    for i, field in enumerate(w.T):
        row, column = divmod(i, n_columns)
        canvas[row * 9 : row * 9 + 8, column * 9 : column * 9 + 8] = field.reshape(8, 8)
    return canvas


def show_fields(ax, w, title):
    """受容野を並べて表示する。"""
    image = ax.imshow(tile(w), cmap="Blues", vmin=0, vmax=0.8)
    ax.set_title(title)
    ax.axis("off")
    return image


fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), layout="constrained")
show_fields(axes[0], w_before, "Before learning")
image = show_fields(axes[1], w_after, "After learning")
fig.colorbar(image, ax=axes, label="Weight (mV)", shrink=0.8)
plt.show()

# 重みが、発火したときに見ていた画像の平均に近づくことを確かめる
counts_train = respond(x_train, w_after, theta, rng).sum(axis=0)
seen = x_train.T @ counts_train / counts_train.sum(axis=0)
match = [np.corrcoef(w_after[:, i], seen[:, i])[0, 1] for i in range(100)]
print(f"重みと、見ていた画像の平均との相関係数: 中央値 {np.median(match):.2f}")
assert np.median(match) > 0.9

# %% [markdown]
# 1つのマスが、1個の出力ニューロンの受容野です。色が濃いほど、重みが大きいことを表します。
#
# 学習の前は、重みが不規則に並んでいます。学習の後は、0、3、6などの数字の形が現れます。
# 同じ数字でも、ニューロンによって、傾きや線の位置が違います。
#
# 3.3節の予想を確かめるために、学習した後の重みを固定し、学習用の画像をもう一度見せました。
# 重みと、そのニューロンが発火したときに見ていた画像の平均との相関係数（correlation coefficient）は、中央値で0.99です。予想のとおり、よく似ています。

# %% [markdown]
# ## 5. パラメータを変える実験
#
# ### 5.1 学んだ特徴で、数字を見分けられる
#
# 受容野が数字の形に見えるだけでは、役に立つ特徴かどうかは分かりません。そこで、出力ニューロンの発火から数字を当てます。
#
# 1. 学習が終わったら、重みとしきい値を固定する。
# 2. 学習用の画像を見せ、ニューロンごとに、平均のスパイク数が最も多い数字を調べる。これを、そのニューロンの担当とする。
# 3. テスト用の画像を見せ、担当の数字ごとにスパイク数を平均し、最も多い数字を答えとする。1回も発火しなければ、不正解とする。
#
# ラベルを使うのは2だけです。重みは変えないので、ラベルは学習に影響しません。
# 比較のために、学習の前の重みでも同じことをします。


# %%
def assign_digits(counts, y):
    """ニューロンごとに、平均のスパイク数と、それが最も多い数字（発火がなければ -1）を返す。"""
    mean_counts = np.array([counts[y == digit].mean(axis=0) for digit in range(10)])
    return mean_counts, np.where(
        mean_counts.any(axis=0), mean_counts.argmax(axis=0), -1
    )


def predict(counts, assigned):
    """担当の数字ごとにスパイク数を平均し、最も多い数字を返す。発火がなければ -1。"""
    votes = np.zeros((len(counts), 10))
    for digit in np.unique(assigned[assigned >= 0]):
        votes[:, digit] = counts[:, assigned == digit].mean(axis=1)
    return np.where(votes.any(axis=1), votes.argmax(axis=1), -1)


def evaluate(w, theta, rng, inhibition=True):
    """担当を決めてから、テスト用の画像での正答率とスパイク数を求める。"""
    train = respond(x_train, w, theta, rng, inhibition).sum(axis=0)
    test = respond(x_test, w, theta, rng, inhibition).sum(axis=0)
    mean_counts, assigned = assign_digits(train, y_train)
    return {
        "accuracy": (predict(test, assigned) == y_test).mean(),
        "spikes": test.sum(axis=1).mean(),
        "active": (train.sum(axis=0) > 0).sum(),
        "silent": (test.sum(axis=1) == 0).mean(),
        "mean_counts": mean_counts,
        "assigned": assigned,
    }


before = evaluate(w_before, np.zeros(100), rng)
after = evaluate(w_after, theta, rng)

fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
for ax, result, title in [
    (axes[0], before, "Before learning"),
    (axes[1], after, "After learning"),
]:
    order = np.argsort(result["assigned"], kind="stable")
    share = result["mean_counts"][:, order]
    share = share / np.maximum(share.sum(axis=0), 1e-12)
    image = ax.imshow(share, aspect="auto", cmap="Blues", vmin=0, vmax=1)
    ax.set_yticks(range(10))
    ax.set_xlabel("Neuron (sorted by assigned digit)")
    ax.set_ylabel("Digit shown")
    ax.set_title(title)
fig.colorbar(image, ax=axes, label="Share of spikes")
plt.show()

pixels = LogisticRegression(max_iter=2000).fit(x_train, y_train).score(x_test, y_test)
for name, result in [("学習の前", before), ("学習の後", after)]:
    print(
        f"{name}: 正答率 {result['accuracy']:.1%}、"
        f"画像1枚あたりのスパイク数 {result['spikes']:.1f}"
    )
print(f"参考: 画素から直接、ラベルを使って学習した場合の正答率 {pixels:.1%}")
assert after["accuracy"] > 0.8 > before["accuracy"] + 0.2
assert pixels > after["accuracy"]

# %% [markdown]
# 図の縦軸は見せた数字、横軸は出力ニューロンで、担当の数字の順に並べています。
# 色は、そのニューロンのスパイクのうち、各数字に対するものの割合です。割合は、数字ごとの平均スパイク数から求めています。
#
# 学習の前は、どのニューロンも多くの数字に反応します。学習の後は、多くのニューロンが、担当の数字に偏って反応します。
# その結果、正答率も大きく上がります。
#
# 参考の値は、ロジスティック回帰（logistic regression）で、ラベルを使って画素から直接学習した結果です。この回の方法より高くなります。
# STDPは、よく現れる画像の形を学びますが、数字を見分けやすい特徴を選んでいるわけではありません。
# これが、差が出る主な理由と考えられます。入力をスパイクに変えるときの乱数も、正答率を少し下げます。

# %% [markdown]
# ### 5.2 分担には、側抑制としきい値の調整の両方が必要
#
# 側抑制と、しきい値の調整を、片方ずつ外して学習させます。最初の重みは、4節と同じです。

# %%
settings = {
    "Full model": {},
    "No lateral inhibition": {"inhibition": False},
    "No adaptive threshold": {"theta_plus": 0.0},
}


def similarity(w):
    """2個のニューロンの重みの向きがなす角の余弦を、すべての組で平均する。"""
    unit = w / np.linalg.norm(w, axis=0)
    return (unit.T @ unit)[np.triu_indices(w.shape[1], k=1)].mean()


fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), layout="constrained")
ablation = {}
for ax, (name, options) in zip(axes, settings.items(), strict=True):
    if options:
        w, th = learn(w_before, rng, **options)
        result = evaluate(w, th, rng, options.get("inhibition", True))
    else:
        w, result = w_after, after
    ablation[name] = {**result, "similarity": similarity(w)}
    image = show_fields(ax, w, name)
    print(
        f"{name}: 正答率 {result['accuracy']:.1%}、"
        f"発火したニューロン {result['active']} 個、"
        f"発火がなかった画像 {result['silent']:.0%}、受容野の類似度 {similarity(w):.2f}"
    )
fig.colorbar(image, ax=axes, label="Weight (mV)", shrink=0.7)
plt.show()

no_inhibition = ablation["No lateral inhibition"]
no_threshold = ablation["No adaptive threshold"]
assert no_inhibition["similarity"] > 0.98 > ablation["Full model"]["similarity"] + 0.1
assert no_threshold["active"] < 20 and ablation["Full model"]["active"] == 100
assert max(no_inhibition["accuracy"], no_threshold["accuracy"]) < 0.4

# 側抑制がない場合に、しきい値の上げ方を小さくして、発火が残るようにする
w, th = learn(w_before, rng, inhibition=False, theta_plus=THETA_PLUS / 50)
gentle = evaluate(w, th, rng, inhibition=False)
print(
    f"側抑制なしで、しきい値の上げ方を 1/50 にした場合: 正答率 {gentle['accuracy']:.1%}、"
    f"発火がなかった画像 {gentle['silent']:.0%}、受容野の類似度 {similarity(w):.2f}"
)
assert gentle["accuracy"] < 0.4 and gentle["silent"] < 0.5

# %% [markdown]
# 「発火したニューロン」は、学習用の画像を見せたときに、1回でも発火したニューロンの数です。
# 「受容野の類似度」は、2個のニューロンの重みの向きがなす角の余弦（cosine）を、すべての組で平均した値です。1なら、すべて同じ形です。
#
# - **側抑制を外した場合（中央）**: すべてのニューロンが、ほぼ同じ形を学びます。同じ画像で一斉に発火し、同じように重みを変えるためです。
#   しきい値も一斉に上がり、ほとんどの画像でどのニューロンも発火しなくなります。
#   しきい値の上げ方を小さくして発火が残るようにしても、正答率は低いままです。受容野がすべて同じ形なので、数字を区別できないためです。
# - **しきい値の調整を外した場合（右）**: 少数のニューロンだけが、多くの数字に共通する、中央の縦線に近い形を学びます。残りの重みは、ほぼ最初のままです。
#   先に学んだニューロンは、どの画像にもほかより早く反応するようになり、側抑制でほかの発火を抑え続けるためです。
#   類似度が0.89と高いのは、学んだ形が同じだからではありません。最初の重みは、どの画素にもほぼ均等に散らばっているので、互いの向きが近くなります。
#
# STDPだけでは、多数のニューロンで特徴を分担できません。
# 側抑制が、同じ画像から学ぶニューロンを絞り、しきい値の調整が、発火の機会を多くのニューロンに分けます。

# %% [markdown]
# ## 6. 演習問題、まとめ、参考文献
#
# ### 演習問題
#
# 1. **必要なラベルの数**: 5.1節で担当を決めるときに使う画像を、1297枚から100枚に減らしてください。
#    正答率はどれくらい下がるでしょうか。画素から直接学習するロジスティック回帰も、同じ100枚で学習させて比べてください。
# 2. **学習率**: `ETA` を0.001と0.1に変え、受容野と正答率を比べてください。
#    1回の発火で重みが大きく変わると、受容野は何枚の画像の平均になるでしょうか。
#
# <details>
# <summary>ヒント</summary>
#
# 1. `respond(x_train, w_after, theta, rng).sum(axis=0)` で学習用の画像でのスパイク数を求めます。
#    その始めの100枚と `y_train[:100]` を `assign_digits` に渡してください。重みは学習し直しません。
# 2. `ETA` を書き換えてから `learn` を呼びます。最初の重みは `w_before` にそろえてください。
#    3.3節の式で、今の重みが1回の発火でどれだけの割合減るかを考えてください。
#
# </details>

# %% [markdown]
# ### まとめ
#
# **局所的な学習則だけで画像の特徴を獲得できるか。**
# 正解を与えなくても、数字の形を獲得できます。ただし、STDPと重みの正規化だけでは、すべてのニューロンが同じ形を学びます。
# 異なる形を分担して学ぶには、側抑制としきい値の調整も必要です。
#
# - 発火の直前に届いた入力の重みを増やし、合計を一定に保つと、重みは、発火したときに見ていた画像の平均に近づきます。
# - 側抑制がないと、すべてのニューロンが同じ形を学びます。
# - しきい値の調整がないと、少数のニューロンだけが学び、ほかは学びません。
# - ラベルは、学習した後に、各ニューロンがどの数字を担当するかを決めるときだけ使います。
#
# この学習は、よく現れる形を学びますが、正答率を上げることを目的にしていません。
# 正解を使って画素から直接学習した方法には、正答率で及びませんでした。
#
# 次の702では、正解との誤差を減らすようにSNNを学習させます。同じデータを使い、5.1節の正答率とスパイク数を比較の基準にします。
#
# ### 参考文献
#
# - Alpaydin and Kaynak, "Cascading classifiers", *Kybernetika*, 34(4), 1998（手書き数字のデータ）
# - Desai, Rutherford and Turrigiano, "Plasticity in the intrinsic excitability of cortical pyramidal neurons",
#   *Nature Neuroscience*, 2(6), 1999
# - Masquelier and Thorpe, "Unsupervised learning of visual features through spike timing dependent plasticity",
#   *PLoS Computational Biology*, 3(2), 2007
# - Diehl and Cook, "Unsupervised learning of digit recognition using spike-timing-dependent plasticity",
#   *Frontiers in Computational Neuroscience*, 9, 99, 2015
