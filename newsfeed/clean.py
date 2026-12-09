"""HTML to plain text, URL normalising and item ids. Everything fetched is untrusted: it only ever becomes text."""
import hashlib
import html
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit, urlunsplit

SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "footer", "header", "form", "iframe"}
BLOCK_TAGS = {"p", "br", "li", "div", "h1", "h2", "h3", "h4", "tr", "section", "article", "blockquote", "pre"}


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip += 1
        elif tag in BLOCK_TAGS:
            self.out.append("\n")
        if tag == "li" and not self.skip:
            self.out.append("- ")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def text(markup, limit=None):
    """Plain text from HTML (or already-plain text), whitespace collapsed, lines kept."""
    if not markup:
        return ""
    p = _Text()
    try:
        p.feed(markup)
        p.close()
        s = "".join(p.out)
    except Exception:
        s = re.sub(r"<[^>]+>", " ", markup)
    s = html.unescape(s).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.splitlines()]
    s = "\n".join(ln for ln in lines if ln)
    return s[:limit] if limit else s


def lang(*texts):
    """'ru' when most letters are Cyrillic, else 'en'. The summary is written in this language."""
    s = " ".join(t for t in texts if t)
    letters = [c for c in s if c.isalpha()]
    cyr = sum(1 for c in letters if "Ѐ" <= c <= "ӿ")
    return "ru" if letters and cyr / len(letters) > 0.4 else "en"


def safe_url(url):
    """The URL if it is plain http(s), else None. Nothing else is ever stored or opened."""
    if not url:
        return None
    url = url.strip()
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return None
    return url


def norm_url(url):
    p = urlsplit(url)
    query = "&".join(q for q in p.query.split("&") if q and not q.startswith(("utm_", "ref=", "source=")))
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), query, ""))


def item_id(url):
    return hashlib.sha1(norm_url(url).encode()).hexdigest()[:16]
