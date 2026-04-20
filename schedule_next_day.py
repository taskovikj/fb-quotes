import os
import pathlib
import datetime as dt
import time
import random
import requests
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

BASE = pathlib.Path(__file__).parent
load_dotenv(BASE / ".env", override=True)

PAGE_ID = os.getenv("FB_PAGE_ID")
TOKEN = os.getenv("FB_PAGE_TOKEN")
TIMEZONE = os.getenv("SCHEDULE_TZ", "Europe/Skopje")
MAX_POSTS = int(os.getenv("BATCH_SIZE", "24"))
HASHTAGS = os.getenv(
    "POST_HASHTAGS",
    "#Motivation #PositiveVibes #LifeQuotes #ChangeYourLife #NewBeginnings #SelfGrowth #MindsetMatters #DailyMotivation #Inspiration #HealingJourney #BetterDaysAhead",
)

# Rate-limit controls
REQUEST_DELAY_SECONDS = float(os.getenv("SCHEDULE_REQUEST_DELAY_SECONDS", "2.5"))
MAX_RETRIES = int(os.getenv("SCHEDULE_MAX_RETRIES", "5"))
BACKOFF_BASE_SECONDS = float(os.getenv("SCHEDULE_BACKOFF_BASE_SECONDS", "12"))

if not PAGE_ID or not TOKEN:
    raise SystemExit("Missing FB_PAGE_ID or FB_PAGE_TOKEN in .env")

queue_dir = BASE / "queue"
logs_dir = BASE / "logs"
logs_dir.mkdir(exist_ok=True)

images = sorted(queue_dir.glob("*.jpg"))[:MAX_POSTS]
if not images:
    print("Queue is empty. Nothing to schedule.")
    raise SystemExit(0)

local_tz = ZoneInfo(TIMEZONE)
now_local = dt.datetime.now(local_tz)
next_day = (now_local + dt.timedelta(days=1)).date()
start_local = dt.datetime(next_day.year, next_day.month, next_day.day, 0, 10, tzinfo=local_tz)

url = f"https://graph.facebook.com/v23.0/{PAGE_ID}/photos"
scheduled_count = 0


def post_with_retry(img_path: pathlib.Path, caption: str, epoch: int):
    last_resp = None
    for attempt in range(1, MAX_RETRIES + 1):
        with open(img_path, "rb") as f:
            resp = requests.post(
                url,
                data={
                    "access_token": TOKEN,
                    "published": "false",
                    "scheduled_publish_time": str(epoch),
                    "caption": caption,
                },
                files={"source": f},
                timeout=120,
            )

        last_resp = resp
        if resp.ok:
            return resp

        status = resp.status_code
        # Retry on rate limit and transient server/network errors
        if status in (429, 500, 502, 503, 504):
            sleep_for = BACKOFF_BASE_SECONDS * attempt + random.uniform(0, 2.0)
            time.sleep(sleep_for)
            continue

        # non-retriable
        return resp

    return last_resp


with open(logs_dir / "schedule.log", "a", encoding="utf-8") as log:
    for i, img_path in enumerate(images):
        sidecar = img_path.with_suffix(".txt")
        quote = sidecar.read_text(encoding="utf-8").strip() if sidecar.exists() else ""
        caption = f"{quote}\n\n{HASHTAGS}".strip()

        # Every 2 hours: 00:10, 02:10, ..., 22:10
        publish_time = start_local + dt.timedelta(hours=i * 2)
        epoch = int(publish_time.timestamp())

        r = post_with_retry(img_path, caption, epoch)

        log_line = (
            f"{img_path.name} | {publish_time.isoformat()} | caption={caption!r} | "
            f"{r.status_code} | {r.text}\n"
        )
        log.write(log_line)

        if r.ok:
            img_path.unlink(missing_ok=True)
            if sidecar.exists():
                sidecar.unlink(missing_ok=True)
            scheduled_count += 1
            # spread requests to reduce burst rate-limit
            time.sleep(REQUEST_DELAY_SECONDS)
        else:
            print(f"Failed scheduling {img_path.name}: {r.status_code}")
            r.raise_for_status()

print(f"Scheduled {scheduled_count} post(s) for next day and removed them from queue.")
