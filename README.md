# work-neurons

計算論的神経科学（computational neuroscience）を、Pythonでモデルを実装しながら学ぶリポジトリです。

## 目次

- [概要](#概要)
- [内容](#内容)
- [進める順番](#進める順番)
- [ディレクトリ構成](#ディレクトリ構成)
- [環境構築](#環境構築)
- [ノートブックの使い方](#ノートブックの使い方)
- [参考書](#参考書)

## 概要

目的は、脳の仕組みを数式とシミュレーションで理解することです。
単一ニューロンから始め、シナプス（synapse）、ネットワーク、学習、認知機能へと進みます。
最後にSNN（Spiking Neural Network、スパイキングニューラルネットワーク）を実装し、脳の学習と比べます。

微積分と線形代数の基礎、Pythonの経験を前提とします。

## 内容

### 第1部: 単一ニューロン

ニューロンのモデルは、膜電位（membrane potential）の変化を数式で表したものです。
膜電位が急に上がってすぐに戻る変化をスパイク（spike）、スパイクが生じることを発火（firing）と呼びます。

代表的なモデルを、発表された年の順に並べます。第1部で扱うのは、回の番号があるモデルです。

| 年 | モデル | 変数の数 | スパイクの作り方 | 向いている用途 | 回 |
| --- | --- | --- | --- | --- | --- |
| 1907 | LIF（Leaky Integrate-and-Fire、漏れ積分発火） | 1 | 膜電位がしきい値（threshold）に達したら、リセットする | 大規模なネットワーク、数式による解析 | 01 |
| 1952 | Hodgkin-Huxley | 4 | イオンチャネル（ion channel）の開閉から生じる | 発火の仕組みや、チャネルを止めた影響を調べる | 02 |
| 1961、1962 | FitzHugh-Nagumo | 2 | 膜電位と、それを遅れて引き戻す変数の動きから生じる | 発火の有無が決まる理由を、図で理解する | 03 |
| 1964 | マルチコンパートメントモデル（multi-compartment model） | 区画の数による | 区画ごとに、Hodgkin-Huxleyモデルなどの式を使う | 樹状突起（dendrite）など、細胞の形の影響を調べる | — |
| 1981 | Morris-Lecar | 2 | カルシウムとカリウムのチャネルの開閉から生じる | チャネルの働きと、図による理解を結びつける | — |
| 1984 | Hindmarsh-Rose | 3 | 2変数の動きから生じ、遅い3つ目の変数が発火と休みを切り替える | バースト発火（bursting）の仕組みを調べる | — |
| 2003 | Izhikevich | 2 | 立ち上がりは式から生じ、頂点に達したらリセットする | 多様な発火パターンを、少ない計算量で再現する | 04 |
| 2005 | AdEx（Adaptive Exponential Integrate-and-Fire、適応指数積分発火） | 2 | 立ち上がりを指数関数で表し、頂点に達したらリセットする | 実際のニューロンの記録に合わせ、発火の時刻を予測する | — |

※ LIFの1907年は、原型となったLapicqueの論文の年です。今の形に整理されたのは、その後です。

すべての目的に合うモデルはありません。
仕組みを詳しく表すほど、計算量が増え、動きを見通しにくくなります。そのため、調べたいことに合わせてモデルを選びます。

各回の問いは次のとおりです。

| # | テーマ | 問い |
| --- | --- | --- |
| 01 | 膜電位とLIFモデル | ニューロンはなぜ入力を「積分」すると言えるのか |
| 02 | Hodgkin-Huxleyモデル | スパイクはどう生まれるのか |
| 03 | FitzHugh-Nagumoモデル | 発火の有無は何で決まるのか |
| 04 | Izhikevichモデル | 多様な発火パターンを少ない変数で再現できるか |

### 第2部: ノイズとシナプス

ここでのノイズ（noise）は、発火の時刻や膜電位に見られる、不規則な変動を指します。
測定の誤差だけでなく、多数の入力が重なって生じる変動も含みます。

| # | テーマ | 問い |
| --- | --- | --- |
| 05 | スパイク統計（spike statistics） | 発火はどれくらいランダムか |
| 06 | シナプス入力（synaptic input） | 興奮（excitation）と抑制（inhibition）の釣り合いで発火はどう変わるか |

### 第3部: ネットワーク

| # | テーマ | 問い |
| --- | --- | --- |
| 07 | 興奮・抑制ネットワーク（excitatory-inhibitory network） | 不規則な発火は回路から自然に生じるか |
| 08 | 発火率モデル（firing rate model） | 集団の活動を簡単な式で表せるか |

### 第4部: 学習と記憶

| # | テーマ | 問い |
| --- | --- | --- |
| 09 | Hebb則（Hebbian rule）とSTDP（Spike-Timing-Dependent Plasticity、スパイクタイミング依存可塑性） | スパイクのタイミングだけで何を学習できるか |
| 10 | Hopfieldネットワーク | 記憶を回路の安定状態として表せるか |

### 第5部: 情報表現

| # | テーマ | 問い |
| --- | --- | --- |
| 11 | エンコーディング（encoding）とデコーディング（decoding） | 発火は刺激（stimulus）の情報をどう運ぶのか |

### 第6部: 認知機能

| # | テーマ | 問い |
| --- | --- | --- |
| 12 | ワーキングメモリ（working memory）と意思決定（decision making） | 回路はどう情報を保持し、選択するのか |
| 13 | 報酬（reward）とドーパミン（dopamine） | 脳は報酬からどう学ぶのか |

### 第7部: SNN

| # | テーマ | 問い |
| --- | --- | --- |
| 14 | STDPによる教師なし学習（unsupervised learning） | 局所的な学習則（local learning rule）だけで画像の特徴を獲得できるか |
| 15 | サロゲート勾配法（surrogate gradient method） | 微分できないスパイクをどう学習させるのか |
| 16 | 生物学的に妥当な学習（biologically plausible learning） | 脳は誤差逆伝播（backpropagation）に近いことをできるのか |

## 進める順番

1. 基礎: 01 → 02 → 05 → 06 → 07
2. 残り（番号順）: 03 → 04 → 08 → 09 → 10 → 11 → 12 → 13 → 14 → 15 → 16

## ディレクトリ構成

```text
work-neurons/
├── notebooks/       # 説明、実験、可視化
│   └── 01_lif_neuron/   # 回ごとのディレクトリ（.ipynb と .py）
├── src/neurons/     # 複数のノートブックで使うモデルと関数
├── tests/           # src/neurons のテスト
├── pyproject.toml   # 依存関係とツールの設定
└── uv.lock          # 依存関係の固定
```

コードはまずノートブックに書き、2回目に使うときに`src/neurons/`へ移します。

## 環境構築

Pythonと依存関係の管理には[uv](https://docs.astral.sh/uv/)を使います。
先にuvをインストールしてください。

WSLでリポジトリを`/mnt/c`以下に置く場合は、仮想環境をLinux側に作ります。
`/mnt/c`上に作ると、インストールと実行がとても遅くなるためです。
次の設定を`~/.bashrc`などに追加し、シェルを開き直してください。

```bash
alias uvn='UV_PROJECT_ENVIRONMENT=$HOME/.venvs/work-neurons uv'
```

以降は、このREADMEの`uv`を`uvn`に読み替えます。
環境変数を`export`しないのは、ほかのuvプロジェクトと仮想環境が混ざるのを防ぐためです。

続いて、次のコマンドで依存関係を入れ、テストを実行します。

```bash
uv sync
uv run pytest
```

## ノートブックの使い方

JupyterLabは次のコマンドで起動します。

```bash
uv run jupyter lab
```

`notebooks/`のノートブックは、[Jupytext](https://jupytext.readthedocs.io/)で`.ipynb`と`.py`の2形式を同期します。
JupyterLabで保存すると、両方が更新されます。

- `.ipynb`: 実行結果のグラフを含みます。GitHubでの閲覧に使います。
- `.py`: コードと説明文だけを含みます。差分の確認に使います。

`.ipynb`は画像も含むJSONなので、Gitの差分が読みにくくなります。
そのため、差分を確認するための`.py`を並べて管理します。

- 普段は`.ipynb`を編集します。
- 同期する前に、両方を編集しないでください。片方の変更が失われることがあります。
- `.py`でコードを変えたら、同期した後に`.ipynb`を再実行します。同期だけではグラフは更新されません。

`.py`を直接編集したら、次のコマンドで`.ipynb`も更新します。

```bash
uv run jupytext --sync notebooks/*/*.ipynb
```

コードの検査と整形にはRuffを使います。
ノートブックは`.ipynb`だけを対象とし、整形した結果は最後の同期で`.py`に反映します。

```bash
uv run ruff check
uv run ruff format
uv run jupytext --sync notebooks/*/*.ipynb
```

## 参考書

- Gerstner et al., [Neuronal Dynamics](https://neuronaldynamics.epfl.ch/)（オンラインで無料公開）
- Dayan and Abbott, *Theoretical Neuroscience*
