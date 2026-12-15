import unittest

from automation.campaign_intelligence import analyze_brief


class CampaignBriefTests(unittest.TestCase):
    def test_extracts_campaign_rules_with_evidence(self):
        result = analyze_brief(
            "Video length: 15-30 seconds\n"
            "Format: 9:16 vertical, 1080x1920\n"
            "Add #ad in the caption.\n"
            "Use only approved footage.\n"
            "Publish on Instagram and submit the post link within 3 days."
        )
        checks = {item["requirement"]: item for item in result["checks"]}
        self.assertEqual(checks["duration"]["status"], "found")
        self.assertEqual(checks["aspect_ratio_or_resolution"]["status"], "found")
        self.assertEqual(checks["disclosure"]["status"], "found")
        self.assertEqual(checks["approved_assets"]["status"], "found")
        self.assertEqual(checks["platforms"]["status"], "found")
        self.assertEqual(checks["submission_and_deadline"]["status"], "found")

    def test_missing_rules_are_not_silently_approved(self):
        result = analyze_brief("Make an engaging video.")
        self.assertTrue(all(x["status"] == "not_found_review_required" for x in result["checks"]))
        self.assertIn("not campaign approval", result["warning"])


if __name__ == "__main__":
    unittest.main()
