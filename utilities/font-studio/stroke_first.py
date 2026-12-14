"""Label-free stroke-like path extraction from binary page ink.
Conservative research stage: never infer pen order, character identity, or
crossing/connected semantic strokes. Output descriptors, not a generated font.
"""
import math
from collections import Counter
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.morphology import skeletonize

DIRECTIONS = ('horizontal', 'down_diagonal', 'vertical', 'up_diagonal')


def _chain(skeleton):
    """One unbranched open centerline; suppress redundant diagonal corner edges."""
    pts = set(map(tuple, np.argwhere(skeleton)))
    graph = {}
    for y, x in pts:
        adjacent = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not (dy or dx) or (y+dy, x+dx) not in pts:
                    continue
                if dy and dx and ((y+dy, x) in pts or (y, x+dx) in pts):
                    continue
                adjacent.append((y+dy, x+dx))
        graph[(y,x)] = adjacent
    ends = sorted(p for p, neighbors in graph.items() if len(neighbors) == 1)
    if len(ends) != 2 or any(len(n) not in (1,2) for n in graph.values()):
        return None
    path = [ends[0]]
    while path[-1] != ends[1]:
        neighbors = [p for p in graph[path[-1]] if len(path)==1 or p!=path[-2]]
        if len(neighbors)!=1 or len(path)>=len(pts):
            return None
        path.append(neighbors[0])
    if len(path)!=len(pts):
        return None
    return np.asarray(path, dtype=np.int32)


def extract(mask, max_paths=512, *, include_shape=False):
    """Accept isolated, sufficiently resolved paths; skip crossings and noise.

    Width and bend descriptors are normalized by arc length, not by character
    size. Reversing the centerline does not imply or recover writing direction.
    The input is never mutated; no OCR or character labels are read.
    """
    mask = np.asarray(mask, dtype=bool)
    if mask.ndim != 2 or min(mask.shape)<8 or not 1<=max_paths<=2048:
        raise ValueError('invalid stroke extraction input')
    h,w = mask.shape
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype('uint8'), connectivity=8)
    sizes = [max(a,b) for x,y,a,b,area in stats[1:] if area>=12 and min(a,b)>=2 and x>0 and y>0 and x+a<w and y+b<h]
    typical = float(np.median(sizes)) if sizes else 0.
    rejected = Counter(); paths=[]
    for i,(x,y,a,b,area) in enumerate(stats[1:],1):
        if area<12 or min(a,b)<2:
            rejected['tiny']+=1; continue
        if x==0 or y==0 or x+a>=w or y+b>=h:
            rejected['edge']+=1; continue
        if max(a,b)>max(32,3.5*typical) or max(a,b)>18*min(a,b):
            rejected['rule_or_large']+=1; continue
        tile=np.pad(labels[y:y+b,x:x+a]==i,1)
        chain=_chain(skeletonize(tile))
        if chain is None or len(chain)<8:
            rejected['ambiguous_or_short']+=1; continue
        xy=chain[:,::-1].astype(float)
        arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
        length=float(arc[-1]); chord=xy[-1]-xy[0]; span=float(np.linalg.norm(chord))
        if length<8 or span/length<.60:
            rejected['ambiguous_or_short']+=1; continue
        radius=distance_transform_edt(tile)[tuple(chain.T)]
        mid=radius[(arc>=.2*length)&(arc<=.8*length)]
        width=float(2*np.median(mid)) if len(mid) else 0.
        if width<2.5 or not .035<=width/length<=.50:
            rejected['unresolved_width']+=1; continue
        angle=float(math.atan2(chord[1],chord[0])%math.pi)
        direction=DIRECTIONS[int(math.floor((angle+math.pi/8)/(math.pi/4)))%4]
        sampled=np.linspace(0,length,9)
        widths=np.interp(sampled,arc,2*radius)/length
        # Canonical endpoint order is only a reproducible geometry convention.
        paths.append(dict(box=[int(x),int(y),int(x+a),int(y+b)],direction=direction,
                          arc_length=length,width_ratio=width/length,
                          straightness=span/length,width_profile=widths.tolist()))
        if include_shape:
            from stroke_shape import describe_path
            paths[-1]['shape']=describe_path(xy, radius)
    if len(paths)>max_paths:
        rejected['budget']+=len(paths)-max_paths
        # Spread retained evidence across the page, rather than taking one corner.
        paths=[paths[i] for i in np.linspace(0,len(paths)-1,max_paths,dtype=int)]
    return dict(paths=paths,accepted=len(paths),rejected=dict(rejected),components=n-1)


def describe(paths, minimum=3):
    """Per-direction robust summaries, with explicit support; no generation yet."""
    result={}
    for direction in DIRECTIONS:
        group=[p for p in paths if p['direction']==direction]
        if len(group)<minimum: continue
        ratios=[p['width_ratio'] for p in group]
        result[direction]=dict(support=len(group),median_width_ratio=float(np.median(ratios)),
                               median_straightness=float(np.median([p['straightness'] for p in group])))
    return result
