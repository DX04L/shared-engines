"""Shared high-quality local OCR SDK. No network input or automatic approval."""
from pathlib import Path
import json
import sys
from importlib.metadata import version

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pdf"))
from pdf_core import sha256_file, native_text, render_page

def private_dir(path):
    path = Path(path).resolve()
    if any((p / ".git").exists() for p in (path, *path.parents)):
        raise ValueError("Private outputs must be outside Git")
    path.mkdir(mode=0o700, parents=True, exist_ok=False)
    return path

class HighOCR:
    def __init__(self, device="cpu", factories=None):
        if factories is None:
            if version("paddleocr") != "3.8.0":
                raise RuntimeError("PaddleOCR 3.8.0 is required")
            from paddleocr import PaddleOCR, PaddleOCRVL
            factories = (PaddleOCRVL, PaddleOCR)
        doc, text = factories
        self.doc = doc(pipeline_version="v1.8", device=device,
                       use_doc_orientation_classify=True, use_doc_unwarping=True)
        self.text = text(text_detection_model_name="PP-OCRv6_medium_det",
                         text_recognition_model_name="PP-OCRv6_medium_rec",
                         device=device, use_doc_orientation_classify=True,
                         use_doc_unwarping=True, use_textline_orientation=True,
                         text_rec_score_thresh=0.0)

    def recognize(self, source, output):
        import fitz
        source = Path(source).resolve(strict=True)
        if not source.is_file():
            raise ValueError("Local input file required")
        if source.suffix.lower() not in {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff"}:
            raise ValueError("Unsupported input")
        output = private_dir(output)
        digest = sha256_file(source)
        record = {"schema":"shared-ocr-pages-v1","sha256":digest,
                  "verified":False,"requiresReview":True,"pages":[]}
        try:
            if source.suffix.lower() == ".pdf":
                with fitz.open(source) as pdf:
                    for i, page in enumerate(pdf, 1):
                        folder = output / f"page-{i:04d}"
                        folder.mkdir(mode=0o700)
                        image = folder / "source.png"
                        render_page(page, image, dpi=300)
                        (folder / "native.txt").write_text(native_text(page),encoding="utf-8")
                        self._page(image, folder, record, i)
            else:
                folder = output / "page-0001"
                folder.mkdir(mode=0o700)
                self._page(source, folder, record, 1)
            if not record["pages"]:
                raise RuntimeError("No pages")
            record["status"] = "candidate"
        except Exception as exc:
            record["status"] = "blocked"
            record["errorType"] = type(exc).__name__
            raise
        finally:
            (output/"manifest.json").write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf-8")
        return record

    def _page(self, image, folder, record, number):
        item = {"page":number,"status":"pending","profiles":{}}
        record["pages"].append(item)
        for name, engine in (("document-high",self.doc),("text-high",self.text)):
            dest = folder / name
            dest.mkdir(mode=0o700)
            result = list(engine.predict(str(image)))
            if len(result) != 1:
                raise RuntimeError("Expected exactly one result for one page")
            result[0].save_to_json(save_path=str(dest/"result.json"))
            if name == "document-high":
                result[0].save_to_markdown(save_path=str(dest/"result.md"))
                raw = dest/"result.md"
                if not raw.is_file():
                    raise RuntimeError("Document Markdown missing")
                content = raw.read_text(encoding="utf-8")
            else:
                raw = json.loads((dest/"result.json").read_text(encoding="utf-8"))
                raw = raw.get("res",raw)
                lines = raw.get("rec_texts")
                if not isinstance(lines,list) or not all(isinstance(x,str) for x in lines):
                    raise RuntimeError("Unexpected OCR result structure")
                content = "\n".join(lines)
            (dest/"candidate.txt").write_text(content,encoding="utf-8")
            item["profiles"][name] = {"status":"candidate" if content.strip() else "empty-review",
                                     "path":str(dest.relative_to(folder.parent))}
        item["status"] = "review-required"
