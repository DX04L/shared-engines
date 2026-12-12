"""Independent handwriting-font proxy. Pass archived v0.3 and v0.4 source directories."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

import font_studio as fs
from check_release import BASE

TRAIN = "春夏秋金山石日月"
TEST = "永木林森天地風雨花草流水雲海星光平安喜樂新年快心家書學校朋友早晚"
FONTS = [(BASE, 3), (BASE.replace("Sans", "Serif"), 3)]


def sheet(font, text):
    im = Image.new("L", (190 * len(text) + 20, 180), 255)
    draw = ImageDraw.Draw(im)
    for i, c in enumerate(text):
        draw.text((20 + i * 190, 5), c, font=font, fill=0)
    return im


def evaluate(source, old):
    assert not set(TRAIN) & set(TEST)
    with TTFont(source) as tt:
        assert all(ord(c) in tt.getBestCmap() for c in TRAIN + TEST)
    ref = ImageFont.truetype(source, fs.N)
    truth = [fs.render(ref, c) for c in TEST]

    def metrics(name, font):
        masks = [fs.render(font, c) for c in TEST]
        iou = np.mean([(a & b).sum() / (a | b).sum() for a, b in zip(truth, masks)])
        dist = np.mean([fs.distance(a, b) for a, b in zip(truth, masks)])
        import pytesseract

        correct = sum(
            pytesseract.image_to_string(
                Image.fromarray(~m).convert("L"), lang="chi_tra", config="--psm 10"
            ).strip()
            == c
            for m, c in zip(masks, TEST)
        )
        print(
            name,
            "IoU",
            round(iou, 4),
            "distance",
            round(dist, 3),
            "OCR",
            correct,
            "/",
            len(TEST),
            flush=True,
        )

    with tempfile.TemporaryDirectory() as tmp:
        photo = Path(tmp) / "train.png"
        im = sheet(ImageFont.truetype(source, 130), TRAIN)
        im.save(photo)
        detected = fs.ocr(im)
        print("input OCR", detected, TRAIN, flush=True)
        out = Path(tmp) / "test.ttf"
        for label, root, guard in [
            ("v03", old[0], False),
            ("v04", old[1], True),
            ("unguided", ".", True),
            ("guided", ".", True),
        ]:
            env = os.environ.copy()
            if label == "unguided":
                env.pop("HANZI_DATA", None)
            code = (
                f"import font_studio as fs;fs.generate({str(photo)!r},{TRAIN!r},{FONTS!r},{TEST!r},{str(out)!r}"
                + (",guard_topology=True" if guard else "")
                + ")"
            )
            subprocess.run([sys.executable, "-c", code], cwd=root, check=True, env=env)
            report = json.loads(Path(str(out) + ".json").read_text())
            if label == "v03":
                base = report["selected"]["file"]
                metrics(
                    base,
                    ImageFont.truetype(str(Path(BASE).with_name(base)), fs.N, index=3),
                )
            print(
                report["shape_profile"].get("alignment", {}).get("guided"),
                len(report.get("style_fallback", [])),
            )
            metrics(label, ImageFont.truetype(str(out), fs.N))


if __name__ == "__main__":
    evaluate(sys.argv[1], sys.argv[2:])
