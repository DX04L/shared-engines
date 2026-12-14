"""Research: repeated physical grid pitch, not font em calibration.
Never infer character size, pen width or OCR labels from page rulings.
"""
import cv2
import numpy as np


def _axis_pitch(mask):
    h, w = mask.shape
    # Require long uninterrupted support; short glyph strokes cannot vote.
    k = max(25, int(np.ceil(.55*w))) | 1
    lines = cv2.morphologyEx(mask.astype('uint8'), cv2.MORPH_OPEN,
                             np.ones((1,k), np.uint8))
    support = lines.sum(axis=1)
    active = support >= .55*w
    edges = np.flatnonzero(np.diff(np.r_[False, active, False].astype(int)))
    groups = list(zip(edges[::2], edges[1::2]))
    centers = []
    for a,b in groups:
        if b-a > max(4, .025*h):
            return dict(status='ambiguous-thick-rule', pitch_px=None)
        centers.append(float(np.average(np.arange(a,b), weights=support[a:b])))
    if len(centers) < 4:
        return dict(status='insufficient-rules', pitch_px=None, rule_count=len(centers))
    gaps = np.diff(centers)
    pitch = float(np.median(gaps))
    # Do not guess skipped lines, perspective correction or harmonics.
    error = float(np.max(abs(gaps-pitch))/max(pitch,1.))
    if pitch < 12 or error > .10:
        return dict(status='irregular-rules', pitch_px=None, rule_count=len(centers), relative_gap_error=error)
    return dict(status='regular-grid', pitch_px=pitch, rule_count=len(centers),
                relative_gap_error=error, centers_px=centers)


def estimate_grid(rule_mask):
    """Accept a native-resolution rule evidence mask; no image mutation.

    x/y pitch is diagnostic. The caller must independently establish that
    a physical grid is the same across pages before using relative scales.
    Neither a square grid nor any other pitch proves pixels per font em.
    """
    a = np.asarray(rule_mask)
    if a.ndim != 2 or min(a.shape) < 32:
        raise ValueError('expected 2D rule evidence, at least 32px per side')
    a = a.astype(bool)
    return dict(x=_axis_pitch(a.T), y=_axis_pitch(a), scale_px_per_em=None,
                width_transferable=False)


def from_photo(image):
    from photo_ink import analyze
    r = analyze(image)
    return estimate_grid(r['weak_rule'] | r['ambiguous'])


def relative_grid_scale(reference, target, *, same_physical_grid=False):
    """Relative pixel magnification only, explicitly same physical grid.

    Require both axes and agreement; no width/em result or guessed scaling
    for a single-axis ruled page or a perspective-distorted image.
    """
    if same_physical_grid is not True:
        return None
    ratios = []
    for axis in ('x','y'):
        a,b = reference[axis],target[axis]
        if a['status']!='regular-grid' or b['status']!='regular-grid':
            return None
        ratios.append(b['pitch_px']/a['pitch_px'])
    if max(ratios)/min(ratios)>1.08:
        return None
    return float(np.median(ratios))
