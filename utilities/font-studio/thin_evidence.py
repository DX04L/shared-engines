"""Research: orientation evidence from thin native-resolution ink.
No widths, em scale, endpoints, pen order or character labels are inferred.
Require a unique component match across strong and possible ink thresholds.
"""
import cv2
import numpy as np

DIRECTIONS = ('horizontal', 'down_diagonal', 'vertical', 'up_diagonal')


def _axis(points):
    xy = points[:, ::-1].astype(float)
    center = xy.mean(axis=0)
    cov = (xy-center).T @ (xy-center) / len(xy)
    values, vectors = np.linalg.eigh(cov)
    axis = vectors[:, -1]
    along = (xy-center) @ axis
    span = float(np.ptp(along))
    elongation = float(values[-1] / max(values[0], .25))
    return center, axis, span, elongation


def extract_thin(strong, possible, max_paths=512):
    """Describe only stable, isolated elongated components; no width transfer.

    Both masks must be nested native-resolution evidence. Rule exclusion is
    the caller's responsibility. A merge of strong components is rejected,
    even when its apparent axis looks plausible. No bridging or resampling.
    """
    s, p = np.asarray(strong, dtype=bool), np.asarray(possible, dtype=bool)
    if s.ndim != 2 or s.shape != p.shape or min(s.shape) < 8 or np.any(s & ~p):
        raise ValueError('expected nested native-resolution masks')
    if not isinstance(max_paths, int) or not 1 <= max_paths <= 2048:
        raise ValueError('invalid path budget')
    h, w = p.shape
    ns, sl, ss, _ = cv2.connectedComponentsWithStats(s.astype('uint8'), connectivity=8)
    np_, pl, ps, _ = cv2.connectedComponentsWithStats(p.astype('uint8'), connectivity=8)
    sizes = [max(a,b) for x,y,a,b,n in ps[1:] if n >= 8 and x>0 and y>0 and x+a<w and y+b<h]
    limit = max(24., 3.5*float(np.median(sizes))) if sizes else 24.
    # Build a unique strong-component -> possible-component mapping once.
    mapping = np.zeros(ns, dtype=np.int32)
    mapping[sl[s]] = pl[s]
    counts = np.bincount(mapping[1:], minlength=np_)
    rows = []
    for i, (x,y,a,b,n) in enumerate(ps[1:], 1):
        if n < 8 or x==0 or y==0 or x+a>=w or y+b>=h or max(a,b)>limit or counts[i]!=1:
            continue
        tile = pl[y:y+b,x:x+a] == i
        weak = np.argwhere(tile)
        seed = np.argwhere(s[y:y+b,x:x+a] & tile)
        if len(seed)<6 or len(seed)/len(weak)<.35:
            continue
        c0,u0,l0,e0 = _axis(seed)
        c1,u1,l1,e1 = _axis(weak)
        if min(l0,l1)<7 or min(e0,e1)<12 or not .75<=l0/l1<=1.25:
            continue
        if abs(float(u0@u1)) < np.cos(np.deg2rad(10)) or np.linalg.norm(c0-c1)>max(1.,.08*l1):
            continue
        angle=float(np.arctan2(u1[1],u1[0])%np.pi)
        direction=DIRECTIONS[int(np.floor((angle+np.pi/8)/(np.pi/4)))%4]
        rows.append(dict(box=[int(x),int(y),int(x+a),int(y+b)], direction=direction,
                         axis_degrees=float(np.degrees(angle)), evidence='orientation-only'))
    if len(rows)>max_paths:
        rows=[rows[i] for i in np.linspace(0,len(rows)-1,max_paths,dtype=int)]
    return dict(paths=rows, accepted=len(rows), possible_components=np_-1,
                width_transferable=False, scale_px_per_em=None)


def extract_photo(image, max_paths=512):
    """Consume existing photo_ink rule-safe candidates without changing masks."""
    from photo_ink import analyze
    evidence = analyze(image)
    possible = evidence['shape_candidate']
    return extract_thin(evidence['confident'] & possible, possible, max_paths)
