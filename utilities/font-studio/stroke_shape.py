"""OCR-free geometric descriptors; endpoint order is not pen direction.

Research only. Normalized centerline bend and relative width are descriptive,
not inferred pen pressure, semantic strokes, or calibrated em measurements.
"""
import numpy as np


def describe_path(xy, radius):
    """Return a translation/scale-invariant descriptor for a resolved open path.

    Endpoints are ordered by the dominant chord axis (x on a tie), preserving
    image orientation and endpoint asymmetry without inferring pen motion.
    Reject undersampled width and degenerate paths; do not upsample evidence.
    """
    xy = np.asarray(xy, dtype=float)
    radius = np.asarray(radius, dtype=float)
    if xy.ndim != 2 or xy.shape[1] != 2 or radius.shape != (len(xy),):
        raise ValueError('invalid path geometry')
    if len(xy) < 8 or not np.isfinite(xy).all() or not np.isfinite(radius).all() or np.any(radius <= 0):
        return None
    chord = xy[-1] - xy[0]
    axis = int(abs(chord[1]) > abs(chord[0]))
    if chord[axis] < 0:
        xy, radius = xy[::-1], radius[::-1]
        chord = -chord
    lengths = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    if np.any(lengths <= 0):
        return None
    arc = np.r_[0., np.cumsum(lengths)]
    length = float(arc[-1]); span = float(np.linalg.norm(chord))
    if length < 8 or span / length < .60:
        return None
    body = radius[(arc >= .2*length) & (arc <= .8*length)]
    if len(body) < 3 or np.median(body) < 1.25:
        return None
    u = chord/span; v = np.array([-u[1], u[0]])
    t = np.linspace(0., length, 9)
    points = np.column_stack([np.interp(t, arc, xy[:, k]) for k in range(2)])
    offsets = ((points-xy[0])@v)/length
    progress = ((points-xy[0])@u)/span
    steps = np.diff(points, axis=0)
    if np.any(np.linalg.norm(steps, axis=1) < .02*length):
        return None
    turns = np.arctan2(steps[:-1,0]*steps[1:,1]-steps[:-1,1]*steps[1:,0],
                       np.sum(steps[:-1]*steps[1:], axis=1))
    bend = float(np.max(np.abs(offsets)))
    peak = float(np.max(np.abs(turns)))
    if bend < .035 and peak < .35:
        family = 'straight'
    elif peak >= .85:
        family = 'corner'
    else:
        family = 'curved'
    widths = np.interp(t, arc, radius)/np.median(body)
    return dict(family=family, lateral=offsets.tolist(), progress=progress.tolist(),
                turns=turns.tolist(), relative_width=widths.tolist(),
                straightness=span/length, endpoint_order='dominant-axis',
                calibrated_width=False)


def profile_shapes(pages, minimum=5):
    """Robust per-page shape statistics, grouped by direction and bend side.

    Pages are binary masks only. Exact duplicate masks count once. Do not
    mix opposing bends or use these relative descriptors as absolute widths.
    """
    import hashlib
    from stroke_first import extract
    if not isinstance(minimum, int) or minimum < 3:
        raise ValueError('minimum must be an integer >= 3')
    groups = {}; seen = set(); duplicates = 0; accepted = 0
    for mask in pages:
        mask = np.asarray(mask, dtype=bool)
        if mask.ndim != 2 or min(mask.shape) < 8:
            raise ValueError('invalid page mask')
        key = hashlib.sha256(str(mask.shape).encode()+np.packbits(mask).tobytes()).digest()
        if key in seen:
            duplicates += 1; continue
        seen.add(key); local = {}
        for p in extract(mask, include_shape=True)['paths']:
            shape = p['shape']
            if shape is None:
                continue
            lateral = np.asarray(shape['lateral'])
            # Preserve opposite and mixed bend shapes rather than cancel them.
            pos, neg = max(lateral), -min(lateral)
            side = ('mixed' if min(pos,neg) >= .035 else
                    'positive' if pos >= .035 else 'negative' if neg >= .035 else 'neutral')
            k = ':'.join((p['direction'],shape['family'],side))
            vector = np.r_[lateral,shape['progress'],shape['turns'],shape['relative_width']]
            local.setdefault(k,[]).append(vector); accepted += 1
        for k, rows in local.items():
            groups.setdefault(k,[]).append((len(rows),np.median(rows,axis=0)))
    families = {}
    for k, rows in groups.items():
        support = sum(n for n,_ in rows)
        if support < minimum:
            continue
        v = np.array([x for _,x in rows]); center=np.median(v,axis=0)
        families[k]=dict(support=support,sources=len(rows),median=center.tolist(),
                         mad=np.median(np.abs(v-center),axis=0).tolist())
    return dict(version=1,accepted=accepted,sources=len(seen),duplicate_pages=duplicates,
                fields=['lateral:9','progress:9','turns:7','relative_width:9'],
                families=families,calibrated_width=False)
