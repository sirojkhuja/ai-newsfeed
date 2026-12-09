"""RSS 2.0 and Atom feeds."""
import email.utils
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from .. import config
from ..clean import item_id, safe_url, text
from .http import get

A = "{http://www.w3.org/2005/Atom}"
CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"
MEDIA = "{http://search.yahoo.com/mrss/}"


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s) if "," in s or s[:1].isalpha() else \
            datetime.fromisoformat(s.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atom_link(e):
    for ln in e.findall(A + "link"):
        if ln.get("rel", "alternate") == "alternate" and ln.get("href"):
            return ln.get("href")
    return None


def _rss(it):
    body = it.findtext(CONTENT) or it.findtext("description") or ""
    return it.findtext("title"), it.findtext("link"), it.findtext("pubDate"), body


def _atom(e):
    body = e.findtext(A + "content") or e.findtext(A + "summary") or e.findtext(MEDIA + "group/" + MEDIA + "description")
    return e.findtext(A + "title"), _atom_link(e), e.findtext(A + "published") or e.findtext(A + "updated"), body or ""


def parse(raw, source, limit=config.TEXT_CHARS):
    root = ET.fromstring(raw)
    rows = [_rss(i) for i in root.iter("item")] or [_atom(e) for e in root.iter(A + "entry")]
    items = []
    for title, link, date, body in rows:
        url = safe_url(link)
        title = text(title or "", 300)
        if not url or not title:
            continue
        items.append({"id": item_id(url), "source": source["id"], "source_name": source["name"], "url": url,
                      "title": title, "published": parse_date(date), "text": text(body, limit),
                      "kind": "article", "lang": source.get("lang")})
    return items


def read(source):
    return parse(get(source["url"]), source)
