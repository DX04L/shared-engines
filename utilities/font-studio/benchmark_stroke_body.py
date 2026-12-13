"""Isolated digital-font holdout, reuse the existing calibrated benchmark."""
import argparse
import json
import numpy as np
from PIL import ImageFont
from benchmark_unlabelled import TRAIN,HOLDOUT,render,pages,signature
from stroke_body import body_profile,transfer
from unlabelled_style import profile,width_transfer
import contour_style


def run(base,target,base_face=3,target_face=3):
    train=list(dict.fromkeys(TRAIN));holdout=[c for c in dict.fromkeys(HOLDOUT) if c not in train]
    b,t=[ImageFont.truetype(f,160,index=i) for f,i in [(base,base_face),(target,target_face)]]
    bases=[render(b,c) for c in train];samples=[render(t,c) for c in train]
    bp,tp=body_profile(pages(bases)),body_profile(pages(samples))
    body=transfer(tp,bp);prior=width_transfer(profile(pages(samples)),profile(pages(bases)))
    rows=[]
    for c in holdout:
        a,z=render(b,c),render(t,c)
        u=contour_style._guard(a,body,contour_style.apply,signature)
        v=contour_style._guard(a,prior,contour_style.apply,signature)
        rows.append([contour_style._iou(a,z),contour_style._iou(u,z),contour_style._iou(v,z),np.array_equal(a,u),signature(a)!=signature(u)])
    r=np.asarray(rows)
    return dict(training=len(train),held_out=len(holdout),base_components=bp['accepted'],target_components=tp['accepted'],base_counts=bp['counts'],target_counts=tp['counts'],body_profile=body,base_iou=float(r[:,0].mean()),body_iou=float(r[:,1].mean()),prior_iou=float(r[:,2].mean()),unchanged=int(r[:,3].sum()),topology_failures=int(r[:,4].sum()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('target');p.add_argument('--base-face',type=int,default=3);p.add_argument('--target-face',type=int,default=3);a=p.parse_args();print(json.dumps(run(a.base,a.target,a.base_face,a.target_face),indent=2))
