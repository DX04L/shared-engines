"""Research-only OCR-free geometry profiles and conservative comparison.
No absolute width calibration, semantic stroke identity or runtime selection.
"""
import hashlib
import numpy as np
from stroke_first import DIRECTIONS
from stroke_geometry import extract_geometry


def descriptor(row):
    """Reversal-invariant summary; retain unsigned endpoint asymmetry.

    The old canonical dominant axis can flip near a diagonal tie. Under
    reversal bend and turn reverse sign/order, and width reverses order.
    Pool only invariant magnitudes; do not average incompatible signed ends.
    """
    b,t,w=(np.asarray(row[k],float) for k in ('bend','turn','relative_width'))
    s=float(row['straightness'])
    if b.shape!=(17,) or t.shape!=(15,) or w.shape!=(17,) or not np.isfinite(np.r_[b,t,w,s]).all() or np.any(w<=0) or not .6<=s<=1.000001:
        raise ValueError('invalid geometry descriptor')
    ends=sorted([float(np.median(w[:3])),float(np.median(w[-3:]))])
    return np.array([np.max(abs(b)),np.mean(abs(b)),np.median(abs(t)),
                     np.quantile(abs(t),.9),ends[0],ends[1],ends[1]-ends[0],1-s])

# Fixed feature scales, provisional; not calibrated on handwriting.
SCALES=np.array([.06,.04,.25,.5,.5,.5,.5,.12])


def profile(pages, minimum=5, min_pages=2):
    if not isinstance(minimum,int) or minimum<3 or not isinstance(min_pages,int) or min_pages<1:
        raise ValueError('invalid evidence floor')
    seen=set();groups={d:[] for d in DIRECTIONS};accepted=0
    for page in pages:
        a=np.asarray(page,dtype=bool)
        if a.ndim!=2 or min(a.shape)<8: raise ValueError('invalid page mask')
        key=hashlib.sha256(str(a.shape).encode()+np.packbits(a).tobytes()).digest()
        if key in seen: continue
        seen.add(key); local={d:[] for d in DIRECTIONS}
        for row in extract_geometry(a)['paths']:
            local[row['direction']].append(descriptor(row));accepted+=1
        for d,rows in local.items():
            if rows: groups[d].append((len(rows),np.median(rows,axis=0)))
    families={}
    for d,rows in groups.items():
        count=sum(n for n,_ in rows)
        if count<minimum or len(rows)<min_pages: continue
        v=np.array([x for _,x in rows]);m=np.median(v,axis=0)
        families[d]=dict(support=count,pages=len(rows),median=m.tolist(),mad=np.median(abs(v-m),axis=0).tolist())
    return dict(families=families,accepted=accepted,pages=len(seen),absolute_width_transferable=False)


def compare(target, candidates, min_families=2, min_margin=.10):
    """All candidates compared on the same families, or abstain.

    No automatic selection: score is a research diagnostic. Margin is not
    a probability and the thresholds need independent calibration.
    """
    if not isinstance(min_families,int) or not 1<=min_families<=4 or not np.isfinite(min_margin) or min_margin<=0:
        raise ValueError('invalid comparison thresholds')
    shared=set(target['families'])
    for p in candidates.values(): shared.intersection_update(p['families'])
    shared=sorted(shared)
    if len(candidates)<2 or len(shared)<min_families:
        return dict(status='insufficient-common-evidence',shared=shared,scores={},candidate=None)
    scores={}
    for name,p in candidates.items():
        distances=[]
        for d in shared:
            a,b=target['families'][d],p['families'][d]
            x,y=np.asarray(a['median']),np.asarray(b['median'])
            # Keep noise visible, not a discount for unstable candidates.
            distances.append(float(np.mean(abs(x-y)/SCALES)))
        scores[name]=float(np.mean(distances))
    ranked=sorted(scores,key=lambda k:(scores[k],k));margin=scores[ranked[1]]-scores[ranked[0]]
    return dict(status='diagnostic-match' if margin>=min_margin else 'ambiguous',shared=shared,scores=scores,
                margin=margin,candidate=ranked[0] if margin>=min_margin else None)
