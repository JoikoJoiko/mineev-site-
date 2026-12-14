from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import RequestFactory, SimpleTestCase

from .media import serve_media


class MediaTests(SimpleTestCase):
    def test_video_ranges(self):
        data = b'0123456789'
        with TemporaryDirectory() as root:
            for name in ('clip.mp4', 'stage.pdf'):
                (Path(root) / name).write_bytes(data)
            for name, header, status, expected, interval in [
                ('clip.mp4', 'bytes=2-5', 206, b'2345', 'bytes 2-5/10'),
                ('clip.mp4', 'bytes=7-', 206, b'789', 'bytes 7-9/10'),
                ('clip.mp4', 'bytes=-2', 206, b'89', 'bytes 8-9/10'),
                ('clip.mp4', 'bytes=10-', 416, b'', 'bytes */10'),
                ('clip.mp4', '', 200, data, None),
                ('stage.pdf', 'bytes=2-5', 200, data, None),
            ]:
                with self.subTest(name=name, header=header):
                    request = RequestFactory().get('/', HTTP_RANGE=header)
                    response = serve_media(request, name, root)
                    self.addCleanup(response.close)
                    self.assertEqual(response.status_code, status)
                    self.assertEqual(response.get('Content-Range'), interval)
                    body = b''.join(response) if response.streaming else response.content
                    self.assertEqual(body, expected)
                    response.close()
