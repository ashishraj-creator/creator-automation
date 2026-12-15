import unittest

from automation.free_factory import parse_rss


class RssParsingTests(unittest.TestCase):
    def test_parses_story_and_escapes(self):
        xml = """<?xml version="1.0"?>
        <rss><channel><item>
          <title>New &amp; Emerging Brand</title>
          <link>https://example.com/story</link>
          <description><![CDATA[<p>Useful <b>context</b> here.</p>]]></description>
        </item></channel></rss>"""
        rows = parse_rss(xml, "test feed")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["title"], "New & Emerging Brand")
        self.assertEqual(rows[0]["link"], "https://example.com/story")
        self.assertIn("context", rows[0]["description"])
        self.assertEqual(rows[0]["category"], "test feed")

    def test_empty_feed(self):
        self.assertEqual(parse_rss("<rss><channel /></rss>", "empty"), [])


if __name__ == "__main__":
    unittest.main()
