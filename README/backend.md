# Lo AI Backend

Lo AI のバックエンドは **FastAPI** と **PostgreSQL** を使った Web API です。この文書では、IT 初学者の方でも迷わずに開発環境を用意し、API を動かせるよう、順を追って説明します。

## このドキュメントでわかること

- バックエンドを動かすのに必要なツールと理由
- 実際のセットアップから起動までの手順
- 代表的な API の呼び出し方
- 困ったときの確認ポイント

## 必要なツールと前提

| ツール | 役割 | 入手方法の例 |
|--------|------|---------------|
| Python 3.12 | FastAPI を動かすプログラミング言語 | [python.org](https://www.python.org/downloads/) |
| pip | Python のパッケージ管理ツール (Python を入れると付属) | Python インストール時に自動でインストール |
| Git (任意) | プロジェクトの取得に使用 | [git-scm.com](https://git-scm.com/downloads) |
| PostgreSQL | データを保存するデータベース | [postgresql.org](https://www.postgresql.org/download/) |
| Docker / Docker Compose (任意) | 仮想環境で素早くセットアップするため | [docs.docker.com/get-docker/](https://docs.docker.com/get-docker/) |

> **メモ:** Docker を使うと「Python や PostgreSQL のセットアップに慣れていない」場合でも、コマンド 1 つで環境を立ち上げられます。まずは素の Python で動かしてみて、慣れたら Docker を試すのがおすすめです。

## プロジェクトの場所

```
Lo_AI/
   backend/   ← このドキュメントが対象
   frontend/
   ML/
   docker-compose.yml
```

バックエンド関連のファイルは `backend/` 配下にまとまっています。

## セットアップ手順 (Python で直接動かす場合)

ターミナルを開き、以下の操作を順番に行います。

1. **仮想環境を作る (任意ですが推奨)**
    ```bash
    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    ```
    - `.venv` フォルダに Python の専用環境を作ります。
    - `source ...` のコマンドを実行すると、以降はこの仮想環境内でパッケージが管理されます。

2. **必要なライブラリを入れる**
    ```bash
    pip install -r requirements.txt
    ```
    - FastAPI や SQLAlchemy など、このプロジェクトで使う Python ライブラリがまとめて入ります。

3. **データベースの接続先を設定する**
    ```bash
    export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/postgres"
    ```
    - `postgres:postgres` はユーザー名とパスワードの例です。自分の環境に合わせて変更してください。
    - Windows PowerShell の場合は `setx DATABASE_URL "..."` の形式で設定します。

4. **データベースを準備する (初回のみ)**
    ```bash
    psql -h localhost -U postgres -d postgres -f schema.sql
    ```
    - `schema.sql` に定義されたテーブルが作成されます。
    - `psql` は PostgreSQL に付属するコマンドラインツールです。

## アプリの起動方法

### 1. 開発用サーバーを直接起動する

```bash
cd backend
uvicorn main:app --reload
```

- `uvicorn` は FastAPI を動かすサーバーです。
- `--reload` オプションを付けると、コードを変更したときに自動で再起動します。
- ブラウザで `http://127.0.0.1:8000/docs` を開くと、API の動作確認ができる Swagger UI が表示されます。

### 2. Docker Compose を使って起動する

```bash
docker compose up --build
```

- ルートディレクトリ (`Lo_AI/`) でコマンドを実行します。
- `--build` は初回や依存関係を更新したときに付けます。2 回目以降は `docker compose up` だけで OK です。
- 起動後は `http://127.0.0.1:8000/api/health` でヘルスチェックが見られます。
- 停止するときは `Ctrl + C`、または別ターミナルで `docker compose down` を実行します。

## 代表的な API を試す

ターミナルから `curl` コマンドでリクエストを送る例を紹介します。

### ヘルスチェック

```bash
curl http://127.0.0.1:8000/api/health
```

応答例:

```json
{"status":"ok"}
```

### スポットの一覧を取得

```bash
curl "http://127.0.0.1:8000/api/spots?limit=5"
```

応答例 (一部):

```json
{
   "items": [
      {
         "id": 1,
         "name": "テストスポット",
         "description": "おすすめの観光地です",
         "prefecture": "Tokyo"
      }
   ]
}
```

### お気に入り登録

```bash
curl -X POST \
   http://127.0.0.1:8000/api/users/1/favorites/10 \
   -H "Content-Type: application/json"
```

正常に登録できると 204 (No Content) が返ります。エラーが出た場合は ID やリクエスト URL が正しいか確認してください。

## 主なディレクトリと役割

- `routers/`: `/api/users` や `/api/spots` など、URL ごとの処理が書かれています。
- `models/`: データベースのテーブルと Python のクラスを結び付けています。
- `schemas/`: API の入力・出力で使うデータ形式 (Pydantic モデル)。
- `services/`: ビジネスロジック。例としてユーザーの嗜好ベクトル更新などがあります。
- `tests/`: pytest で動かす API のテストコード。

## テストの実行

1. Python の仮想環境を有効化した状態で、以下を実行します。
    ```bash
    pytest backend/tests
    ```
2. すべてのテストが成功すると `=== 1 passed ===` のような結果が表示されます。
3. エラーが出た場合は、表示されたファイル名と行番号を手掛かりに修正しましょう。

> **補足:** フロントエンドの Playwright テスト (`frontend/tests/ui.spec.ts`) は、バックエンドの API をモックして動作確認します。必要に応じてそちらも実行してください。

## よくあるトラブルと対処

- **`DATABASE_URL` が間違っていると言われる**
   - URL のスペルミスやパスワード違いがないか見直します。
   - PostgreSQL が起動しているか (`pg_ctl status` など) を確認してください。
- **ポートが既に使われていると言われる**
   - `uvicorn` が 8000 番ポートを使います。別のアプリが使っている場合は停止するか、`uvicorn main:app --host 0.0.0.0 --port 8001` のようにポートを変更します。
- **Docker で起動したがすぐに止まってしまう**
   - `docker compose logs backend` のログを確認し、エラーメッセージを読み取ります。
   - `.env` ファイルを使っている場合は設定が正しいか確認します。

## 次に読むと良いもの

- フロントエンドについては `README/frontend.md`
- 機械学習パイプラインについては `README/ML.md`

それぞれの README も初学者向けに詳しく説明しています。合わせて参照してください。
