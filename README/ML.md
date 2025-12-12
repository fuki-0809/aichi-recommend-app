# Lo AI 機械学習パイプライン

このドキュメントでは、`ML/` フォルダにある機械学習用スクリプトの使い方を IT 初学者の方にもわかりやすく解説します。ユーザーの行動ログから特徴量を作り、推薦モデルを学習・評価し、バックエンドに渡すためのベクトルを生成する流れをカバーしています。

## 事前に知っておくと良いこと

- **Python の基礎**: `pip` でライブラリを入れたり、`python script.py` でスクリプトを実行できれば十分です。
- **CSV の扱い**: Excel やスプレッドシートで開けるテキスト形式。データの中身が確認できるとトラブルシュートが楽になります。
- **仮想環境 (venv)**: ライブラリのバージョン違いが原因のエラーを避けるため、プロジェクト専用の環境を使いましょう。

## 必要なツール・ライブラリ

| ツール | 役割 | 備考 |
|--------|------|------|
| Python 3.10 以上 | 機械学習スクリプトを実行 | 3.12 でも動作確認済み |
| pip | ライブラリ管理 | Python に付属 |
| pandas / numpy | データの読み書き、配列計算 | `requirements.txt` に含まれています |
| scikit-learn | 基本的な機械学習モデル | ランダムフォレストでランキングを近似 |
| xgboost (任意) | 本格的なランキングモデル | インストールに時間がかかる場合あり |

## ファイル構成と役割

```
ML/
   generate_features.py  ← 生データから特徴量を作る
   train_model.py        ← 特徴量を使ってモデルを学習
   evaluate.py           ← モデルの性能を確認
   user_vectors.py       ← バックエンド用のベクトルを生成
```

- `data/` フォルダ: 入力となる CSV (ユーザー一覧やスポット情報など) を置く想定です。
- `artifacts/` フォルダ: 学習済みモデル (`model.pkl`) やメタ情報 (`metadata.json`) を保存します。

## セットアップ手順

1. **仮想環境を作って有効化する**
    ```bash
    cd Lo_AI
    python -m venv .venv
    source .venv/bin/activate
    ```
    - `source` の代わりに Windows PowerShell では `.venv\Scripts\Activate.ps1` を実行します。

2. **必要なライブラリをインストールする**
    ```bash
    pip install -r requirements.txt
    ```
    - ML 以外のバックエンドで使うライブラリもまとめて入るので、時間がかかる場合があります。

3. **データを用意する**
    - PostgreSQL などから CSV をエクスポートし、`data/users.csv` などのファイル名で保存してください。
    - サンプルフォーマット:
       - `users.csv`: `user_id,name,age,...`
       - `spots.csv`: `spot_id,name,prefecture,category,...`
       - `interactions.csv`: `user_id,spot_id,interaction_type,timestamp`

## 一連のワークフロー

以下の順番でスクリプトを実行すると、特徴量生成 → 学習 → 評価 → ベクトル出力まで行えます。コマンドはプロジェクトのルート (`Lo_AI/`) または `ML/` で実行します。

### 1. 特徴量を作る

```bash
python ML/generate_features.py \
   --users data/users.csv \
   --spots data/spots.csv \
   --interactions data/interactions.csv \
   --output data/features.csv
```

- それぞれの `--` で始まる引数は「どのファイルを使うか」を指定しています。
- 実行後、`data/features.csv` にモデル学習用のデータが出力されます。
- ファイルが見つからないときは、パスにタイプミスがないか確認してください。

### 2. モデルを学習する

```bash
python ML/train_model.py \
   --features data/features.csv \
   --model artifacts/model.pkl \
   --metadata artifacts/metadata.json
```

- `--features` で学習に使う CSV を指定します。
- `--model` と `--metadata` で保存先を指定し、学習後のモデルと付随情報をファイルとして出力します。
- オプション `--ranker xgboost` を指定すると、XGBoost を使ったランキング学習に切り替わります。

### 3. モデルを評価する

```bash
python ML/evaluate.py \
   --features data/features.csv \
   --model artifacts/model.pkl
```

- 評価結果はターミナルに表示されます。MAP@K (平均適合率) などの値を確認できます。
- 値が 0 に近い場合は、データに偏りがある、もしくは特徴量に問題がある可能性があります。

### 4. ユーザーベクトルを更新する

```bash
python ML/user_vectors.py \
   --favorites data/favorites.csv \
   --spot-vectors data/spot_vectors.csv \
   --output artifacts/user_vectors.csv
```

- お気に入りデータとスポットのベクトルを組み合わせ、ユーザーごとの嗜好ベクトルを出力します。
- 生成された CSV をバックエンドが読み込める場所に配置してください。

## よくあるエラーと対処

- **ModuleNotFoundError が出る**
   - 仮想環境が有効化されていない、または `pip install -r requirements.txt` を忘れている可能性があります。

- **CSV の列が見つからないと言われる**
   - 入力データのヘッダー行 (1 行目) を確認し、スクリプトが想定している列名と一致しているか確かめてください。

- **xgboost のインストールに失敗する**
   - 一旦 `pip install xgboost==1.7.6` のようにバージョンを指定すると解決する場合があります。
   - どうしても入らない場合は、`--ranker xgboost` のオプションを使わずに scikit-learn のランダムフォレストで進めてください。

## 次のステップ

- 学習済みモデルをバックエンドで利用するには、`artifacts/model.pkl` と `artifacts/metadata.json` をバックエンドの任意の場所にコピーし、`backend/services/user_vectors.py` で読み込む処理を実装します。
- データが増えてきたら、バージョン管理ツール (例: DVC) やパイプライン管理ツール (例: Airflow) の導入も検討しましょう。
- 評価指標を増やしたい場合は、`evaluate.py` に NDCG や Precision@K を追加することで分析の幅が広がります。

不明点があれば、開発チーム内で共有したり、公式ドキュメントを参照しながら少しずつ改善していきましょう。
