import unittest

from newsfeed.fetch import anthropic, feeds

SRC = {"id": "s", "name": "Source", "kind": "feed"}
RSS = b"""<rss><channel>
<item><title>First &amp; best</title><link>https://a.io/1</link><pubDate>Tue, 08 Dec 2026 19:05:13 +0000</pubDate>
<description>&lt;p&gt;Body&lt;/p&gt;</description></item>
<item><title>Bad link</title><link>javascript:alert(1)</link></item>
</channel></rss>"""
ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Atom post</title>
<link rel="alternate" href="https://b.io/p"/><published>2026-12-09T04:01:29+00:00</published>
<content type="html">&lt;ul&gt;&lt;li&gt;Added X&lt;/li&gt;&lt;/ul&gt;</content></entry></feed>"""
PAGE = """<a href="/news/announcements">Announcements</a>
<a href="/news/claude-new-thing" class="c"><h3>Claude new thing</h3><p>We are shipping it.</p></a>
<a href="/news/claude-new-thing">Claude new thing</a>"""


class FetchTest(unittest.TestCase):
    def test_rss(self):
        items = feeds.parse(RSS, SRC)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "First & best")
        self.assertEqual(items[0]["published"], "2026-12-08T19:05:13Z")
        self.assertEqual(items[0]["text"], "Body")

    def test_atom(self):
        items = feeds.parse(ATOM, SRC)
        self.assertEqual(items[0]["url"], "https://b.io/p")
        self.assertEqual(items[0]["published"], "2026-12-09T04:01:29Z")
        self.assertEqual(items[0]["text"], "- Added X")

    def test_anthropic_page_skips_categories_and_duplicates(self):
        items = anthropic.parse(PAGE, {"id": "anthropic", "name": "Anthropic"})
        self.assertEqual([i["title"] for i in items], ["Claude new thing"])
        self.assertEqual(items[0]["url"], "https://www.anthropic.com/news/claude-new-thing")
        self.assertEqual(items[0]["text"], "We are shipping it.")
        self.assertIsNone(items[0]["published"])

    def test_parse_date(self):
        self.assertEqual(feeds.parse_date("2026-12-09T04:01:29Z"), "2026-12-09T04:01:29Z")
        self.assertIsNone(feeds.parse_date("not a date"))


if __name__ == "__main__":
    unittest.main()
