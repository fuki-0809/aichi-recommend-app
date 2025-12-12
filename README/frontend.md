# Lo AI Frontend

Lo AI のフロントエンドは、HTML/CSS/JavaScript だけで動くシンプルな SPA (Single Page Application) です。フレームワークに頼らない構成なので、Web 開発を学び始めたばかりの方でも挙動を追いやすくなっています。

## このドキュメントで学べること

- 必要なツールと準備
- プロジェクトのファイル構成
- ローカルで表示するまでの手順
- 画面ごとの役割と API 連携
- テストや公開の基礎

## 必要なツール

| ツール | 役割 | 備考 |
|--------|------|------|
| 任意のブラウザ | アプリを確認する | Chrome や Edge を推奨 |
| 任意のエディタ | コード編集に使用 | VS Code など |
| Node.js (推奨) | 簡易サーバーや Playwright 実行に使用 | [nodejs.org](https://nodejs.org/) から LTS 版を入手 |

> Node.js を入れると `npx` や `serve` コマンドが使えるようになります。静的サイトとはいえ、ローカルサーバー経由でアクセスすると API 呼び出しが安定します。

## ファイル構成

```
frontend/
   index.html      ← 画面の土台となる HTML
   styles.css      ← デザイン全般
   app.js          ← 最小ルーターと画面切り替え
   components/     ← 画面ごとの描画処理
      home.js
      detail.js
      settings.js
   utils/          ← 共通処理
      api-client.js
      maps.js
      spinner.js
   tests/
      ui.spec.ts    ← Playwright による E2E テスト
```

各ファイルにはコメントが入っているので、順番に読んでいけば処理の流れが理解できます。

## ローカルで表示する手順

1. **リポジトリを用意する**
    ```bash
    git clone <リポジトリURL>
    cd Lo_AI/frontend
    ```
    - 既に取得済みならこの手順は飛ばしてください。

2. **簡易サーバーをインストールする (初回のみ)**
    ```bash
    npm install -g serve
    ```
    - `serve` は静的ファイルを配信するためのシンプルなコマンドです。

3. **ローカルサーバーを起動する**
    ```bash
    serve .
    ```
    - コマンドを実行するとアクセス用の URL (例: `http://localhost:3000`) が表示されます。
    - ブラウザで開くとホーム画面が表示されます。

4. **バックエンドの URL を調整する (必要に応じて)**
    - `frontend/utils/api-client.js` の `API_BASE_URL` をバックエンドのアドレスに合わせます。
    - 例: バックエンドを Docker で 8000 番ポートに立てた場合は `http://127.0.0.1:8000`。

## 画面の動きと使われる API

- **ホーム (`#/`)**
   - 推薦スポットをカード形式で表示します。
   - `GET /api/spots/recommendations?user_id=1` を呼び出し、結果を一覧表示します。
   - カード内の「詳細を見る」ボタンを押すと `#/detail?id=...` へ遷移します。

- **詳細 (`#/detail`)**
   - `GET /api/spots/{id}` を呼び出して詳細情報を表示します。
   - ボタンからお気に入り登録 (`POST /api/users/{id}/favorites/{spot_id}`) や訪問済み登録 (`POST /api/interactions`) を行えます。
   - 「地図で開く」リンクは `maps.js` が生成した Google Maps の検索 URL です。

- **設定 (`#/settings`)**
   - 今はプレースホルダー画面です。ユーザー情報の編集などを追加する場合はここに機能を足します。

> **ローディング表示:** API レスポンスを待っている間は `spinner.js` が読み込み中アニメーションを表示します。通信が失敗した場合は `alert` でエラーメッセージを表示します。

## コードを読むポイント

- `app.js` に簡易的なルーターがあり、ハッシュ (`#/path`) を使って画面を切り替えています。シンプルなので、SPA の仕組みを学ぶ教材としても最適です。
- `utils/api-client.js` では `fetch` をラップしており、リクエスト時のエラー処理を一箇所で管理しています。API の呼び出し方を統一できるメリットがあります。
- `components/` 内のファイルは「DOM を組み立てて返す」関数が中心です。JSX などを使わずに素の DOM 操作で書かれているため、原理の学習に向いています。

## テストについて

- `frontend/tests/ui.spec.ts` は Playwright を使った E2E (End-to-End) テストです。
- 実行方法:
   ```bash
   cd frontend
   npx playwright install
   npx playwright test tests/ui.spec.ts
   ```
- テストでは API をモックしているため、バックエンドを起動しなくても画面操作が確認できます。実際の API と組み合わせる場合は、Playwright で `page.route` を調整してください。

## 公開 (デプロイ) のヒント

- このフロントエンドはビルド不要なので、`frontend/` ディレクトリの中身をまるごと Web サーバーにアップロードすれば動きます。
- 例: Amazon S3 + CloudFront、Netlify、Vercel など静的ホスティングサービス
- ファイルを配置したら、ブラウザで `index.html` を開き、API 呼び出しが正しく行われるか確認します。

## よくある質問

- **白い画面のまま動かない**
   - ブラウザの開発者ツール (F12) を開き、Console にエラーが出ていないか確認してください。
   - API の URL が間違っている場合、CORS (クロスオリジン) エラーが出ることがあります。
- **API が 404 / 500 を返す**
   - バックエンドが起動しているか確認します。`/api/health` が動けば OK です。
   - リクエスト URL のスペルやパラメータを再確認してください。
- **Playwright のテストが失敗する**
   - 初回実行前に `npx playwright install` を忘れていないか確認します。
   - テスト内で使用している URL がローカル環境と一致しているか確認します。

## 次のステップ

- デザインを調整したい場合は `styles.css` を中心に編集します。
- 画面を追加する場合は `components/` に新しいファイルを作り、`app.js` のルーティングに追加します。
- バックエンドとの連携を深めたいときは `README/backend.md` も参考にしてください。
