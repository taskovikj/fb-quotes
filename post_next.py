import os
import pathlib
import requests
from dotenv import load_dotenv

BASE = pathlib.Path(__file__).parent
load_dotenv(BASE / ".env", override=True)

PAGE_ID = os.getenv("FB_PAGE_ID")
TOKEN = os.getenv("FB_PAGE_TOKEN")
HASHTAGS = os.getenv(
    "POST_HASHTAGS",
    "#Motivation #PositiveVibes #LifeQuotes #ChangeYourLife #NewBeginnings #SelfGrowth #MindsetMatters #DailyMotivation #Inspiration #HealingJourney #BetterDaysAhead",
)

if not PAGE_ID or not TOKEN:
    raise SystemExit("Missing FB_PAGE_ID or FB_PAGE_TOKEN in .env")

queue_dir = BASE / "queue"
logs_dir = BASE / "logs"
logs_dir.mkdir(exist_ok=True)

images = sorted(queue_dir.glob("*.jpg"))
if not images:
    print("Queue is empty.")
    raise SystemExit(0)

img_path = images[0]
sidecar = img_path.with_suffix(".txt")
quote = sidecar.read_text(encoding="utf-8").strip() if sidecar.exists() else ""
caption = f"{quote}\n\n{HASHTAGS}".strip()

url = f"https://graph.facebook.com/v23.0/{PAGE_ID}/photos"
with open(img_path, "rb") as f:
    r = requests.post(
        url,
        data={"caption": caption, "access_token": TOKEN},
        files={"source": f},
        timeout=90,
    )

log_line = f"{img_path.name} | caption={caption!r} | {r.status_code} | {r.text}\n"
with open(logs_dir / "post.log", "a", encoding="utf-8") as lf:
    lf.write(log_line)

r.raise_for_status()
img_path.unlink(missing_ok=True)
if sidecar.exists():
    sidecar.unlink(missing_ok=True)
print(f"Posted and deleted: {img_path.name}")
