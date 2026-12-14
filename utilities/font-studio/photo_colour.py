"""Research-only red-rule evidence; never alter the source or infer scale."""
import cv2
import numpy as np
from photo_ink import analyze


def compare_red_channel(image):
    """Compare grayscale and red-channel candidates on red-ruled pages.

    Require repeated long red-dominant lines, not just red pigment. A gap
    closing is used only for detecting a line, never for generating ink.
    Red-channel candidates are experimental, not approved style evidence.
    """
    a=np.asarray(image)
    baseline=analyze(a)
    result=dict(baseline=baseline, alternative=None, rule_axes=[],
                scale_px_per_em=None, status='no-repeated-red-rules')
    if a.ndim!=3:
        return result
    r,g,b=a.astype(np.int16).transpose(2,0,1)
    # Red excess relative to nearby paper: cream paper alone is not a rule.
    chroma=(r-np.maximum(g,b)).astype(np.float32)
    excess=chroma-cv2.GaussianBlur(chroma,(0,0),4)
    red=((chroma>=25)&(excess>=15)).astype(np.uint8)
    h,w=red.shape
    for axis,n in [('horizontal',w),('vertical',h)]:
        def kernel(k):
            return np.ones((1,k) if axis=='horizontal' else (k,1),np.uint8)
        joined=cv2.morphologyEx(red,cv2.MORPH_CLOSE,kernel(25))
        long=cv2.morphologyEx(joined,cv2.MORPH_OPEN,kernel(max(31,round(n*.35))|1))
        support=(long&red).sum(axis=1 if axis=='horizontal' else 0)
        rows=np.flatnonzero(support>=n*.22)
        groups=np.split(rows,np.where(np.diff(rows)>2)[0]+1)
        if sum(len(group)>0 for group in groups)>=2:
            result['rule_axes'].append(axis)
    if result['rule_axes']:
        result['alternative']=analyze(a[:,:,0])
        result['status']='experimental-red-channel'
    return result
