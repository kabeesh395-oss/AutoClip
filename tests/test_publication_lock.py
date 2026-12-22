import unittest
from pathlib import Path
from unittest.mock import patch

from autoclip_app import youtube
from autoclip_app.production.multi_publisher import InstagramReelsPublisher


class PublicationLockTest(unittest.TestCase):
    def test_immediate_and_scheduled_youtube_stop_before_oauth(self):
        with patch.object(youtube, "youtube_status", side_effect=AssertionError("OAuth access")):
            for visibility in ("public", "private", "unlisted", "invalid"):
                with self.assertRaises(PermissionError):
                    youtube.upload_public_video(Path("sample.mp4"), "title", "", privacy_status=visibility)
            with self.assertRaises(PermissionError):
                youtube.schedule_youtube_video(Path("sample.mp4"), "title", "", "2030-01-01T00:00:00Z")

    def test_instagram_stops_before_credentials(self):
        publisher = InstagramReelsPublisher()
        with patch.object(publisher, "get_credentials", side_effect=AssertionError("credential access")):
            with self.assertRaises(PermissionError):
                publisher.publish(None, None)

    def test_remote_job_has_no_upload_credentials(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/autoclip-remote.yml").read_text(encoding="utf-8")
        self.assertNotIn("secrets.", workflow)
        self.assertIn("confirm_rights", workflow)
        worker = (root / "remote_worker.py").read_text(encoding="utf-8")
        self.assertNotIn("upload_public_video", worker)
        self.assertIn('"uploaded_count": 0', worker)
