import unittest
from automation.content_factory import make_script
class ContentFactoryTests(unittest.TestCase):
 def test_builds_30_second_vertical_script_pack(self):
  p=make_script("Sample product","Useful for busy students.")
  self.assertEqual(p["duration_seconds"],30); self.assertEqual(len(p["scenes"]),4)
  self.assertIn("Sample product",p["voiceover_script"]); self.assertTrue(p["review_required"])
 def test_rejects_empty_topic(self):
  with self.assertRaises(ValueError): make_script(" ")
if __name__=="__main__": unittest.main()
