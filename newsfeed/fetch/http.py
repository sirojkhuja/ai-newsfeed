"""The only network entry point: http(s) GET with a timeout and a size cap."""
import urllib.request

from .. import config
from ..clean import safe_url


def get(url, timeout=20):
    if not safe_url(url):
        raise ValueError("refusing non-http(s) URL")
    req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(config.PAGE_LIMIT)


def get_text(url, timeout=20):
    raw = get(url, timeout)
    for enc in ("utf-8", "cp1251", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")
