"""anthropic.com/news has no feed: read the article links on the page. Dates come from first sight."""
import re

from .. import config
from ..clean import item_id, text
from .http import get_text

LINK = re.compile(r'<a[^>]+href="(/news/[a-z0-9][a-z0-9-]*)"[^>]*>(.*?)</a>', re.S)
NOT_ARTICLES = {"announcements", "product", "policy", "research", "societal-impacts", "economic-research"}


def parse(page, source):
    items, seen = [], set()
    for m in LINK.finditer(page):
        slug = m.group(1).rsplit("/", 1)[-1]
        if slug in NOT_ARTICLES or "-" not in slug or slug in seen:
            continue
        parts = [p for p in re.split(r"<[^>]+>", m.group(2)) if p.strip()]
        if not parts:
            continue
        seen.add(slug)
        url = "https://www.anthropic.com" + m.group(1)
        title = text(parts[0], 300)
        items.append({"id": item_id(url), "source": source["id"], "source_name": source["name"], "url": url,
                      "title": title, "published": None, "text": text(" ".join(parts[1:]), config.TEXT_CHARS),
                      "kind": "article", "lang": None})
    return items


def read(source):
    return parse(get_text(source["url"]), source)
