"""Line caps: small single-purpose files. Run by CI and before each commit."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPS = {".py": 200, ".md": 150, ".yml": 120, ".json": 120}
SKIP = {".git", "data", ".venv", "app", "__pycache__"}


def main():
    bad = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or SKIP & set(p.relative_to(ROOT).parts) or p.suffix not in CAPS:
            continue
        n = sum(1 for line in p.read_text().splitlines() if line.strip())
        if n > CAPS[p.suffix]:
            bad.append("%s: %d lines (cap %d)" % (p.relative_to(ROOT), n, CAPS[p.suffix]))
    print("\n".join(bad) or "line caps ok")
    return 1 if bad else 0


sys.exit(main())
