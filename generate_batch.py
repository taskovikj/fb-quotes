import os
import random
import textwrap
import pathlib
import datetime
from PIL import Image, ImageDraw, ImageFont
from dotenv import load_dotenv

BASE = pathlib.Path(__file__).parent
load_dotenv(BASE / ".env")

W = int(os.getenv("IMG_WIDTH", "1080"))
H = int(os.getenv("IMG_HEIGHT", "1350"))
BATCH = int(os.getenv("BATCH_SIZE", "24"))
FONT_SIZE = int(os.getenv("FONT_SIZE", "64"))
WRAP_WIDTH = int(os.getenv("WRAP_WIDTH", "28"))
OVERLAY_ALPHA = int(os.getenv("OVERLAY_ALPHA", "95"))

photos_dir = BASE / "photos"
queue_dir = BASE / "queue"
queue_dir.mkdir(exist_ok=True)

photos = [p for p in photos_dir.glob("*") if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".webp"]]
quotes_file = BASE / "quotes.txt"


def read_quotes_text(path: pathlib.Path) -> str:
    encodings = ["utf-8", "utf-8-sig", "cp1252", "latin-1"]
    for enc in encodings:
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    # final fallback (replace bad bytes)
    return path.read_text(encoding="utf-8", errors="replace")


quotes_raw = read_quotes_text(quotes_file)
quotes = [q.strip() for q in quotes_raw.splitlines() if q.strip() and not q.strip().startswith("#")]

if not photos:
    raise SystemExit("No photos found in photos/")
if not quotes:
    raise SystemExit("No quotes found in quotes.txt")
if len(quotes) < BATCH:
    raise SystemExit(f"Not enough quotes in quotes.txt. Need {BATCH}, found {len(quotes)}")

# Deterministic daily pick: always take first BATCH quotes from file order
selected_quotes = quotes[:BATCH]


def load_font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/local/share/fonts/DejaVuSans-Bold.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except OSError:
                pass

    print("Warning: no TrueType font found; using default PIL font.")
    return ImageFont.load_default()


main_font = load_font(FONT_SIZE)


def open_and_cover(path: pathlib.Path, w: int, h: int):
    img = Image.open(path).convert("RGB")
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


for i, quote in enumerate(selected_quotes):
    bg_path = random.choice(photos)

    img = open_and_cover(bg_path, W, H)
    draw = ImageDraw.Draw(img, "RGBA")

    draw.rectangle((0, 0, W, H), fill=(0, 0, 0, OVERLAY_ALPHA))

    wrapped = "\n".join(textwrap.wrap(quote, width=WRAP_WIDTH))
    bbox = draw.multiline_textbbox((0, 0), wrapped, font=main_font, spacing=14, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (W - tw) // 2
    ty = (H - th) // 2

    draw.multiline_text((tx + 3, ty + 3), wrapped, font=main_font, fill=(0, 0, 0, 180), spacing=14, align="center")
    draw.multiline_text((tx, ty), wrapped, font=main_font, fill=(255, 255, 255, 255), spacing=14, align="center")

    logo_path = BASE / "logo.png"
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGBA")
        logo_width = int(W * 0.25)
        ratio = logo_width / logo.width
        logo_height = int(logo.height * ratio)
        logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)

        opacity = 160
        alpha = logo.split()[3].point(lambda p: int(p * (opacity / 255)))
        logo.putalpha(alpha)

        lx = (W - logo_width) // 2
        ly = H - logo_height - 100
        img.paste(logo, (lx, ly), logo)

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    stem = f"quote_{ts}_{i:02d}"
    out_img = queue_dir / f"{stem}.jpg"
    out_txt = queue_dir / f"{stem}.txt"

    img.save(out_img, quality=92, optimize=True)
    out_txt.write_text(quote, encoding="utf-8")

print(f"Generated {len(selected_quotes)} images + caption sidecars (using first quotes in file order).")
