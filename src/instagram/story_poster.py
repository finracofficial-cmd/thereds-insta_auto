import time
import logging
import requests
from config.settings import INSTAGRAM_USER_ID, INSTAGRAM_ACCESS_TOKEN, INSTAGRAM_API_BASE

logger = logging.getLogger(__name__)

_SESSION = requests.Session()
_SESSION.headers.update({"Accept": "application/json"})


def _post(url: str, params: dict) -> dict:
    params["access_token"] = INSTAGRAM_ACCESS_TOKEN
    resp = _SESSION.post(url, data=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def post_story(image_url: str) -> str:
    """画像URLを使って Instagram Story を投稿し、メディアIDを返す。"""
    logger.info("ストーリー投稿開始: %s", image_url)

    # Step 1: メディアコンテナ作成
    container = _post(
        f"{INSTAGRAM_API_BASE}/{INSTAGRAM_USER_ID}/media",
        {
            "media_type": "IMAGE",
            "image_url": image_url,
            "is_carousel_item": "false",
        },
    )
    container_id = container["id"]
    logger.debug("コンテナ作成完了: %s", container_id)

    # Step 2: 処理完了まで待機（最大 60 秒）
    _wait_for_container(container_id)

    # Step 3: 公開
    result = _post(
        f"{INSTAGRAM_API_BASE}/{INSTAGRAM_USER_ID}/media_publish",
        {"creation_id": container_id},
    )
    media_id = result["id"]
    logger.info("ストーリー投稿完了: media_id=%s", media_id)
    return media_id


def _wait_for_container(container_id: str, timeout: int = 60) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        resp = _SESSION.get(
            f"{INSTAGRAM_API_BASE}/{container_id}",
            params={
                "fields": "status_code,status",
                "access_token": INSTAGRAM_ACCESS_TOKEN,
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        status = data.get("status_code", "")
        if status == "FINISHED":
            return
        if status == "ERROR":
            raise RuntimeError(f"メディアコンテナ処理エラー: {data}")
        logger.debug("コンテナステータス: %s 待機中…", status)
        time.sleep(5)
    raise TimeoutError(f"コンテナ {container_id} の処理がタイムアウトしました")
