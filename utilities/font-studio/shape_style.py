"""Fit a conservative global shear from paired glyph skeletons, not pen order."""
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.morphology import skeletonize

def warp(mask, shear):
    h,w=mask.shape
    m=np.array([[1.,shear,-shear*(h-1)/2],[0.,1.,0.]],dtype=np.float32)
    return cv2.warpAffine(mask.astype(np.uint8),m,(w,h),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT)>0

def fit(samples,bases):
    if len(samples)!=len(bases) or not samples: raise ValueError('Paired samples required')
    observed=[skeletonize(np.asarray(a,dtype=bool)) for a in samples]
    reference=[skeletonize(np.asarray(b,dtype=bool)) for b in bases]
    if any(not a.any() or not b.any() for a,b in zip(observed,reference)): raise ValueError('Empty skeleton')
    fields=[distance_transform_edt(~a) for a in observed]
    def score(k):
        errors=[]
        for a,b,d in zip(observed,reference,fields):
            c=warp(b,k)
            if not c.any(): return float('inf')
            errors.append(float((d[c].mean()+distance_transform_edt(~c)[a].mean())/2))
        return float(np.median(errors))
    baseline=score(0.)
    ks=np.linspace(-.24,.24,13)
    best=min(ks,key=lambda k:score(float(k))+.15*abs(k))
    error=score(float(best))
    # No change with weak evidence, tiny improvements, or only one glyph.
    accepted=len(samples)>=3 and baseline-error>=max(.12,.1*baseline)
    return {'version':1,'shear':float(best) if accepted else 0.,'sample_count':len(samples),'baseline_error':baseline,'fit_error':error,'accepted':bool(accepted),'meaning':'global horizontal shear; does not recover character-specific structure'}
