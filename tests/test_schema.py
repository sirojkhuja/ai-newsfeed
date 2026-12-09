import unittest

from newsfeed import schema


def verdict(i, **kw):
    v = {"i": i, "keep": True, "reason": "r", "topic": "tools", "score": 3, "points": ["p"], "same_as": None}
    v.update(kw)
    return v


class SchemaTest(unittest.TestCase):
    def test_only_indexes_we_sent_once_each(self):
        answer = {"items": [verdict(0), verdict(0, score=5), verdict(7), verdict(-1), verdict("1")]}
        out = schema.check_articles(answer, 2, set())
        self.assertEqual(list(out), [0])
        self.assertEqual(out[0]["score"], 3)

    def test_values_are_clamped(self):
        out = schema.check_articles({"items": [verdict(0, score=99, topic="politics", points=["a"] * 9)]}, 1, set())
        self.assertEqual((out[0]["score"], out[0]["topic"], len(out[0]["points"])), (5, "other", 3))

    def test_same_as_must_be_known(self):
        answer = {"items": [verdict(0, same_as="abc"), verdict(1, same_as="nope"), verdict(2, same_as="i:0")]}
        out = schema.check_articles(answer, 3, {"abc"})
        self.assertEqual([out[n]["same_as"] for n in range(3)], ["abc", None, "i:0"])

    def test_release_lists_are_capped(self):
        out = schema.check_release({"versions": ["2.1.1"], "new": ["x"] * 9, "changed": [], "fixes": [" "],
                                    "enterprise_count": -2, "other_count": 4})
        self.assertEqual((len(out["new"]), out["fixes"], out["enterprise_count"]), (4, [], 0))


if __name__ == "__main__":
    unittest.main()
