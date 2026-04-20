# fb-quotes

Generate quote images locally, then publish or schedule them to a Facebook page.

## Features
- Batch image generation from `quotes.txt`
- Optional immediate post (`post_next.py`)
- Next-day scheduler (`schedule_next_day.py`)
- Quote pool maintenance helpers
- Optional Telegram low-quote alert

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Required environment variables
- `FB_PAGE_ID`
- `FB_PAGE_TOKEN`

## Run
Generate a batch:
```bash
python3 generate_batch.py
```

Schedule next day (every 2h slots):
```bash
python3 schedule_next_day.py
```

Post one immediately:
```bash
python3 post_next.py
```

## Config notes
Use `.env` to tune:
- image size/font/wrap
- batch size
- timezone and scheduling rate-limit settings
- hashtags

## Quote/content notes
- Add one quote per line in `quotes.txt`
- Put your own background photos in `photos/`
- Optional `logo.png` watermark

## Safety
Never commit real secrets. Keep tokens only in environment variables (`.env`).
