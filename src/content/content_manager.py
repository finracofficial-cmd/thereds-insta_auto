import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

STORIES_MANIFEST = Path("content/stories/manifest.json")
THREADS_POSTS = Path("content/threads/posts.json")
STORIES_TRACKER = Path("content/stories/index_tracker.json")
THREADS_TRACKER = Path("content/threads/index_tracker.json")


def _load_json(path: Path) -> list:
    if not path.exists():
        raise FileNotFoundError(f"コンテンツファイルが見つかりません: {path}")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list) or len(data) == 0:
        raise ValueError(f"コンテンツが空です: {path}")
    return data


def _load_index(tracker: Path) -> int:
    if tracker.exists():
        with open(tracker, encoding="utf-8") as f:
            return json.load(f).get("index", 0)
    return 0


def _save_index(tracker: Path, index: int) -> None:
    tracker.parent.mkdir(parents=True, exist_ok=True)
    with open(tracker, "w", encoding="utf-8") as f:
        json.dump({"index": index}, f)


def get_next_story() -> dict:
    items = _load_json(STORIES_MANIFEST)
    idx = _load_index(STORIES_TRACKER) % len(items)
    item = items[idx]
    _save_index(STORIES_TRACKER, idx + 1)
    logger.info("ストーリーコンテンツ取得: index=%d label=%s", idx, item.get("label", ""))
    return item


def get_next_threads_post() -> dict:
    items = _load_json(THREADS_POSTS)
    idx = _load_index(THREADS_TRACKER) % len(items)
    item = items[idx]
    _save_index(THREADS_TRACKER, idx + 1)
    logger.info("Threadsコンテンツ取得: index=%d text=%.30s…", idx, item.get("text", ""))
    return item
