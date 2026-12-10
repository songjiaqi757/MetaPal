import os
import shutil
import tempfile

from django.http import Http404
from django.test import TestCase, override_settings

from MetaPal.media import _resolve


class VideoCallSessionTests(TestCase):
    def test_emotion_expired_session_returns_json_without_redirect(self):
        response = self.client.get("/chat/api/emotion/latest/")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertFalse(response.json()["success"])
        self.assertNotIn("Location", response)

    @override_settings(
        SESSION_COOKIE_SECURE=True,
        CSRF_COOKIE_SECURE=True,
        SESSION_COOKIE_SAMESITE="None",
        CSRF_COOKIE_SAMESITE="None",
    )
    def test_chat_session_supports_https_embedding(self):
        response = self.client.get("/chat/", secure=True)

        self.assertEqual(response.status_code, 200)
        for name in ("sessionid", "csrftoken"):
            self.assertTrue(response.cookies[name]["secure"])
            self.assertEqual(response.cookies[name]["samesite"], "None")
        self.assertTrue(response.cookies["sessionid"]["httponly"])

    def test_expired_session_returns_json_without_redirect(self):
        response = self.client.post("/chat/digital_human/start_video_call/")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertFalse(response.json()["success"])
        self.assertNotIn("Location", response)

    def test_chat_page_restores_session_before_starting_call(self):
        from unittest.mock import patch

        self.assertEqual(self.client.get("/chat/").status_code, 200)
        with patch("chat.views.digital_human.create_video_room", side_effect=RuntimeError("session accepted")) as create_room:
            response = self.client.post("/chat/digital_human/start_video_call/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["error"], "session accepted")
        create_room.assert_called_once()


class FrameEmbeddingHeadersTests(TestCase):
    """学伴页面需要能被课堂/学校门户用 iframe 嵌入。"""

    @override_settings(FRAME_ANCESTORS=["*"])
    def test_chat_page_does_not_forbid_embedding(self):
        response = self.client.get("/chat/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "frame-ancestors *", response["Content-Security-Policy"]
        )
        self.assertNotEqual(response.get("X-Frame-Options"), "DENY")

    @override_settings(FRAME_ANCESTORS=["https://lms.example.edu.cn"])
    def test_chat_page_allows_configured_parent_origin(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            "frame-ancestors https://lms.example.edu.cn;",
            response["Content-Security-Policy"],
        )
        self.assertNotEqual(response.get("X-Frame-Options"), "DENY")

    @override_settings(FRAME_ANCESTORS=["'self'"])
    def test_same_origin_still_sends_x_frame_options(self):
        response = self.client.get("/")

        self.assertEqual(response["X-Frame-Options"], "SAMEORIGIN")
        self.assertIn(
            "frame-ancestors 'self'", response["Content-Security-Policy"]
        )


class MediaRangeServingTests(TestCase):
    """Safari/iOS 需要 206 才能稳定播放 <audio>/<video>。"""

    def setUp(self):
        self.media_root = tempfile.mkdtemp(prefix="metapal-media-")
        self.addCleanup(shutil.rmtree, self.media_root, ignore_errors=True)
        self.payload = bytes(range(256)) * 8  # 2048 bytes
        with open(os.path.join(self.media_root, "sample.mp3"), "wb") as handle:
            handle.write(self.payload)

    def _get(self, **headers):
        with self.settings(DEBUG=True, MEDIA_ROOT=self.media_root):
            response = self.client.get("/media/sample.mp3", **headers)
            content = b"".join(response.streaming_content) if response.streaming else response.content
        return response, content

    def test_full_response_advertises_range_support(self):
        response, content = self._get()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Accept-Ranges"], "bytes")
        self.assertEqual(int(response["Content-Length"]), len(self.payload))
        self.assertEqual(content, self.payload)

    def test_range_request_returns_partial_content(self):
        response, content = self._get(HTTP_RANGE="bytes=100-199")

        self.assertEqual(response.status_code, 206)
        self.assertEqual(
            response["Content-Range"], f"bytes 100-199/{len(self.payload)}"
        )
        self.assertEqual(int(response["Content-Length"]), 100)
        self.assertEqual(content, self.payload[100:200])

    def test_suffix_range_returns_tail(self):
        response, content = self._get(HTTP_RANGE="bytes=-16")

        self.assertEqual(response.status_code, 206)
        self.assertEqual(
            response["Content-Range"],
            f"bytes {len(self.payload) - 16}-{len(self.payload) - 1}/{len(self.payload)}",
        )
        self.assertEqual(content, self.payload[-16:])

    def test_unsatisfiable_range_returns_416(self):
        response, _ = self._get(HTTP_RANGE="bytes=999999-")

        self.assertEqual(response.status_code, 416)
        self.assertEqual(
            response["Content-Range"], f"bytes */{len(self.payload)}"
        )

    def test_head_has_length_without_body(self):
        with self.settings(DEBUG=True, MEDIA_ROOT=self.media_root):
            response = self.client.head("/media/sample.mp3")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(int(response["Content-Length"]), len(self.payload))
        self.assertEqual(response.content, b"")

    def test_path_traversal_is_rejected(self):
        with self.assertRaises(Http404):
            _resolve(self.media_root, "../manage.py")
