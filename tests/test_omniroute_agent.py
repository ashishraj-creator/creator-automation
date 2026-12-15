import json
import unittest
from unittest.mock import Mock, patch

from automation.local_agent import generate, safe_url, sanitize_brief

class LocalAgentTests(unittest.TestCase):
    def test_private_code_redaction(self):
        source = 'Enter "SAMPLE-ONLY".\nThis code is for you only: keep it private!'
        clean, count = sanitize_brief(source)
        self.assertEqual(count, 1)
        self.assertNotIn("SAMPLE-ONLY", clean)

    def test_campaign_query_removed(self):
        self.assertEqual(
            safe_url("https://contentrewards.com/c/campaigns/abc?sid=dummy"),
            "https://contentrewards.com/c/campaigns/abc"
        )

    @patch("automation.local_agent.requests.post")
    def test_content_always_requires_review(self, post):
        response = Mock()
        response.ok = True
        response.headers = {"x-omniroute-provider": "aihorde"}
        response.json.return_value = {
            "choices": [{"message": {"content": json.dumps({"hook_options": [], "caption": "draft"})}}]
        }
        post.return_value = response
        result = generate("Use approved footage. Make a 20 second vertical video.")
        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["publication_authorized"])
        self.assertEqual(result["provider"], "aihorde")
        self.assertIn("/v1/chat/completions", post.call_args.args[0])

if __name__ == "__main__":
    unittest.main()
