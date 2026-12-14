"""Research-only isolated stroke contour warp, not a glyph generator.
Coordinates use a fixed canonical chord, not pen order or OCR labels.
"""
import cv2
import numpy as np


def _signature(mask):
    n, _ = cv2.connectedComponents(mask.astype('uint8'), connectivity=8)
    m, lab = cv2.connectedComponents((~mask).astype('uint8'), connectivity=4)
    border = set(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    return n-1, sum(i not in border for i in range(1, m))


def warp_patch(mask, start, end, bend_delta, width_ratio):
    """Inverse map a single isolated stroke in its chord coordinate frame.

    Inputs: endpoints in xy, 17 signed normal offsets divided by chord length,
    17 relative normal scale factors. Explicit profiles only; no absolute em
    inference. Reject ambiguous components, excessive changes and clipping.
    This is a bounded local contour experiment, not semantic stroke transfer.
    """
    a=np.asarray(mask,dtype=bool)
    p,q=np.asarray(start,float),np.asarray(end,float)
    b,r=np.asarray(bend_delta,float),np.asarray(width_ratio,float)
    if a.ndim!=2 or min(a.shape)<16 or p.shape!=(2,) or q.shape!=(2,) or b.shape!=(17,) or r.shape!=(17,) or not np.isfinite(np.r_[p,q,b,r]).all():
        raise ValueError('invalid patch inputs')
    def reject(reason):return a.copy(),reason
    if _signature(a)!=(1,0):return reject('ambiguous-topology')
    d=q-p; length=float(np.linalg.norm(d))
    if length<24:return reject('unresolved-chord')
    if np.max(abs(b))>.15 or np.any(r<.65) or np.any(r>1.5) or abs(b[0])>1e-8 or abs(b[-1])>1e-8:
        return reject('out-of-bounds-profile')
    if np.max(abs(np.diff(b)))>.035 or np.max(abs(np.diff(r)))>.20:
        return reject('abrupt-profile')
    u=d/length;v=np.array([-u[1],u[0]])
    y,x=np.indices(a.shape,dtype=float);dx=x-p[0];dy=y-p[1]
    t=(dx*u[0]+dy*u[1])/length;n=dx*v[0]+dy*v[1]
    # Only a narrow chord corridor is eligible; connected glyphs with broad
    # branches or large off-chord excursions are not a supported input.
    if np.max(abs(n[a]))>.22*length or np.min(t[a])<-.15 or np.max(t[a])>1.15:
        return reject('outside-stroke-corridor')
    if np.allclose(b,0,atol=1e-12,rtol=0) and np.allclose(r,1,atol=1e-12,rtol=0):
        return a.copy(),'neutral'
    probes=np.linspace(0,1,17)
    # Sample a padded canvas so even fully lost exterior pixels are detected.
    pad=int(np.ceil(.4*length))+2
    padded=np.pad(a,pad)
    Y,X=np.indices(padded.shape,dtype=float);X-=pad;Y-=pad
    T=((X-p[0])*u[0]+(Y-p[1])*u[1])/length
    N=(X-p[0])*v[0]+(Y-p[1])*v[1]
    S=(N-np.interp(T,probes,b)*length)/np.interp(T,probes,r)
    X=(p[0]+T*length*u[0]+S*v[0]+pad).astype('float32')
    Y=(p[1]+T*length*u[1]+S*v[1]+pad).astype('float32')
    out=cv2.remap(padded.astype('uint8')*255,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)>127
    crop=out[pad:-pad,pad:-pad]
    if out.sum()!=crop.sum() or crop[0].any() or crop[-1].any() or crop[:,0].any() or crop[:,-1].any():return reject('clipping')
    if _signature(crop)!=(1,0) or not .60<=crop.sum()/a.sum()<=1.6:return reject('topology-or-ink')
    return crop,'applied'
