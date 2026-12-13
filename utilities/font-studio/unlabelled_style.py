"""Research-only, OCR-free stroke-family profile from stroke_first.extract.
Unknown image scale permits shape statistics, not absolute width transfer.
No semantic stroke identity, pen order, or pressure is inferred.
"""
import hashlib
import numpy as np
from stroke_first import DIRECTIONS, extract

# Fixed em-length strata prevent short strokes from dominating long ones.
BINS = (.18, .36, .60)


def profile(pages, minimum=5):
    """pages: iterable of (binary page mask, independently known pixels/em or None).

    No text or glyph labels are accepted. Exact duplicate masks count once.
    A page contributes one median per family/stratum, so dense pages do not
    swamp other sources. Profile samples are geometric candidates only.
    """
    if not isinstance(minimum, int) or minimum < 3:
        raise ValueError('minimum must be an integer >= 3')
    seen = set(); shape = {}; width = {}; accepted = 0; skipped = 0
    for mask, scale in pages:
        mask = np.asarray(mask, dtype=bool)
        if scale is not None and (not np.isfinite(scale) or scale < 16):
            raise ValueError('invalid independently measured pixels/em')
        key = hashlib.sha256(str(mask.shape).encode() + np.packbits(mask).tobytes()).digest()
        if key in seen:
            skipped += 1
            continue
        seen.add(key)
        paths = extract(mask)['paths']; accepted += len(paths)
        local_shape = {}; local_width = {}
        for p in paths:
            d = p['direction']; ratio = p['width_ratio']; length = p['arc_length']
            # Endpoints are unordered. Symmetrize rather than imply pen motion.
            curve = np.asarray(p['width_profile']) / ratio
            curve = (curve + curve[::-1]) / 2
            local_shape.setdefault(d, []).append(np.r_[p['straightness'], curve])
            if scale is not None:
                b = int(np.searchsorted(BINS, length / scale))
                local_width.setdefault((d, b), []).append(length * ratio / scale)
        for k, rows in local_shape.items():
            shape.setdefault(k, []).append((len(rows), np.median(rows, axis=0)))
        for k, rows in local_width.items():
            width.setdefault(k, []).append((len(rows), float(np.median(rows))))
    def summarize(groups):
        out = {}
        for k, rows in groups.items():
            n = sum(r[0] for r in rows)
            if n < minimum:
                continue
            values = np.asarray([r[1] for r in rows])
            out[k] = dict(support=n, sources=len(rows), median=np.median(values, axis=0).tolist(),
                          mad=np.median(np.abs(values - np.median(values, axis=0)), axis=0).tolist())
        return out
    return dict(version=1, accepted=accepted, sources=len(seen), duplicate_pages=skipped,
                shape=summarize(shape), width={d+':'+str(b): v for (d,b),v in summarize(width).items()})


def width_transfer(target, base):
    """Compare shared calibrated length strata only; unsupported directions neutral.

    Output compatible with existing stroke_style/contour_style width profile.
    Experimental: no transfer of endpoint shape, true pressure or curvature.
    """
    ratios = []; evidence = {}
    for d in DIRECTIONS:
        factors = []
        for b in range(len(BINS)+1):
            k = d+':'+str(b)
            if k not in target['width'] or k not in base['width']:
                continue
            a, r = target['width'][k], base['width'][k]
            if r['median'] <= 0 or a['median'] <= 0:
                continue
            factors.append(a['median']/r['median'])
        factor = float(np.clip(np.median(factors), .5, 2.0)) if factors else 1.
        # No inferred global weight for unsupported directions or junctions.
        ratios.append([factor, factor]); evidence[d] = len(factors)
    return dict(version=1, directions=list(DIRECTIONS), regions=['body','endpoint'],
                ratios=ratios, global_ratio=1., shared_strata=evidence,
                transferable=any(evidence.values()))
