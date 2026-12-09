"""When a feed gives only a title (dev.by, Hacker News, the Anthropic page), read the article page for text."""
import re
from concurrent.futures import ThreadPoolExecutor

from .. import config
from ..clean import text
from .http import get_text

META = re.compile(r'<meta[^>]+(?:property|name)="(?:og:description|description)"[^>]+content="([^"]*)"', re.I)
PUBLISHED = re.compile(r'<meta[^>]+property="article:published_time"[^>]+content="([^"]+)"', re.I)
ARTICLE = re.compile(r"<article\b.*?</article>", re.S | re.I)
PARA = re.compile(r"<p\b[^>]*>.*?</p>", re.S | re.I)


def page_text(page):
    meta = META.search(page)
    body = ARTICLE.search(page)
    paras = " ".join(PARA.findall(body.group(0) if body else page)[:30])
    out = (text(meta.group(1)) + "\n" if meta else "") + text(paras)
    published = PUBLISHED.search(page)
    return out[:config.TEXT_CHARS], published.group(1) if published else None


def _enrich(item):
    try:
        body, published = page_text(get_text(item["url"], timeout=12))
    except Exception:
        return item
    if len(body) > len(item["text"]):
        item["text"] = body
    if not item.get("published") and published:
        from .feeds import parse_date
        item["published"] = parse_date(published)
    return item


def enrich(items):
    short = [i for i in items if i["kind"] == "article" and len(i["text"]) < config.SHORT_TEXT]
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(_enrich, short))
    return items
