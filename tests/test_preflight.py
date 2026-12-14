import os
import unittest
from unittest.mock import patch

from automation.preflight import checks_for


class PreflightTests(unittest.TestCase):
    def test_ugc_blocks_when_secrets_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertTrue(any(not item.configured for item in checks_for("ugc")))

    def test_campaign_requires_verified_brief(self):
        env = {
            "VIDEO_PROVIDER_API_KEY": "test",
            "VIDEO_PROVIDER_NAME": "test-provider",
            "NOTIFICATION_WEBHOOK_URL": "https://example.invalid/hook",
            "CONTENT_REWARDS_BRIEF_VERIFIED": "false",
        }
        with patch.dict(os.environ, env, clear=True):
            results = checks_for("campaign")
            verified = next(item for item in results if item.name == "CONTENT_REWARDS_BRIEF_VERIFIED")
            self.assertFalse(verified.configured)


if __name__ == "__main__":
    unittest.main()
