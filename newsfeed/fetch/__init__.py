"""Source readers. Each returns items: {id, source, source_name, url, title, published, text, kind, lang}."""
from . import anthropic, feeds, releases

READERS = {"feed": feeds.read, "anthropic_page": anthropic.read, "releases": releases.read}


def read(source):
    return READERS[source["kind"]](source)
