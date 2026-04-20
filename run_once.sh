#!/usr/bin/env bash
set -euo pipefail

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BASE"

if [ -f "$BASE/.venv/bin/activate" ]; then
  # shellcheck source=/dev/null
  source "$BASE/.venv/bin/activate"
fi

python3 generate_batch.py
python3 post_next.py
