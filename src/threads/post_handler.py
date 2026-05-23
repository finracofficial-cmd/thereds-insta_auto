import time
import logging
import requests
from config.settings import THREADS_USER_ID, THREADS_ACCESS_TOKEN, THREADS_API_BASE

logger = logging.getLogger(__name__)

_SESSION = requests.Session()
_SESSION.headers.update({"Accept": "application/json"})


def _post(url: str, params: dict) -> dict:
    params["access_token"] = THREADS_ACCESS_TOKEN
    resp = _SESSION.post(url, data=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def post_threads(text: str, image_url: str | None = None) -> str:
    """Threads に投稿し、投稿IDを返す。"""
    logger.info("Threads投稿開始: %.40s…", text)

    payload: dict = {"text": text}

    if image_url:
        payload["media_type"] = "IMAGE"
        payload["image_url"] = image_url
    else:
        payload["media_type"] = "TEXT"

    # Step 1: 投稿コンテナ作成
    container = _post(
        f"{THREADS_API_BASE}/{THREADS_USER_ID}/threads",
        payload,
    )
    creation_id = container["id"]
    logger.debug("コンテナ作成完了: %s", creation_id)

    # Step 2: 処理完了まで待機
    _wait_for_container(creation_id)

    # Step 3: 公開
    result = _post(
        f"{THREADS_API_BASE}/{THREADS_USER_ID}/threads_publish",
        {"creation_id": creation_id},
    )
    post_id = result["id"]
    logger.info("Threads投稿完了: post_id=%s", post_id)
    return post_id


def _wait_for_container(creation_id: str, timeout: int = 60) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        resp = _SESSION.get(
            f"{THREADS_API_BASE}/{creation_id}",
            params={
                "fields": "status,error_message",
                "access_token": THREADS_ACCESS_TOKEN,
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        status = data.get("status", "")
        if status == "FINISHED":
            return
        if status == "ERROR":
            raise RuntimeError(f"Threadsコンテナ処理エラー: {data}")
        logger.debug("コンテナステータス: %s 待機中…", status)
        time.sleep(5)
    raise TimeoutError(f"コンテナ {creation_id} の処理がタイムアウトしました")
