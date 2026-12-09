"""Paths and limits. DATA is a checkout of the `data` branch: digests, latest.json and the seen-item state."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("NEWSFEED_DATA", str(ROOT / "data")))
SOURCES = ROOT / "sources.json"
PROMPTS = ROOT / "newsfeed" / "prompts"

MODEL = os.environ.get("NEWSFEED_MODEL", "haiku")
CLAUDE = os.environ.get("NEWSFEED_CLAUDE", "claude")
CLAUDE_TIMEOUT = 420

MAX_ITEMS_PER_RUN = 40  # newest first; the rest are marked seen so a backlog never floods one digest
BATCH = 20  # articles per Claude call
FRESH_HOURS = 48  # anything published earlier is not news
SEEN_DAYS = 14
LATEST_HOURS = 72  # window of latest.json, the file the phone and Helm read
LATEST_MAX = 200
KEEP_DAYS = 30  # hourly digest files kept (the data branch is one commit, so this bounds its size)
TEXT_CHARS = 2000  # article text sent to Claude
RELEASE_CHARS = 60000  # release notes sent to Claude
SHORT_TEXT = 400  # below this the article page is fetched for more text
PAGE_LIMIT = 3_000_000  # bytes read from any URL
USER_AGENT = "Mozilla/5.0 (compatible; ai-newsfeed/1.0; +https://github.com/sirojkhuja/ai-newsfeed)"
