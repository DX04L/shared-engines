"""Register canonical stroke medians to both skeletons. Never infer stroke order."""
import json
import os
from pathlib import Path
import cv2
import numpy as np
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

def anchors(mask):
    sk = skeletonize(mask).astype('uint8')
    degree = cv2.filter2D(sk, -1, np.ones((3,3),np.uint8))-sk
    return [np.argwhere((sk>0)&m)[:,::-1] for m in (degree==1,degree==2,degree>=3)]

def match(a,b,medians):
    # Compare like landmarks only. Require reciprocal proximity for ambiguous joins.
    pairs=[]
    for x,y in zip(anchors(a),anchors(b)):
        if not len(x) or not len(y): continue
        tx,ty=cKDTree(x),cKDTree(y)
        d,j=ty.query(x)
        keep=(d<12)&(tx.query(y[j])[1]==np.arange(len(x)))
        if medians is not None:
            keep &= cKDTree(medians).query(x)[0]<9
        pairs.extend(zip(x[keep],y[j[keep]]))
    return pairs

def guides(c):
    root=os.getenv('HANZI_DATA')
    if not root: return
    path=Path(root)/(c+'.json')
    if not path.exists(): return
    lines=json.loads(path.read_text())['medians']
    p=np.vstack(lines).astype(float)
    p[:,1]*=-1
    scale=124/max(np.ptp(p,axis=0))
    center=(p.min(0)+p.max(0))/2
    return np.vstack([np.linspace((np.array(a)*[1,-1]-center)*scale+80,
                                  (np.array(b)*[1,-1]-center)*scale+80,32)
                      for line in lines for a,b in zip(line,line[1:])])

def fit(labels,bases,samples):
    fields=[]
    guided=0
    grid=np.mgrid[16:145:32,16:145:32][::-1].transpose(1,2,0)
    for c,a,b in zip(labels,bases,samples):
        guide=guides(c)
        pairs=match(a,b,guide)
        if len(pairs)<20: continue
        guided+=int(guide is not None)
        x,y=np.array(pairs).transpose(1,0,2)
        weights=np.exp(-np.sum((grid[:,:,None]-x)**2,axis=-1)/800)
        fields.append(weights@(y-x)/(weights.sum(-1,keepdims=True)+2))
    result={'matched':len(fields),'guided':guided,'accepted':False}
    if len(fields)>=3:
        field=np.clip(np.median(fields,axis=0),-5,5)
        if np.max(abs(field))>.6:
            result.update(accepted=True,offsets=field.tolist())
    return result

def warp(mask,profile,strength):
    if not profile.get('accepted'): return mask
    offsets=cv2.resize(np.float32(profile['offsets']),mask.shape[::-1],interpolation=cv2.INTER_CUBIC)
    coords=np.indices(mask.shape,dtype=np.float32)[::-1].transpose(1,2,0)-offsets*strength
    return cv2.remap(mask.astype('float32'),coords,None,cv2.INTER_LINEAR)>=.5
