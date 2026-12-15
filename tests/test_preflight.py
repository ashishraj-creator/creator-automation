import os, unittest
from unittest.mock import patch
from automation.preflight import check
class PreflightTests(unittest.TestCase):
 def test_missing_secrets(self):
  with patch.dict(os.environ,{},clear=True):
   r=check()
  self.assertFalse(r["youtube"]["ready"]); self.assertIn("YOUTUBE_REFRESH_TOKEN",r["youtube"]["missing"])
  self.assertNotIn("value",str(r))
 def test_youtube_ready(self):
  e={"YOUTUBE_CLIENT_ID":"a","YOUTUBE_CLIENT_SECRET":"b","YOUTUBE_REFRESH_TOKEN":"c"}
  with patch.dict(os.environ,e,clear=True): self.assertTrue(check()["youtube"]["ready"])
if __name__=="__main__": unittest.main()
