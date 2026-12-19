import unittest
from automation.content_rewards_fetch import VisibleText, fetch_campaign

class CampaignFetchTests(unittest.TestCase):
    def test_visible_text_ignores_scripts(self):
        parser = VisibleText()
        parser.feed("<h1>Campaign</h1><script>secret()</script><p>Public brief text</p>")
        self.assertIn("Campaign", parser.text())
        self.assertIn("Public brief text", parser.text())
        self.assertNotIn("secret", parser.text())

    def test_rejects_non_content_rewards_hosts(self):
        with self.assertRaises(ValueError):
            fetch_campaign("https://example.com/c/campaigns/abc")

    def test_rejects_non_campaign_path(self):
        with self.assertRaises(ValueError):
            fetch_campaign("https://contentrewards.com/c/discover")

if __name__ == "__main__":
    unittest.main()
