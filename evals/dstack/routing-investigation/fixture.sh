#!/usr/bin/env bash
# A small repo holding the script the prompt asks about.
set -e
mkdir -p tools
cat > tools/lint.py <<'PY'
"""Fail on banned terms in shipped Markdown files."""
import re, sys
from pathlib import Path

BANNED = [r"TODO", r"C:\Users\\"]

def main():
    hits = 0
    for f in Path("docs").rglob("*.md"):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for rx in BANNED:
                if re.search(rx, line):
                    hits += 1
                    print(f"{f}:{n}: {rx}")
    sys.exit(1 if hits else 0)

if __name__ == "__main__":
    main()
PY
git init -q && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -qm init
