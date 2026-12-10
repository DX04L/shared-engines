"""Education consumer: dual OCR, native text and per-profile candidate alignment."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ENGINES = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ENGINES/"ocr"))
from recognize_pages import HighOCR, private_dir

def combined(path, manifest, profile):
    return "\n".join((path/f"page-{p['page']:04d}"/profile/"candidate.txt").read_text(encoding="utf-8")
                     for p in manifest["pages"])

def analyze(paper, answer, output, device="cpu", session=None):
    paper, answer = Path(paper).resolve(strict=True),Path(answer).resolve(strict=True)
    if paper == answer:
        raise ValueError("Paper and answer must be different files")
    output = private_dir(output)
    result = {"schema":"education-ocr-handoff-v1","verified":False,"frequencyEligible":False,
              "requiresAiReview":True,"status":"blocked","profiles":{}}
    try:
        session = session or HighOCR(device=device)
        p = session.recognize(paper,output/"paper")
        a = session.recognize(answer,output/"answer")
        if p["sha256"] == a["sha256"]:
            raise ValueError("Paper and answer have identical bytes")
        parser = ENGINES/"education"/"tools"/"exam_pair_candidates.cjs"
        for profile in ("document-high","text-high"):
            with TemporaryDirectory(dir=output) as tmp:
                pp, aa = Path(tmp)/"paper.txt",Path(tmp)/"answer.txt"
                pp.write_text(combined(output/"paper",p,profile),encoding="utf-8")
                aa.write_text(combined(output/"answer",a,profile),encoding="utf-8")
                proc = subprocess.run(["node",str(parser),str(pp),str(aa)],
                                      check=True,capture_output=True,text=True,encoding="utf-8",timeout=60)
                data = json.loads(proc.stdout)
                (output/f"{profile}-pair-candidates.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
                result["profiles"][profile] = {"paperAnchors":data["paperAnchors"],"answerAnchors":data["answerAnchors"],
                                                "reviewRequired":True}
        result["status"] = "ai-review-required"
        return result
    finally:
        (output/"handoff.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paper")
    ap.add_argument("answer")
    ap.add_argument("output")
    ap.add_argument("--device",default="cpu")
    args = ap.parse_args()
    print(json.dumps(analyze(args.paper,args.answer,args.output,args.device),ensure_ascii=False,indent=2))
