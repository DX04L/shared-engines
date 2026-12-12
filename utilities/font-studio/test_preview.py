import hashlib
import io
import unittest
from pathlib import Path

from PIL import Image

from check_release import BASE
from preview import app
from repertoire import MOE, repertoire


class PreviewTests(unittest.TestCase):
    def test_sources(self):
        for font in [
            BASE,
            BASE.replace("Sans", "Serif"),
            BASE.replace("Sans", "Serif").replace("Regular", "Bold"),
        ]:
            self.assertTrue(Path(font).exists())
        self.assertEqual(
            hashlib.sha256((MOE + "\n").encode()).hexdigest(),
            "a721a1a5ccf5a04d62dd3c7c62e1c7ccb2b9df341b8e38a06afe881669bfeb53",
        )
        self.assertEqual(len(set(repertoire("extended"))), 13000)

    def test_private_jobs(self):
        client = app.test_client()
        self.assertEqual(client.get("/job").status_code, 404)
        self.assertEqual(client.get("/job?font=1").status_code, 404)
        self.assertEqual(client.post("/job?scope=proof").status_code, 403)
        with client.get("/") as response:
            self.assertEqual(response.headers["Cache-Control"], "no-store")
        headers = {"X-Studio": "confirm", "Content-Type": "image/png"}
        self.assertEqual(
            client.post("/job?scope=moe", data=b"broken", headers=headers).status_code,
            400,
        )
        buf = io.BytesIO()
        Image.new("L", (2401, 30)).save(buf, "PNG")
        self.assertEqual(
            client.post(
                "/job?scope=moe", data=buf.getvalue(), headers=headers
            ).status_code,
            413,
        )

    def test_curve_transfer_and_repetition_gate(self):
        import cv2
        import numpy as np

        import alignment
        import stroke_registration as registration

        line = np.array([[20, 80], [140, 80]])
        base = np.zeros((160, 160), np.uint8)
        cv2.line(base, (20, 80), (140, 80), 1, 5)
        observed = np.zeros_like(base)
        cv2.polylines(
            observed, [np.int32([[20, 80], [80, 86], [140, 80]])], False, 1, 5
        )
        curves = registration.observations([line], base > 0, observed > 0)
        self.assertIn("0s", curves)
        self.assertFalse(registration.summarize([curves] * 2))
        field = registration.local_field([line], registration.summarize([curves] * 3))
        self.assertGreater(field[80, 80, 1], field[80, 20, 1])
        profile = alignment.validated(
            "木木木木", [base > 0] * 4, [observed > 0] * 4, None
        )
        self.assertFalse(profile["enabled"])
