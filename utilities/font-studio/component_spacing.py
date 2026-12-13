"""Research prototype: learn spacing of separated geometric groups, not semantic radicals."""
import numpy as np


def split(mask):
    mask = np.asarray(mask, dtype=bool)
    if mask.ndim != 2 or not mask.any():
        return None
    candidates = []
    for axis in (0, 1):
        occupied = mask.any(axis=1-axis)
        hits = np.flatnonzero(occupied)
        lo, hi = hits[0], hits[-1]+1
        span = hi-lo
        if span < 32:
            continue
        gaps = np.flatnonzero(np.diff(np.r_[False, ~occupied[lo:hi], False].astype(int))) + lo
        for start, end in zip(gaps[::2], gaps[1::2]):
            if not 3 <= end-start <= .25*span or start-lo < .2*span or hi-end < .2*span:
                continue
            q = (start+end)//2
            left, right = mask.copy(), mask.copy()
            a = np.swapaxes(left, 0, axis); b = np.swapaxes(right, 0, axis)
            a[q:] = False; b[:q] = False
            if min(left.sum(), right.sum()) < .2*mask.sum():
                continue
            score = (end-start)/span
            candidates.append((score, axis, (left, right)))
    candidates.sort(key=lambda c: c[0], reverse=True)
    if not candidates or (len(candidates)>1 and candidates[0][0]<1.5*candidates[1][0]):
        return None
    _, axis, parts = candidates[0]
    return axis, parts


def centers(parts, axis):
    return np.array([(p.min()+p.max())/2 for p in (np.where(m)[axis] for m in parts)])


def fit(labels, bases, samples):
    groups = {0: {}, 1: {}}
    for c, a, b in zip(labels, bases, samples):
        sa, sb = split(a), split(b)
        if sa is None or sb is None or sa[0] != sb[0]:
            continue
        axis = sa[0]
        delta = centers(sb[1], axis) - centers(sa[1], axis)
        if np.max(np.abs(delta)) <= 12:
            groups[axis].setdefault(c, []).append(delta)
    profile = {}
    for axis, group in groups.items():
        if len(group) >= 4:
            deltas = [np.median(v, axis=0) for v in group.values()]
            offset = np.clip(np.median(deltas, axis=0), -5, 5)
            profile[str(axis)] = dict(count=len(group), shift=offset.tolist())
    return profile


def apply(mask, profile, signature):
    source = split(mask)
    if source is None or str(source[0]) not in profile:
        return mask.copy()
    axis, parts = source
    shifts = np.rint(profile[str(axis)]['shift']).astype(int)
    if np.max(np.abs(shifts)) > 5 or not np.any(shifts):
        return mask.copy()
    out = np.zeros_like(mask, dtype=bool)
    for part, shift in zip(parts, shifts):
        coords = list(np.where(part)); coords[axis] = coords[axis]+shift
        if coords[axis].min()<1 or coords[axis].max()>=mask.shape[axis]-1:
            return mask.copy()
        if out[tuple(coords)].any():
            return mask.copy()
        out[tuple(coords)] = True
    if signature(out) != signature(mask) or out.sum() != mask.sum():
        return mask.copy()
    return out
