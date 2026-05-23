#!/usr/bin/env python3
import argparse
import logging
import sys
from pathlib import Path
from config.settings import LOG_LEVEL

# ログ設定
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/app.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def run_test():
    """各投稿を1回ずつテスト実行する。"""
    from src.content.content_manager import get_next_story, get_next_threads_post
    from src.instagram.story_poster import post_story
    from src.threads.post_handler import post_threads

    logger.info("=== テスト実行モード ===")

    story = get_next_story()
    logger.info("[TEST] ストーリー投稿: %s", story)
    post_story(story["image_url"])

    post = get_next_threads_post()
    logger.info("[TEST] Threads投稿: %s", post)
    post_threads(post["text"], post.get("image_url"))

    logger.info("=== テスト完了 ===")


def refresh_token():
    """Instagram Long-lived Token をリフレッシュする。"""
    import requests
    from config.settings import INSTAGRAM_ACCESS_TOKEN, INSTAGRAM_API_BASE

    logger.info("トークンリフレッシュ開始")
    resp = requests.get(
        f"{INSTAGRAM_API_BASE}/refresh_access_token",
        params={
            "grant_type": "ig_refresh_token",
            "access_token": INSTAGRAM_ACCESS_TOKEN,
        },
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    logger.info(
        "トークンリフレッシュ完了。新しい有効期限: %d 秒後", data.get("expires_in", 0)
    )
    print(f"新しいアクセストークン: {data['access_token']}")
    print(".env の INSTAGRAM_ACCESS_TOKEN を更新してください。")


def main():
    parser = argparse.ArgumentParser(description="Instagram/Threads 自動投稿スケジューラー")
    parser.add_argument("--test", action="store_true", help="即時テスト投稿を実行して終了")
    parser.add_argument("--refresh-token", action="store_true", help="アクセストークンをリフレッシュ")
    args = parser.parse_args()

    if args.test:
        run_test()
        return

    if args.refresh_token:
        refresh_token()
        return

    from src.scheduler.job_scheduler import build_scheduler

    scheduler = build_scheduler()
    logger.info("スケジューラー起動中。Ctrl+C で停止します。")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("スケジューラーを停止しました。")


if __name__ == "__main__":
    main()
