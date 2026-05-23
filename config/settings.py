import os
from dotenv import load_dotenv

load_dotenv()

INSTAGRAM_USER_ID = os.environ["INSTAGRAM_USER_ID"]
INSTAGRAM_ACCESS_TOKEN = os.environ["INSTAGRAM_ACCESS_TOKEN"]

THREADS_USER_ID = os.environ["THREADS_USER_ID"]
THREADS_ACCESS_TOKEN = os.environ["THREADS_ACCESS_TOKEN"]

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
TZ = os.getenv("TZ", "Asia/Tokyo")

INSTAGRAM_API_BASE = "https://graph.instagram.com/v21.0"
THREADS_API_BASE = "https://graph.threads.net/v1.0"

# 投稿スケジュール（HH:MM、JST）
STORY_TIMES = ["09:00", "14:00", "20:00"]
THREADS_TIMES = ["10:00", "19:00"]
