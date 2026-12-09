import unittest

from newsfeed import clean


class CleanTest(unittest.TestCase):
    def test_text_drops_scripts_and_keeps_lines(self):
        s = clean.text("<p>Hello <b>world</b></p><script>alert(1)</script><ul><li>one</li></ul>")
        self.assertEqual(s, "Hello world\n- one")

    def test_text_unescapes_and_caps(self):
        self.assertEqual(clean.text("a &amp; b", 3), "a &")

    def test_safe_url_only_http(self):
        self.assertEqual(clean.safe_url(" https://x.io/a "), "https://x.io/a")
        for bad in ("javascript:alert(1)", "file:///etc/passwd", "data:text/html,x", "https://", "", None):
            self.assertIsNone(clean.safe_url(bad))

    def test_item_id_ignores_tracking_and_slash(self):
        self.assertEqual(clean.item_id("https://X.io/a/?utm_source=t"), clean.item_id("https://x.io/a"))
        self.assertNotEqual(clean.item_id("https://x.io/a"), clean.item_id("https://x.io/b"))

    def test_lang(self):
        self.assertEqual(clean.lang("OpenAI и Notion сделают ИИ-агентов совместимыми"), "ru")
        self.assertEqual(clean.lang("Claude Code adds hooks"), "en")
        self.assertEqual(clean.lang(""), "en")


if __name__ == "__main__":
    unittest.main()
