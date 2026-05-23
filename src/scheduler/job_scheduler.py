import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from config.settings import STORY_TIMES, THREADS_TIMES, TZ

logger = logging.getLogger(__name__)


def _run_story_job():
    from src.content.content_manager import get_next_story
    from src.instagram.story_poster import post_story

    try:
        item = get_next_story()
        post_story(item["image_url"])
    except Exception:
        logger.exception("ストーリー投稿でエラーが発生しました")


def _run_threads_job():
    from src.content.content_manager import get_next_threads_post
    from src.threads.post_handler import post_threads

    try:
        item = get_next_threads_post()
        post_threads(item["text"], item.get("image_url"))
    except Exception:
        logger.exception("Threads投稿でエラーが発生しました")


def build_scheduler() -> BlockingScheduler:
    scheduler = BlockingScheduler(timezone=TZ)

    for time_str in STORY_TIMES:
        hour, minute = time_str.split(":")
        scheduler.add_job(
            _run_story_job,
            trigger=CronTrigger(hour=int(hour), minute=int(minute), timezone=TZ),
            id=f"story_{time_str.replace(':', '')}",
            name=f"Instagram Story {time_str}",
            replace_existing=True,
            misfire_grace_time=300,
        )
        logger.info("ストーリージョブ登録: %s JST", time_str)

    for time_str in THREADS_TIMES:
        hour, minute = time_str.split(":")
        scheduler.add_job(
            _run_threads_job,
            trigger=CronTrigger(hour=int(hour), minute=int(minute), timezone=TZ),
            id=f"threads_{time_str.replace(':', '')}",
            name=f"Threads {time_str}",
            replace_existing=True,
            misfire_grace_time=300,
        )
        logger.info("Threadsジョブ登録: %s JST", time_str)

    return scheduler
