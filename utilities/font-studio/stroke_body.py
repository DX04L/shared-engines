"""OCR-free local stroke body evidence; not semantic stroke decomposition.
A connected glyph may contain usable local tangent/radius evidence even when
its complete pen paths cannot be resolved. Never use cut ends as terminals.
"""
import hashlib
from collections import Counter
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
from stroke_style import features, DIRECTIONS


def extract_bodies(mask, max_components=2048):
    mask=np.asarray(mask,dtype=bool)
    if mask.ndim!=2 or min(mask.shape)<8 or not 1<=max_components<=4096:
        raise ValueError('invalid body extraction input')
    h,w=mask.shape
    n,labels,stats,_=cv2.connectedComponentsWithStats(mask.astype('uint8'),connectivity=8)
    typical=[max(a,b) for x,y,a,b,area in stats[1:] if area>=12 and min(a,b)>=2]
    limit=max(32,3.5*np.median(typical)) if typical else 32
    rejected=Counter(); rows=[]
    for i,(x,y,a,b,area) in enumerate(stats[1:],1):
        if area<12 or min(a,b)<2 or max(a,b)>18*min(a,b):
            rejected['tiny_or_rule']+=1;continue
        if x==0 or y==0 or x+a>=w or y+b>=h or max(a,b)>limit:
            rejected['edge_or_large']+=1;continue
        tile=np.pad(labels[y:y+b,x:x+a]==i,6)
        s,r,d,near,reliable=features(tile)
        # Avoid endpoints, raster-thin strokes, and nearby skeleton junctions.
        neighbors=cv2.filter2D(s.astype('float32'),-1,np.ones((3,3),np.float32),borderType=cv2.BORDER_CONSTANT)-s
        junction=s&(neighbors>=3)
        away=edt(~junction)>np.maximum(3.,2*r) if junction.any() else np.ones_like(s)
        valid=reliable&~near&away&(r>=1.5)
        directions={}
        for k,name in enumerate(DIRECTIONS):
            v=2*r[valid&(d==k)]-1
            if len(v)>=5:
                directions[name]=dict(width=float(np.median(v)),pixels=int(len(v)))
        if not directions:
            rejected['no_resolved_body']+=1;continue
        rows.append(dict(box=[int(x),int(y),int(x+a),int(y+b)],directions=directions))
    if len(rows)>max_components:
        rejected['budget']+=len(rows)-max_components
        rows=[rows[i] for i in np.linspace(0,len(rows)-1,max_components,dtype=int)]
    return dict(components=n-1,accepted=len(rows),rows=rows,rejected=dict(rejected))


def body_profile(pages, minimum=5):
    """One median per connected component and page, no glyph labels.
    Uncalibrated pages retain counts but cannot estimate width/em.
    """
    if not isinstance(minimum,int) or minimum<3: raise ValueError('invalid minimum')
    seen=set();groups={d:[] for d in DIRECTIONS};counts=Counter();accepted=0
    for mask,scale in pages:
        mask=np.asarray(mask,dtype=bool)
        if scale is not None and (not np.isfinite(scale) or scale<16): raise ValueError('invalid scale')
        key=hashlib.sha256(str(mask.shape).encode()+np.packbits(mask).tobytes()).digest()
        if key in seen: continue
        seen.add(key);result=extract_bodies(mask);accepted+=result['accepted']
        for d in DIRECTIONS:
            v=[r['directions'][d]['width'] for r in result['rows'] if d in r['directions']]
            counts[d]+=len(v)
            if v and scale is not None: groups[d].append((len(v),float(np.median(v))/scale))
    widths={}
    for d,values in groups.items():
        n=sum(v[0] for v in values)
        if n>=minimum:
            a=np.array([v[1] for v in values]);m=float(np.median(a))
            widths[d]=dict(median=m,support=n,sources=len(values),mad=float(np.median(abs(a-m))))
    return dict(widths=widths,counts=dict(counts),accepted=accepted,sources=len(seen))


def transfer(target,base):
    """Body width only; leave unsupported directions and terminals neutral."""
    ratios=[];support={}
    for d in DIRECTIONS:
        a,b=target['widths'].get(d),base['widths'].get(d)
        factor=1.
        if a and b and b['median']>0:
            factor=float(np.clip(a['median']/b['median'],.5,2.))
            support[d]=min(a['support'],b['support'])
        ratios.append([factor,1.])
    return dict(ratios=ratios,global_ratio=1.,support=support)
