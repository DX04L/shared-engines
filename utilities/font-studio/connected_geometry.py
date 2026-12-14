"""Research-only body geometry from connected ink, without OCR or pen paths.
A skeleton graph segment is not a semantic stroke. Cut ends never count as
pen terminals. No absolute width, em scale or reconstruction is inferred.
"""
from collections import Counter
import numpy as np
import cv2
from scipy.ndimage import distance_transform_edt as edt
from skimage.morphology import skeletonize
from stroke_first import DIRECTIONS


def _graph(mask):
    pts=set(map(tuple,np.argwhere(mask)))
    graph={}
    for y,x in sorted(pts):
        adj=[]
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                q=(y+dy,x+dx)
                if (dy or dx) and q in pts:
                    if dy and dx and ((y+dy,x) in pts or (y,x+dx) in pts): continue
                    adj.append(q)
        graph[(y,x)]=adj
    return graph


def _chains(graph):
    """Walk each edge at most once; omit pure cycles, never join branches."""
    seen=set()
    for start,neighbors in graph.items():
        if len(neighbors)==2: continue
        for nxt in neighbors:
            edge=tuple(sorted((start,nxt)))
            if edge in seen: continue
            seen.add(edge); path=[start,nxt]
            while len(graph[path[-1]])==2:
                prev,cur=path[-2:]
                end=next(p for p in graph[cur] if p!=prev)
                edge=tuple(sorted((cur,end)))
                if edge in seen: break
                seen.add(edge);path.append(end)
            if path[0]!=path[-1]: yield np.array(path)


def _body(chain, radius, junction_distance):
    xy=chain[:,::-1].astype(float)
    r=radius[tuple(chain.T)]
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    length=arc[-1]
    # Exclude every sample within a radius-dependent distance of either cut
    # or any nearby junction, including junctions on a different branch.
    pad=np.maximum(3.,2.5*r)
    valid=(arc>=pad)&(length-arc>=pad)&(junction_distance[tuple(chain.T)]>pad)&(r>=1.5)
    rows=[]
    for i in np.flatnonzero(valid):
        window=max(3.,2*r[i])
        lo,hi=arc[i]-window,arc[i]+window
        if lo<0 or hi>length: continue
        idx=(arc>=lo)&(arc<=hi)
        if idx.sum()<3 or not valid[idx].all(): continue
        # Interpolated probe positions stay on measured centerline; no raster
        # enhancement or inferred pixels. Compare only body-local geometry.
        p,q=[np.array([np.interp(t,arc,xy[:,j]) for j in range(2)]) for t in (lo,hi)]
        u=xy[i]-p;v=q-xy[i];chord=q-p
        denom=np.linalg.norm(u)*np.linalg.norm(v)
        if denom<1e-8 or np.linalg.norm(chord)<window: continue
        angle=float(np.arctan2(chord[1],chord[0])%np.pi)
        direction=DIRECTIONS[int(np.floor((angle+np.pi/8)/(np.pi/4)))%4]
        turn=float(np.arccos(np.clip(u@v/denom,-1,1)))
        variation=float(np.median(abs(r[idx]-np.median(r[idx])))/np.median(r[idx]))
        rows.append((direction,turn,variation))
    return rows


def extract_connected(mask, max_components=2048):
    """Per-component median body descriptors, not endpoint or stroke counts."""
    a=np.asarray(mask,dtype=bool)
    if a.ndim!=2 or min(a.shape)<8 or not isinstance(max_components,int) or not 1<=max_components<=4096:
        raise ValueError('invalid connected geometry input')
    h,w=a.shape
    n,labels,stats,_=cv2.connectedComponentsWithStats(a.astype('uint8'),connectivity=8)
    sizes=[max(sx,sy) for x,y,sx,sy,area in stats[1:] if area>=12 and min(sx,sy)>=2]
    limit=max(32.,3.5*np.median(sizes)) if sizes else 32.
    rows=[]; rejected=Counter()
    for i,(x,y,sx,sy,area) in enumerate(stats[1:],1):
        if area<12 or min(sx,sy)<2 or max(sx,sy)>limit or max(sx,sy)>18*min(sx,sy) or x==0 or y==0 or x+sx>=w or y+sy>=h:
            rejected['tiny_edge_or_large']+=1;continue
        tile=np.pad(labels[y:y+sy,x:x+sx]==i,1)
        graph=_graph(skeletonize(tile)); junction=np.zeros_like(tile)
        for p,adj in graph.items():
            if len(adj)>2:junction[p]=True
        if not junction.any():
            rejected['no_junction']+=1;continue
        distance=edt(~junction);radius=edt(tile);groups={d:[] for d in DIRECTIONS}
        for chain in _chains(graph):
            for d,turn,var in _body(chain,radius,distance):groups[d].append((turn,var))
        directions={d:dict(median=np.median(v,axis=0).tolist(),probes=len(v)) for d,v in groups.items() if len(v)>=5}
        if not directions:
            rejected['unresolved_body']+=1;continue
        rows.append(dict(box=[int(x),int(y),int(x+sx),int(y+sy)],directions=directions))
    if len(rows)>max_components:
        rejected['budget']+=len(rows)-max_components
        rows=[rows[i] for i in np.linspace(0,len(rows)-1,max_components,dtype=int)]
    return dict(rows=rows,accepted=len(rows),components=n-1,rejected=dict(rejected),
                terminal_evidence=False,absolute_width_transferable=False,scale_px_per_em=None)
