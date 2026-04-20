import os
from pathlib import Path

BASE = Path(__file__).parent
qf = BASE / "quotes.txt"

MIN_QUOTES = int(os.getenv("MIN_QUOTES", "48"))
TOPUP_COUNT = int(os.getenv("TOPUP_COUNT", "240"))

SUBJECTS = [
    "Your discipline",
    "Your focus",
    "Your consistency",
    "Your mindset",
    "Your routine",
    "Your effort",
    "Your patience",
    "Your courage",
    "Your standards",
    "Your persistence",
]
VERBS = [
    "builds",
    "shapes",
    "creates",
    "drives",
    "unlocks",
    "protects",
    "strengthens",
    "elevates",
    "transforms",
    "multiplies",
]
OBJECTS = [
    "the future you want",
    "long-term growth",
    "real confidence",
    "daily momentum",
    "lasting success",
    "strong habits",
    "clear results",
    "a better version of you",
    "steady progress",
    "your next level",
]
CLOSERS = [
    "one decision at a time.",
    "even when motivation is low.",
    "especially on hard days.",
    "without waiting for perfect timing.",
    "through small consistent actions.",
    "with patience and intention.",
    "by doing the work daily.",
    "while others hesitate.",
    "if you keep showing up.",
    "starting with today.",
]


def load_quotes() -> list[str]:
    if not qf.exists():
        return []
    return [ln.strip() for ln in qf.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()]


def unique_candidates() -> list[str]:
    out = []
    for s in SUBJECTS:
        for v in VERBS:
            for o in OBJECTS:
                for c in CLOSERS:
                    out.append(f"{s} {v} {o} {c}")
    return out


def top_up_if_needed():
    existing = load_quotes()
    if len(existing) >= MIN_QUOTES:
        print(f"Quotes OK: {len(existing)} available (min {MIN_QUOTES})")
        return

    existing_set = set(existing)
    candidates = [q for q in unique_candidates() if q not in existing_set]

    if len(candidates) < TOPUP_COUNT:
        raise SystemExit(f"Not enough unique candidates left to top up {TOPUP_COUNT} quotes.")

    add = candidates[:TOPUP_COUNT]
    with qf.open("a", encoding="utf-8") as f:
        for q in add:
            f.write(q + "\n")

    print(f"Top-up added: {len(add)} unique quotes. Total now: {len(existing) + len(add)}")


if __name__ == "__main__":
    top_up_if_needed()
