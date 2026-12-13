"""Width-only comparison: digital-font holdout; no alignment or OCR."""
import argparse
import json
import numpy as np
from PIL import ImageFont
from holdout_v05 import TRAIN, HOLDOUT, render, iou
from topology_guard import signature
import stroke_style
import contour_style


def run(base, reference, base_face, reference_face):
    assert not set(TRAIN) & set(HOLDOUT)
    f = ImageFont.truetype(base, 160, index=base_face)
    t = ImageFont.truetype(reference, 160, index=reference_face)
    bases = [render(f, c) for c in TRAIN]
    samples = [render(t, c) for c in TRAIN]
    profile = stroke_style.fit(samples, bases)
    selection = contour_style.choose(TRAIN, bases, samples, signature)
    results = {}
    for name, method in [('legacy', stroke_style.apply), ('contour', contour_style.apply)]:
        rows = []
        for c in HOLDOUT:
            a, b = render(f, c), render(t, c)
            out = contour_style._guard(a, profile, method, signature)
            rows.append([iou(a,b), iou(out,b), not np.array_equal(a,out), signature(a)==signature(out)])
        x = np.asarray(rows)
        results[name] = dict(base_iou=float(x[:,0].mean()), styled_iou=float(x[:,1].mean()),
                             unchanged=int(sum(x[:,2]==0)), topology_failures=int(sum(x[:,3]==0)))
    return dict(training=len(TRAIN), held_out=len(HOLDOUT), selection=selection, results=results)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--base', required=True)
    p.add_argument('--reference', required=True)
    p.add_argument('--base-face', type=int, default=0)
    p.add_argument('--reference-face', type=int, default=0)
    a = p.parse_args()
    print(json.dumps(run(a.base,a.reference,a.base_face,a.reference_face),ensure_ascii=False,indent=2))
