# thereds-insta_auto

Instagram Stories（1日3回）と Threads（1日2回）を毎日自動投稿するシステム。

## アーキテクチャ

```
thereds-insta_auto/
├── main.py                      # エントリーポイント
├── config/
│   └── settings.py              # 環境変数・設定読み込み
├── src/
│   ├── instagram/
│   │   └── story_poster.py      # Instagram Stories 投稿ロジック
│   ├── threads/
│   │   └── post_handler.py      # Threads 投稿ロジック
│   ├── content/
│   │   └── content_manager.py   # コンテンツ循環管理
│   └── scheduler/
│       └── job_scheduler.py     # APScheduler ジョブ定義
├── content/
│   ├── stories/
│   │   └── manifest.json        # ストーリー画像リスト（公開URL）
│   └── threads/
│       └── posts.json           # Threads テキスト投稿リスト
└── logs/                        # 実行ログ出力先
```

## 投稿スケジュール（JST）

| 時刻  | 処理                  |
|-------|-----------------------|
| 09:00 | Instagram Story #1    |
| 10:00 | Threads 投稿 #1       |
| 14:00 | Instagram Story #2    |
| 19:00 | Threads 投稿 #2       |
| 20:00 | Instagram Story #3    |

## 前提条件・必要なもの

### Meta Developer アカウント設定
1. [Meta for Developers](https://developers.facebook.com/) でアプリを作成
2. Instagram Graph API の権限を取得:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`
3. Instagram Business アカウント（または Creator アカウント）が必要
4. **長期トークン（Long-lived Access Token）** を発行（有効期限60日）
5. Threads API の権限:
   - `threads_basic`
   - `threads_content_publish`

### 画像ホスティング（Instagram Stories 用）
Instagram API は **公開アクセス可能な画像URL** が必要。
以下のいずれかを使用：
- Cloudinary（無料枠あり、推奨）
- AWS S3 / Google Cloud Storage
- GitHub Raw（パブリックリポジトリ限定）

## セットアップ手順

```bash
# 1. 依存パッケージのインストール
pip install -r requirements.txt

# 2. 環境変数の設定
cp .env.example .env
# .env を編集してトークン等を入力

# 3. コンテンツファイルの準備
# content/stories/manifest.json に画像URLを登録
# content/threads/posts.json に投稿テキストを登録

# 4. 動作確認（即時テスト実行）
python main.py --test

# 5. スケジューラー起動（常駐）
python main.py
```

## 環境変数（.env）

```
# Instagram
INSTAGRAM_USER_ID=        # Instagram Business アカウントの User ID
INSTAGRAM_ACCESS_TOKEN=   # Long-lived Access Token

# Threads
THREADS_USER_ID=          # Threads の User ID（通常は Instagram User ID と同じ）
THREADS_ACCESS_TOKEN=     # Threads 用 Access Token

# タイムゾーン
TZ=Asia/Tokyo
```

## コンテンツ管理

### Stories（content/stories/manifest.json）
```json
[
  {
    "image_url": "https://example.com/story1.jpg",
    "label": "morning"
  }
]
```
- リスト順にローテーション（末尾まで来たら先頭に戻る）
- `index_tracker.json` で現在位置を管理

### Threads 投稿（content/threads/posts.json）
```json
[
  {
    "text": "投稿テキスト #hashtag",
    "image_url": null
  }
]
```
- 同様にローテーション

## ログ確認

```bash
tail -f logs/app.log
```

## 本番運用

### systemd（Linux サーバー）
```bash
sudo cp deploy/thereds-auto.service /etc/systemd/system/
sudo systemctl enable thereds-auto
sudo systemctl start thereds-auto
```

### GitHub Actions（クラウド）
`.github/workflows/post_schedule.yml` で設定済み。
Secrets に環境変数を登録すること。

## トークン更新

Instagram の Long-lived Token は **60日で失効**。
30日ごとにリフレッシュするジョブが自動実行される。

```bash
python main.py --refresh-token
```

## 注意事項

- Instagram API のレート制限: 1時間あたり 200 リクエスト
- Threads API のレート制限: 1日あたり 250 投稿（通常利用では問題なし）
- Stories の画像は JPEG/PNG、縦横比 9:16 推奨（1080×1920px）
- Threads テキストは 500文字以内
