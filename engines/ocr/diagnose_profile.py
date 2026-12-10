"""Isolate one real high-accuracy model; run only with synthetic/local images.
Does not replace production configuration or constitute accuracy acceptance."""
import argparse
import json
import resource
import time
from pathlib import Path
from importlib.metadata import version
from recognize_pages import private_dir

def report(stage, started, **details):
    print(json.dumps({"stage": stage, "seconds": round(time.monotonic()-started, 3),
                      "peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      **details}), flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", choices=["document-high","text-high"])
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--device", default="cpu")
    args=p.parse_args()
    source=args.source.resolve(strict=True)
    if not source.is_file() or source.suffix.lower() not in {".png",".jpg",".jpeg"}:
        p.error("Provide one local image, no PDF or remote URL")
    out=private_dir(args.output)
    started=time.monotonic()
    report("start",started,profile=args.profile,paddleocr=version("paddleocr"),paddle=version("paddlepaddle"))
    if version("paddleocr")!="3.8.0":
        raise RuntimeError("Pinned OCR version required")
    from paddleocr import PaddleOCR,PaddleOCRVL
    report("imported",started)
    common=dict(device=args.device,use_doc_orientation_classify=True,use_doc_unwarping=True)
    if args.profile=="document-high":
        model=PaddleOCRVL(pipeline_version="v1.8",**common)
    else:
        model=PaddleOCR(text_detection_model_name="PP-OCRv6_medium_det",
                       text_recognition_model_name="PP-OCRv6_medium_rec",
                       use_textline_orientation=True,text_rec_score_thresh=0.0,**common)
    report("initialized",started)
    report("predict_start",started)
    results=list(model.predict(str(source)))
    report("predict_end",started,count=len(results))
    if len(results)!=1:
        raise RuntimeError("Expected one result")
    results[0].save_to_json(save_path=str(out/"result.json"))
    report("json_exported",started)
    if args.profile=="document-high":
        results[0].save_to_markdown(save_path=str(out/"result.md"))
        content=(out/"result.md").read_text(encoding="utf-8")
    else:
        raw=json.loads((out/"result.json").read_text(encoding="utf-8"))
        lines=raw.get("res",raw).get("rec_texts")
        if not isinstance(lines,list) or not all(isinstance(s,str) for s in lines):
            raise RuntimeError("Unexpected OCR output schema")
        content="\n".join(lines)
    if not content.strip():
        raise RuntimeError("No recognized text")
    (out/"candidate.txt").write_text(content,encoding="utf-8")
    report("export_complete",started,chars=len(content),verified=False)

if __name__=="__main__":
    main()
