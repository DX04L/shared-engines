#!/usr/bin/env python3
"""Local-only high-quality PaddleOCR adapter. Outputs are unverified candidates."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

PROFILES = {
    "document-high": ["doc_parser", "--pipeline_version", "v1.8"],
    "text-high": ["ocr", "--text_detection_model_name", "PP-OCRv6_medium_det",
                  "--text_recognition_model_name", "PP-OCRv6_medium_rec"],
    "text-crosscheck-v5": ["ocr", "--text_detection_model_name", "PP-OCRv5_server_det",
                          "--text_recognition_model_name", "PP-OCRv5_server_rec"],
}

def plan(source, destination, profile, device):
    profiles = ["document-high", "text-high"] if profile == "dual-high" else [profile]
    return {p: ["paddleocr", *PROFILES[p], "-i", str(source), "--device", device,
                "--save_path", str(destination / p)] for p in profiles}

def run(source, destination, profile="dual-high", device="cpu"):
    source, destination = Path(source).resolve(strict=True), Path(destination).resolve()
    if not source.is_file():
        raise ValueError("A local file is required")
    if destination.exists():
        raise FileExistsError("Use a new private output directory; never overwrite results")
    if any((parent / ".git").exists() for parent in (destination, *destination.parents)):
        raise ValueError("OCR output must be outside Git worktrees")
    if not shutil.which("paddleocr"):
        raise RuntimeError("Install pinned upstream PaddleOCR 3.8.0 and compatible runtime first")
    commands = plan(source, destination, profile, device)
    destination.mkdir(mode=0o700, parents=True)
    with source.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    record = {"schema": "shared-ocr-candidate-v1", "sha256": digest, "profile": profile,
        "device": device, "verified": False, "requiresReview": True, "runs": {}}
    for name, args in commands.items():
        try:
            subprocess.run(args, check=True, timeout=1800)
            outputs = sorted(str(p.relative_to(destination)) for p in
                             (destination / name).rglob("*") if p.is_file())
            record["runs"][name] = {"status": "candidate" if outputs else "no-output",
                                    "outputs": outputs}
        except (subprocess.SubprocessError, OSError) as exc:
            record["runs"][name] = {"status": "blocked", "errorType": type(exc).__name__}
    (destination / "manifest.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    if any(x["status"] != "candidate" for x in record["runs"].values()):
        raise RuntimeError("One or more requested profiles failed; no silent downgrade")
    return record

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--profile", choices=["dual-high", *PROFILES], default="dual-high")
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    run(args.source, args.destination, args.profile, args.device)
