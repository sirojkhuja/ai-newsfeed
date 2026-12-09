"""GitHub release feeds (Claude Code): the Atom entry carries the full release notes."""
from .. import config
from .feeds import parse
from .http import get


def read(source):
    items = parse(get(source["url"]), source, config.RELEASE_CHARS)
    for it in items:
        it["kind"] = "release"
        it["title"] = "%s %s" % (source["name"], it["title"].lstrip("v").strip())
    return items
