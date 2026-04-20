from pathlib import Path
import os
import requests
from dotenv import load_dotenv

base = Path(__file__).resolve().parent
load_dotenv(base / '.env', override=False)
qf = base / 'quotes.txt'
log = base / 'logs' / 'quotes_reminder.log'
statef = base / '.quotes_alert_state'

quotes = [ln.strip() for ln in qf.read_text(encoding='utf-8', errors='ignore').splitlines() if ln.strip()]
remaining = len(quotes)

msg = f"Quotes remaining: {remaining}"
if remaining <= 24:
    msg = f"REMINDER: only {remaining} quotes left in fb-quotes. Please add new quotes."

log.parent.mkdir(parents=True, exist_ok=True)
with log.open('a', encoding='utf-8') as f:
    f.write(msg + '\n')

# Telegram notify only when threshold is crossed or count changes under threshold
last = None
if statef.exists():
    try:
        last = int(statef.read_text(encoding='utf-8').strip())
    except Exception:
        last = None

if remaining <= 24 and remaining != last:
    bot = os.getenv('TG_BOT_TOKEN', '').strip()
    chat_id = os.getenv('TG_CHAT_ID', '').strip()
    if bot and chat_id:
        try:
            requests.post(
                f"https://api.telegram.org/bot{bot}/sendMessage",
                data={"chat_id": chat_id, "text": msg},
                timeout=20,
            )
        except Exception as e:
            with log.open('a', encoding='utf-8') as f:
                f.write(f"Telegram notify failed: {e}\n")
    else:
        with log.open('a', encoding='utf-8') as f:
            f.write("Telegram notify skipped: TG_BOT_TOKEN or TG_CHAT_ID missing\n")

statef.write_text(str(remaining), encoding='utf-8')
print(msg)
