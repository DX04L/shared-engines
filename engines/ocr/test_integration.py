import json
from pathlib import Path
import sys
import tempfile
import unittest
import fitz

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"education"))
from analyze_exam_pair import HighOCR, analyze, private_dir

class FakeResult:
    def __init__(self, image):
        self.text = "( ○ )1.甲" if "/answer/" in image.replace("\\","/") else "( )1.甲"
    def save_to_json(self,save_path):
        Path(save_path).write_text(json.dumps({"rec_texts":["一、是非題",self.text]}),encoding="utf-8")
    def save_to_markdown(self,save_path):
        Path(save_path).write_text("一、是非題\n"+self.text,encoding="utf-8")

class FakeEngine:
    def __init__(self,**kwargs):
        self.kwargs=kwargs
    def predict(self,image):
        return [FakeResult(image)]

class TestPipeline(unittest.TestCase):
    def test_pair_and_no_auto_accept(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ("paper","answer"):
                with fitz.open() as d:
                    d.new_page().insert_text((50,50),name)
                    d.save(root/(name+".pdf"))
            session=HighOCR(factories=(FakeEngine,FakeEngine))
            r=analyze(root/"paper.pdf",root/"answer.pdf",root/"out",session=session)
            self.assertEqual(session.doc.kwargs["pipeline_version"],"v1.8")
            self.assertEqual(session.text.kwargs["text_recognition_model_name"],"PP-OCRv6_medium_rec")
            self.assertEqual(r["status"],"ai-review-required")
            self.assertFalse(r["frequencyEligible"])
            for profile in ("document-high","text-high"):
                data=json.loads((root/"out"/(profile+"-pair-candidates.json")).read_text())
                self.assertEqual(data["rows"][0]["status"],"exact-text-candidate")
                self.assertFalse(data["verified"])
            self.assertTrue((root/"out"/"paper"/"page-0001"/"native.txt").exists())
    def test_private_output_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/".git").mkdir()
            with self.assertRaises(ValueError):
                private_dir(root/"out")
    def test_existing_output_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                private_dir(tmp)
    def test_missing_result_blocks(self):
        class Empty(FakeEngine):
            def predict(self,image):
                return []
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with fitz.open() as d:
                d.new_page()
                d.save(root/"page.pdf")
            with self.assertRaises(RuntimeError):
                HighOCR(factories=(Empty,FakeEngine)).recognize(root/"page.pdf",root/"out")
            self.assertEqual(json.loads((root/"out"/"manifest.json").read_text())["status"],"blocked")

if __name__=="__main__":
    unittest.main()
