"""Scale-free centerline geometry for isolated stroke evidence (research only).
The canonical path direction is geometric, not the writer's pen direction.
"""
import numpy as np


def describe_path(xy, radii):
    """Sample a resolved open path; preserve asymmetric ends and signed bend.

    Coordinates are (x,y), radii in native pixels. Outputs are dimensionless;
    no pixels/em, pressure, true pen order or semantic stroke classification.
    """
    xy=np.asarray(xy,dtype=float); r=np.asarray(radii,dtype=float)
    if xy.ndim!=2 or xy.shape[1]!=2 or r.shape!=(len(xy),) or len(xy)<8:
        raise ValueError('invalid path')
    if not np.isfinite(xy).all() or not np.isfinite(r).all() or np.any(r<=0):
        raise ValueError('invalid path values')
    chord=xy[-1]-xy[0]
    # Canonical orientation by dominant coordinate, stable under reversal.
    axis=int(np.argmax(abs(chord)))
    if chord[axis]<0:
        xy=xy[::-1];r=r[::-1];chord=-chord
    steps=np.linalg.norm(np.diff(xy,axis=0),axis=1)
    if np.any(steps<=0): return None
    arc=np.r_[0,np.cumsum(steps)]; length=float(arc[-1]); span=float(np.linalg.norm(chord))
    if length<16 or span/length<.60: return None
    u=chord/span; v=np.array([-u[1],u[0]])
    t=np.linspace(0,length,17)
    points=np.column_stack([np.interp(t,arc,xy[:,i]) for i in range(2)])
    delta=(points-points[0])/length
    bend=delta@v
    tangent=np.diff(points,axis=0)
    if np.any(np.linalg.norm(tangent,axis=1)<1e-8): return None
    angle=np.unwrap(np.arctan2(tangent@v,tangent@u))
    # Angle differences over smoothed arc probes, not pixel staircase turns.
    turn=np.diff(angle)
    body=r[(arc>=.25*length)&(arc<=.75*length)]
    if len(body)<3 or np.median(body)<1.5: return None
    width=np.interp(t,arc,r)/np.median(body)
    return dict(bend=bend.tolist(),turn=turn.tolist(),relative_width=width.tolist(),
                straightness=span/length,absolute_width_transferable=False)


def extract_geometry(mask):
    """Reuse existing conservative independent path extraction and its boxes."""
    import cv2
    from scipy.ndimage import distance_transform_edt
    from skimage.morphology import skeletonize
    from stroke_first import extract, _chain
    a=np.asarray(mask,dtype=bool)
    paths=extract(a)['paths']
    _, labels, stats, _ = cv2.connectedComponentsWithStats(a.astype('uint8'), connectivity=8)
    components={}
    for i,(x,y,w,h,_) in enumerate(stats[1:],1):
        components.setdefault((x,y,x+w,y+h),[]).append(i)
    rows=[]
    for p in paths:
        x,y,X,Y=p['box']; ids=components.get((x,y,X,Y),[])
        if len(ids)!=1: continue
        tile=np.pad(labels[y:Y,x:X]==ids[0],1)
        chain=_chain(skeletonize(tile))
        if chain is None: continue
        r=distance_transform_edt(tile)[tuple(chain.T)]
        d=describe_path(chain[:,::-1],r)
        if d is not None: rows.append(dict(box=p['box'],direction=p['direction'],**d))
    return dict(paths=rows,accepted=len(rows),scale_px_per_em=None)
