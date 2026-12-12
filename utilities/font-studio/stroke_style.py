"""Geometric stroke profile. No inferred pen order or pressure claims."""
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.morphology import skeletonize

DIRECTIONS = ('horizontal', 'down_diagonal', 'vertical', 'up_diagonal')
REGIONS = ('body', 'endpoint')

def features(mask):
    s = skeletonize(np.asarray(mask, dtype=bool)); a = s.astype(np.float32)
    r = distance_transform_edt(mask)
    k = 9; u = np.arange(k, dtype=np.float32)-k//2; x,y = np.meshgrid(u,u)
    def filt(w): return cv2.filter2D(a,-1,w,borderType=cv2.BORDER_CONSTANT)
    n = np.maximum(filt(np.ones((k,k),np.float32)),1)
    mx,my=filt(x)/n,filt(y)/n
    vx,vy=filt(x*x)/n-mx*mx,filt(y*y)/n-my*my
    cov=filt(x*y)/n-mx*my
    ang=(.5*np.arctan2(2*cov,vx-vy))%np.pi
    direction=(np.floor((ang+np.pi/8)/(np.pi/4)).astype(int)%4)
    coherence=np.sqrt((vx-vy)**2+4*cov**2)/np.maximum(vx+vy,1e-5)
    neighbors=cv2.filter2D(a,-1,np.ones((3,3),np.float32),borderType=cv2.BORDER_CONSTANT)-a
    endpoints=s&(neighbors==1)
    near=(distance_transform_edt(~endpoints)<=np.maximum(4,2*r)) if endpoints.any() else np.zeros_like(s)
    reliable=s&(coherence>.48)&(neighbors<=2)&(neighbors>0)
    return s,r,direction,near,reliable

def fit(samples,bases):
    if len(samples)!=len(bases) or not samples: raise ValueError('Paired samples required')
    pairs=[(features(a),features(b)) for a,b in zip(samples,bases)]
    def values(side,d=None,e=None):
        out=[]
        for p in pairs:
            s,r,bins,near,reliable=p[side]; m=s if d is None else reliable&(bins==d)
            if e is not None: m=m&(near==e)
            out.extend(r[m].tolist())
        return np.array(out)
    a,b=values(0),values(1)
    if not len(a) or not len(b): raise ValueError('No stroke geometry')
    global_ratio=float(np.clip(np.median(a)/np.median(b),.4,2.4))
    ratios=[]; support=[]
    for d in range(4):
        av,bv=values(0,d),values(1,d); n=min(len(av),len(bv))
        parent=(n/(n+24)*np.median(av)/np.median(bv)+24/(n+24)*global_ratio) if n else global_ratio
        row=[]; counts=[]
        for e in (False,True):
            av,bv=values(0,d,e),values(1,d,e); n=min(len(av),len(bv))
            ratio=(n/(n+24)*np.median(av)/np.median(bv)+24/(n+24)*parent) if n else parent
            row.append(float(np.clip(ratio,.4,2.4))); counts.append(int(n))
        ratios.append(row); support.append(counts)
    return {'version':1,'directions':list(DIRECTIONS),'regions':list(REGIONS),'global_ratio':global_ratio,'ratios':ratios,'support_pixels':support,'meaning':'undirected local geometry; endpoint proximity is not pen order or true pressure'}

def apply(mask,profile):
    s,r,direction,near,reliable=features(mask); ratios=np.array(profile['ratios'])
    out=np.zeros(s.shape,np.uint8)
    y,x=np.where(s)
    factors=np.where(reliable[y,x],ratios[direction[y,x],near[y,x].astype(int)],profile['global_ratio'])
    radii=np.clip(np.rint(r[y,x]*factors),1,22).astype(int)
    for cy,cx,radius in zip(y.tolist(),x.tolist(),radii.tolist()):
        cv2.circle(out,(cx,cy),radius,255,-1)
    return cv2.GaussianBlur(out,(3,3),.65)>127
