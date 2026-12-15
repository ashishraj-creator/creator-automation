import json
import tempfile
import unittest
from pathlib import Path

from automation.publishing import publish_manifest


class PublishingManifestTests(unittest.TestCase):
    def test_missing_manifest_fails_closed(self):
        with self.assertRaises(FileNotFoundError):
            publish_manifest("does-not-exist.json")

    def test_missing_local_video_fails_before_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            manifest.write_text(json.dumps({
                "video_file": str(Path(tmp) / "missing.mp4"),
                "video_url": "https://example.com/video.mp4",
                "title": "Test",
                "caption": "Test caption",
                "platforms": ["youtube"]
            }))
            with self.assertRaisesRegex(RuntimeError, "video_file"):
                publish_manifest(str(manifest))

    def test_rejects_http_video_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "video.mp4"
            video.write_bytes(b"test")
            manifest = Path(tmp) / "manifest.json"
            manifest.write_text(json.dumps({
                "video_file": str(video),
                "video_url": "http://example.com/video.mp4",
                "title": "Test",
                "caption": "Test caption",
                "platforms": ["instagram"]
            }))
            with self.assertRaisesRegex(RuntimeError, "HTTPS"):
                publish_manifest(str(manifest))


if __name__ == "__main__":
    unittest.main()
