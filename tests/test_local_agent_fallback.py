import unittest
from unittest.mock import patch

from automation.local_agent import generate


class LocalAgentFallbackTests(unittest.TestCase):
    @patch("automation.local_agent.requests.post", side_effect=RuntimeError("503 no workers"))
    def test_ai_outage_still_returns_review_pack(self, mocked_post):
        result = generate(
            "Video length: 15-30 seconds\\nFormat: 9:16 vertical\\n"
            "Add #ad in the caption.\\nUse only approved footage.\\n"
            "Publish on Instagram.",
            "https://contentrewards.com/c/campaigns/example"
        )
        self.assertEqual(result["generation_mode"], "local_fallback")
        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["publication_authorized"])
        self.assertIn("risk_flags", result["content_pack"])
        self.assertEqual(result["content_pack"]["hashtags"], [])

    def test_empty_brief_still_fails(self):
        with self.assertRaises(ValueError):
            generate("")


if __name__ == "__main__":
    unittest.main()
