"""Local generic PDF primitives; no OCR, upload, or education decisions."""
from pathlib import Path
import hashlib
import fitz

def sha256_file(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def native_text(page):
    return page.get_text("text", sort=True)

def page_features(page):
    return {"imageCount": len(page.get_image_info()),
            "drawingCount": len(page.get_drawings())}

def render_page(page, destination, *, dpi=None, scale=None):
    if (dpi is None) == (scale is None):
        raise ValueError("Specify exactly one of dpi or scale")
    if dpi is not None:
        if not isinstance(dpi, int) or isinstance(dpi, bool) or dpi <= 0:
            raise ValueError("Positive integer dpi required")
        pixmap = page.get_pixmap(dpi=dpi, alpha=False)
    else:
        if not isinstance(scale, (int, float)) or isinstance(scale, bool) or not 0 < scale < float("inf"):
            raise ValueError("Positive finite scale required")
        pixmap = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
    pixmap.save(str(destination))
    return Path(destination)
