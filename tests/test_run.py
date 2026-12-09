"""The whole run with the network and Claude replaced, writing into a throwaway data folder."""
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from newsfeed import config, run, store

NOW = datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)


def item(n, kind="article", hours_ago=1, source="s"):
    pub = None if hours_ago is None else (NOW - timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"id": "id%d" % n, "source": source, "source_name": source.upper(), "url": "https://x.io/%d" % n,
            "title": "Title %d" % n, "published": pub, "text": "t" * 500, "kind": kind, "lang": None}


def fake_articles(items, recent):
    return {n: {"keep": n != 1, "reason": "r", "topic": "tools", "score": 4, "points": ["point"],
                "same_as": "i:0" if n == 2 else None} for n in range(len(items))}, 0.01


class RunTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.patches = [mock.patch.object(config, "DATA", self.dir), mock.patch.object(store, "utcnow", lambda: NOW),
                        mock.patch("newsfeed.fetch.page.enrich", lambda items: items)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def go(self, items, articles=fake_articles, release=None):
        release = release or (lambda g: ({"versions": ["2.1.1"], "new": ["n"], "changed": [], "fixes": [],
                                          "enterprise_count": 0, "other_count": 0}, 0.0))
        with mock.patch.object(run, "collect", lambda s: (items, [])), \
                mock.patch("newsfeed.summarize.articles", articles), mock.patch("newsfeed.summarize.release", release):
            return run.run()

    def test_first_run_keeps_drops_merges_and_skips_undated(self):
        items = [item(0), item(1), item(2, source="t"), item(3, hours_ago=None), item(4, hours_ago=72),
                 item(5, kind="release", source="cc")]
        d = self.go(items)
        self.assertEqual([c["id"] for c in d["kept"]], ["id5", "id0"])
        self.assertEqual(d["kept"][1]["also"], [{"source_name": "T", "url": "https://x.io/2"}])
        self.assertEqual(len(d["dropped"]), 1)
        seen = json.loads((self.dir / "state/seen.json").read_text())
        self.assertEqual(sorted(seen), ["id%d" % n for n in (0, 1, 2, 3, 4, 5)])
        latest = json.loads((self.dir / "latest.json").read_text())
        self.assertEqual([c["id"] for c in latest["items"]], ["id5", "id0"])
        self.assertTrue((self.dir / "digests/2026/12/09/10.json").exists())

    def test_failed_claude_call_leaves_items_unseen(self):
        def boom(items, recent):
            raise RuntimeError("claude down")
        d = self.go([item(0)], articles=boom)
        self.assertEqual(d["errors"], ["articles: claude down"])
        self.assertEqual(json.loads((self.dir / "state/seen.json").read_text()), {})

    def test_second_run_judges_undated_links(self):
        self.go([item(0)])
        d = self.go([item(0), item(9, hours_ago=None)])
        self.assertEqual([c["id"] for c in d["kept"]], ["id9"])

    def test_old_digests_are_pruned(self):
        old = self.dir / "digests/2026/08/01"
        old.mkdir(parents=True)
        (old / "10.json").write_text("{}")
        self.go([item(0)])
        self.assertFalse((self.dir / "digests/2026/08").exists())


if __name__ == "__main__":
    unittest.main()
