import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from font_studio import generate
from repertoire import EXTRA, MOE, repertoire

BASE = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def sample(file, text="春夏秋冬山川日月"):
    im = Image.new("L", (len(text) * 190 + 20, 180), 255)
    draw = ImageDraw.Draw(im)
    for i, c in enumerate(text):
        draw.text(
            (20 + i * 190, 5), c, font=ImageFont.truetype(BASE, 130, index=3), fill=0
        )
    im.save(file)


if __name__ == "__main__":
    assert len(set(MOE)) == len(MOE) == 4808
    with TemporaryDirectory() as tmp:
        img = Path(tmp) / "input.png"
        sample(img)
        for scope in sys.argv[1:] or ["moe", "extended"]:
            start = time.monotonic()
            out = Path(tmp) / "test.ttf"
            r = generate(
                img,
                "春夏秋冬山川日月",
                [(BASE, 3)],
                repertoire(scope),
                out,
                guard_topology=True,
                delivery=True,
            )
            assert (
                r["coverage"] == 1 and r["moe_covered"] == 4808 and not r["invalid"]
            ), r["missing"]
            f = ImageFont.truetype(str(out), 48)
            assert all(f.getmask(c).getbbox() for c in repertoire(scope) + EXTRA)
            print(
                scope,
                r["target_count"],
                r["style_full_count"],
                len(r["style_reduced"]),
                len(r["style_fallback"]),
                out.stat().st_size,
                round(time.monotonic() - start, 2),
                flush=True,
            )
