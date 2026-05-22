# fb-quotes

Generate quote images locally, then publish or schedule them to a Facebook page.

## Features

- Batch image generation from `quotes.txt`
- Background photo selection from `photos/`
- Optional `logo.png` watermark
- Immediate posting with `post_next.py`
- Next-day scheduling with two-hour slots
- Quote pool maintenance helpers
- Optional Telegram low-quote alert

## Requirements

- Python 3.11+
- Pillow
- Facebook page ID and page access token

## Install

Windows PowerShell:

```powershell
git clone https://github.com/taskovikj/fb-quotes.git
cd fb-quotes
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Linux/macOS:

```bash
git clone https://github.com/taskovikj/fb-quotes.git
cd fb-quotes
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your own content:

- One quote per line in `quotes.txt`
- Background images in `photos/`
- Optional `logo.png` in the repo root

## Run

Generate a batch:

```bash
python generate_batch.py
```

Schedule the generated queue for next day:

```bash
python schedule_next_day.py
```

Post one image immediately:

```bash
python post_next.py
```

## Helpers

```bash
python check_quotes_remaining.py
python ensure_min_quotes.py
python consume_quotes.py 24
```

## Configuration

Use `.env` to configure image size, font size, batch size, scheduling timezone, hashtags, and Facebook credentials.

## License

MIT License.
