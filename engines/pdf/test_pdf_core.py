import tempfile
import unittest
from pathlib import Path
import fitz
from pdf_core import sha256_file, native_text, page_features, render_page

class TestPDFCore(unittest.TestCase):
    def test_primitives_match_existing_backend(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "synthetic.pdf"
            with fitz.open() as doc:
                page = doc.new_page()
                page.insert_text((50, 50), "Synthetic 12 + 34")
                page.draw_rect(fitz.Rect(10, 80, 80, 120))
                doc.save(src)
            import hashlib
            self.assertEqual(sha256_file(src), hashlib.sha256(src.read_bytes()).hexdigest())
            with fitz.open(src) as doc:
                page = doc[0]
                self.assertEqual(native_text(page), page.get_text("text", sort=True))
                self.assertEqual(page_features(page), {"imageCount": len(page.get_image_info()), "drawingCount": len(page.get_drawings())})
                for args, expected in [({"dpi": 300}, page.get_pixmap(dpi=300, alpha=False)), ({"scale": 1.7}, page.get_pixmap(matrix=fitz.Matrix(1.7, 1.7), alpha=False))]:
                    dest = root / "render.png"
                    render_page(page, dest, **args)
                    actual = fitz.Pixmap(str(dest))
                    self.assertEqual((actual.width, actual.height, actual.samples), (expected.width, expected.height, expected.samples))
                for args in ({}, {"dpi": 300, "scale": 1.7}, {"dpi": 0}, {"scale": -1}):
                    with self.assertRaises(ValueError):
                        render_page(page, root / "invalid.png", **args)
