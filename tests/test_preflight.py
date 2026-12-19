import os
import sys
import unittest
from unittest.mock import patch

from automation.preflight import check, main


class PreflightTests(unittest.TestCase):
    def test_missing_secrets(self):
        with patch.dict(os.environ, {}, clear=True):
            result = check()
        self.assertFalse(result["youtube"]["ready"])
        self.assertIn("YOUTUBE_REFRESH_TOKEN", result["youtube"]["missing"])
        self.assertFalse(result["campaign"]["ready"])
        self.assertNotIn("value", str(result))

    def test_youtube_ready(self):
        values = {
            "YOUTUBE_CLIENT_ID": "client",
            "YOUTUBE_CLIENT_SECRET": "secret",
            "YOUTUBE_REFRESH_TOKEN": "refresh",
        }
        with patch.dict(os.environ, values, clear=True):
            self.assertTrue(check()["youtube"]["ready"])

    def test_campaign_ready(self):
        values = {
            "CONTENT_REWARDS_BRIEF_VERIFIED": "true",
            "CONTENT_REWARDS_BRIEF_FILE": "campaigns/approved-brief.txt",
        }
        with patch.dict(os.environ, values, clear=True):
            self.assertTrue(check()["campaign"]["ready"])

    def test_video_generation_ready(self):
        values = {
            "VIDEO_PROVIDER_API_KEY": "not-printed",
            "VIDEO_PROVIDER_NAME": "provider",
        }
        with patch.dict(os.environ, values, clear=True):
            self.assertTrue(check()["video_generation"]["ready"])

    def test_ugc_alias_is_recognized(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(sys, "argv", ["preflight", "ugc"]):
            self.assertEqual(main(), 1)

    def test_unknown_group_is_rejected(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(sys, "argv", ["preflight", "not-a-group"]):
            self.assertEqual(main(), 2)


if __name__ == "__main__":
    unittest.main()
