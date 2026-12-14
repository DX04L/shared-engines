"""OCR-free photo ink evidence for the research Stroke-first pipeline.
Native resolution only. Dark local contrast is evidence of ink, not text.
Weak rules are excluded only when independently supported by long straight
runs; their intersections with strong ink are retained. No inpainting.
"""
import cv2
import numpy as np


def _gray(image):
    a=np.asarray(image)
    if a.dtype!=np.uint8 or a.ndim not in (2,3) or min(a.shape[:2])<32:
        raise ValueError('expected uint8 gray/RGB image, at least 32px per side')
    if a.ndim==3:
        if a.shape[2]!=3: raise ValueError('expected RGB image')
        return cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
    return a


def analyze(image):
    """Return native-resolution strong/possible ink and weak-rule evidence.

    Strong means stable under two local background scales, not semantically
    verified. Possible ink is diagnostic only. Never infer pixels/em from
    paper rulings, or use unresolved pixels as measured stroke width.
    """
    a=_gray(image); h,w=a.shape
    # Gaussian residual uses two scales; morphological closing is too eager
    # to treat small bright paper defects as background on old manuscripts.
    f=a.astype(np.float32)
    scales=(max(2.,min(h,w)/180),max(4.,min(h,w)/90))
    c=[cv2.GaussianBlur(f,(0,0),s)-f for s in scales]
    residual=np.minimum(c[0],c[1])
    # A lower bound prevents clean paper grain from becoming ink when MAD=0.
    med=float(np.median(residual)); mad=float(np.median(np.abs(residual-med)))
    low=max(7.,3.*1.4826*mad); high=max(16.,6.*1.4826*mad)
    possible=residual>=low; strong=residual>=high
    # A long axis-aligned run is only a rule candidate, never a character
    # label. Do not subtract strong pixels at rule crossings.
    m=possible.astype(np.uint8)
    kh=max(25,round(w*.16))|1; kv=max(25,round(h*.16))|1
    rules=(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((1,kh),np.uint8)) |
           cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((kv,1),np.uint8))).astype(bool)
    weak_rule=rules&~strong
    possible=possible&~weak_rule
    # Strong rule-like runs (e.g. dark table borders) are ambiguous rather
    # than silently erased or accepted as reliable style evidence.
    ambiguous=rules&strong
    confident=strong&~rules
    # Hysteresis: retain a low-contrast connected region only if it has a
    # strong seed and enough strong support. Reject a whole rule-touching
    # component rather than create false stroke endpoints by cutting it.
    n,labels,stats,_=cv2.connectedComponentsWithStats((residual>=low).astype('uint8'),connectivity=8)
    strong_counts=np.bincount(labels[strong],minlength=n)
    rule_counts=np.bincount(labels[rules],minlength=n)
    keep=(stats[:,cv2.CC_STAT_AREA]>=3)&(strong_counts>=2)&(strong_counts>=.08*stats[:,cv2.CC_STAT_AREA])&(rule_counts==0)
    keep[0]=False
    candidate=keep[labels]
    # Candidate shape is not calibrated width evidence. Weak disconnected
    # strokes may be missed, and stain/ink discrimination remains imperfect.
    return dict(confident=confident,possible=possible,shape_candidate=candidate,ambiguous=ambiguous,
                weak_rule=weak_rule,thresholds=[float(low),float(high)],
                scale_px_per_em=None,background_sigmas=list(scales))
