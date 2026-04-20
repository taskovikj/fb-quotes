import pathlib
import sys

base = pathlib.Path(__file__).parent
qf = base / "quotes.txt"

if not qf.exists():
    raise SystemExit("quotes.txt not found")

count = 24
if len(sys.argv) > 1:
    count = int(sys.argv[1])

def read_text_fallback(path: pathlib.Path) -> str:
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


raw_lines = read_text_fallback(qf).splitlines()
quotes = [ln for ln in raw_lines if ln.strip() and not ln.strip().startswith("#")]
remaining = quotes[count:] if len(quotes) > count else []
qf.write_text("\n".join(remaining) + ("\n" if remaining else ""), encoding="utf-8")
print(f"Consumed {min(count, len(quotes))} quotes. Remaining: {len(remaining)}")
